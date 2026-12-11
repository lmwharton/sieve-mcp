"""Offline tests for HTTP transport authentication and safe defaults."""

import asyncio
import contextlib
import io
import os
import unittest
from typing import Any
from unittest.mock import patch

import httpx

from sieve_mcp import server


SYNTHETIC_HTTP_TOKEN = "synthetic-http-token-0123456789-ABCDEFGHIJKLMN"
SYNTHETIC_API_KEY = "synthetic-api-key-not-a-real-credential"


class HttpConfigurationTests(unittest.TestCase):
    """Validate fail-closed startup without using network services."""

    def setUp(self) -> None:
        self.original_auth = server.mcp.auth

    def tearDown(self) -> None:
        server.mcp.auth = self.original_auth

    def test_http_auth_rejects_missing_or_weak_tokens(self) -> None:
        """HTTP auth configuration fails closed before the server starts."""
        cases = [
            (None, "requires SIEVE_MCP_BEARER_TOKEN"),
            ("short", "at least 43 characters"),
            (f"{SYNTHETIC_HTTP_TOKEN} ", "must not contain whitespace"),
            (f"{SYNTHETIC_HTTP_TOKEN}é", "only ASCII characters"),
        ]

        for token, message in cases:
            with self.subTest(token=token), patch.dict(os.environ, {}, clear=True):
                if token is not None:
                    os.environ["SIEVE_MCP_BEARER_TOKEN"] = token
                with self.assertRaisesRegex(RuntimeError, message):
                    server._http_auth_from_env()

    def test_http_auth_rejects_reused_sieve_api_key(self) -> None:
        """The transport credential cannot reuse the upstream account credential."""
        environment = {
            "SIEVE_MCP_BEARER_TOKEN": SYNTHETIC_HTTP_TOKEN,
            "SIEVE_API_KEY": SYNTHETIC_HTTP_TOKEN,
        }
        with patch.dict(os.environ, environment, clear=True):
            with self.assertRaisesRegex(RuntimeError, "must be independent"):
                server._http_auth_from_env()

    def test_stdio_remains_the_default(self) -> None:
        """Default startup keeps stdio and needs no HTTP bearer token."""
        calls: list[dict[str, Any]] = []
        with patch.dict(os.environ, {}, clear=True), patch.object(
            server.mcp, "run", side_effect=lambda **kwargs: calls.append(kwargs)
        ):
            server.main([])

        self.assertEqual(calls, [{"transport": "stdio"}])

    def test_http_defaults_to_loopback_with_auth(self) -> None:
        """Authenticated HTTP startup uses loopback unless explicitly configured."""
        calls: list[dict[str, Any]] = []
        environment = {
            "SIEVE_MCP_BEARER_TOKEN": SYNTHETIC_HTTP_TOKEN,
            "SIEVE_API_KEY": SYNTHETIC_API_KEY,
        }
        with patch.dict(os.environ, environment, clear=True), patch.object(
            server.mcp, "run", side_effect=lambda **kwargs: calls.append(kwargs)
        ):
            server.main(["http"])

        self.assertEqual(
            calls,
            [
                {
                    "transport": "streamable-http",
                    "host": "127.0.0.1",
                    "port": 8080,
                }
            ],
        )
        self.assertIsInstance(server.mcp.auth, server.SingleOwnerBearerVerifier)

    def test_http_blank_host_values_fall_back_to_loopback(self) -> None:
        """Empty or whitespace-only host configuration cannot widen the bind."""
        for host in ("", "   ", "\t\n"):
            calls: list[dict[str, Any]] = []
            environment = {
                "SIEVE_MCP_BEARER_TOKEN": SYNTHETIC_HTTP_TOKEN,
                "SIEVE_API_KEY": SYNTHETIC_API_KEY,
                "SIEVE_MCP_HTTP_HOST": host,
            }
            with self.subTest(host=host), patch.dict(
                os.environ, environment, clear=True
            ), patch.object(
                server.mcp, "run", side_effect=lambda **kwargs: calls.append(kwargs)
            ):
                server.main(["http"])

            self.assertEqual(calls[0]["host"], "127.0.0.1")

    def test_http_host_and_port_overrides_are_applied(self) -> None:
        """Explicit HTTP host and port settings are passed to FastMCP."""
        calls: list[dict[str, Any]] = []
        environment = {
            "SIEVE_MCP_BEARER_TOKEN": SYNTHETIC_HTTP_TOKEN,
            "SIEVE_API_KEY": SYNTHETIC_API_KEY,
            "SIEVE_MCP_HTTP_HOST": "  0.0.0.0  ",
            "PORT": "9090",
        }
        with patch.dict(os.environ, environment, clear=True), patch.object(
            server.mcp, "run", side_effect=lambda **kwargs: calls.append(kwargs)
        ):
            server.main(["http"])

        self.assertEqual(
            calls,
            [
                {
                    "transport": "streamable-http",
                    "host": "0.0.0.0",
                    "port": 9090,
                }
            ],
        )

    def test_unsupported_transport_exits_cleanly(self) -> None:
        """Invalid transports produce a concise CLI error and exit status 2."""
        stderr = io.StringIO()
        with patch.object(server.mcp, "run") as run, contextlib.redirect_stderr(stderr):
            with self.assertRaises(SystemExit) as error:
                server.main(["websocket"])

        self.assertEqual(error.exception.code, 2)
        self.assertEqual(
            stderr.getvalue(),
            "Unsupported transport 'websocket'; expected 'stdio' or 'http'.\n",
        )
        run.assert_not_called()

    def test_verifier_rejects_non_ascii_input_without_raising(self) -> None:
        """Malformed non-ASCII bearer input fails authentication safely."""
        verifier = server.SingleOwnerBearerVerifier(SYNTHETIC_HTTP_TOKEN)

        self.assertIsNone(asyncio.run(verifier.verify_token("é" * 43)))


class HttpEndpointAuthenticationTests(unittest.IsolatedAsyncioTestCase):
    """Exercise FastMCP's bearer enforcement through an in-process ASGI app."""

    def setUp(self) -> None:
        self.original_auth = server.mcp.auth

    def tearDown(self) -> None:
        server.mcp.auth = self.original_auth

    async def test_http_mcp_endpoint_requires_exact_bearer_token(self) -> None:
        """Absent and incorrect HTTP credentials are rejected."""
        environment = {
            "SIEVE_MCP_BEARER_TOKEN": SYNTHETIC_HTTP_TOKEN,
            "SIEVE_API_KEY": SYNTHETIC_API_KEY,
        }
        with patch.dict(os.environ, environment, clear=True):
            server.mcp.auth = server._http_auth_from_env()
        app = server.mcp.http_app(transport="streamable-http")

        request = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "initialize",
            "params": {
                "protocolVersion": "2025-06-18",
                "capabilities": {},
                "clientInfo": {"name": "offline-test", "version": "1.0"},
            },
        }
        headers = {
            "Accept": "application/json, text/event-stream",
            "Content-Type": "application/json",
        }

        async with app.lifespan(app):
            async with httpx.AsyncClient(
                transport=httpx.ASGITransport(app=app), base_url="http://testserver"
            ) as client:
                missing_get = await client.get("/mcp")
                missing = await client.post("/mcp", json=request, headers=headers)
                incorrect = await client.post(
                    "/mcp",
                    json=request,
                    headers={
                        **headers,
                        "Authorization": "Bearer synthetic-wrong-token",
                    },
                )
                accepted = await client.post(
                    "/mcp",
                    json=request,
                    headers={
                        **headers,
                        "Authorization": f"Bearer {SYNTHETIC_HTTP_TOKEN}",
                    },
                )

        self.assertEqual(missing_get.status_code, 401)
        self.assertEqual(missing.status_code, 401)
        self.assertEqual(incorrect.status_code, 401)
        self.assertEqual(accepted.status_code, 200)


if __name__ == "__main__":
    unittest.main()
