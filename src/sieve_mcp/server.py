"""Sieve Invest by ArceusX MCP server.

Exposes Sieve Invest Quick Screen tools to MCP clients.
Quick Screen is a feature inside Sieve Invest.
Sieve Raise by ArceusX is not live yet.
"""

import os
import secrets
import sys
from collections.abc import Sequence

from fastmcp import FastMCP
from fastmcp.server.auth import AccessToken, TokenVerifier

from sieve_mcp import client

mcp = FastMCP(
    "Sieve AI Due Diligence",
    instructions=(
        "Sieve Invest by ArceusX, for investors. Sieve is the shared brand. "
        "Quick Screen is a feature inside Sieve Invest. "
        "Sieve reads a pitch deck, shows deck-page references when available, "
        "scores against a 148-scoring-point rubric (68 scored questions), "
        "and lists questions to ask the founder. "
        "When outside research is enabled, Sieve can check up to three material "
        "claims against outside sources. Claims it could not check are marked not verified. "
        "Sieve Raise by ArceusX, for founders, is not live yet.\n\n"
        "WORKFLOW:\n"
        "1. Add documents: sieve_dataroom_add with company_name + file/text/url\n"
        "   - Creates the deal automatically on first add\n"
        "   - Add more documents with deal_id from the response\n"
        "2. Quick Screen: sieve_screen with deal_id to score what is in the data room\n"
        "3. Poll: sieve_status until the Quick Screen is complete\n"
        "4. Results: sieve_results for the rubric score, deck-page references when available, "
        "questions to ask the founder, and external evidence when available. "
        "sieve_memo retrieves or generates a memo when requested.\n\n"
        "DISCOVERY:\n"
        "- sieve_deals to search/list deals in the pipeline\n"
        "- sieve_dataroom to see what's in a deal's data room\n"
        "- sieve_usage to check the account allowance\n\n"
        "INTERPRETING RESULTS:\n"
        "- The score uses a 148-scoring-point rubric (68 scored questions).\n"
        "- Shows deck-page references when available.\n"
        "- Questions to ask the founder are listed when the screen includes them.\n"
        "- Results may include a meeting suggestion: YES, MAYBE or NO, with a confidence level and reasoning.\n"
        "- Status may name these IMPACT-X groups: Innovators, Market, Product, Advantage, "
        "Commerce, Traction, and X-Factor. They belong to the same rubric.\n\n"
        "ERROR HANDLING:\n"
        "- If sieve_screen returns a rate limit error: call sieve_usage to read the remaining allowance.\n"
        "- If sieve_status returns 'failed': the screen encountered an error; the user can start another screen.\n"
        "- If sieve_results returns 404: the screen is not complete yet; keep polling sieve_status."
    ),
)


_HTTP_TOKEN_ENV = "SIEVE_MCP_BEARER_TOKEN"
_HTTP_HOST_ENV = "SIEVE_MCP_HTTP_HOST"
_MIN_BEARER_TOKEN_LENGTH = 43


class SingleOwnerBearerVerifier(TokenVerifier):
    """Validate the dedicated bearer token for a single-owner HTTP server."""

    def __init__(self, token: str) -> None:
        super().__init__()
        self._token_bytes = token.encode("ascii")

    async def verify_token(self, token: str) -> AccessToken | None:
        """Return a fixed single-owner identity only for an exact token match."""
        if not secrets.compare_digest(token.encode("utf-8"), self._token_bytes):
            return None

        return AccessToken(
            token=token,
            client_id="sieve-mcp-single-owner",
            scopes=["sieve:mcp"],
        )


def _http_auth_from_env() -> SingleOwnerBearerVerifier:
    """Build HTTP authentication or fail closed on unsafe configuration."""
    token = os.environ.get(_HTTP_TOKEN_ENV, "")
    if not token:
        raise RuntimeError(
            f"HTTP transport requires {_HTTP_TOKEN_ENV}; refusing to start without authentication."
        )
    if token != token.strip() or any(character.isspace() for character in token):
        raise RuntimeError(f"{_HTTP_TOKEN_ENV} must not contain whitespace.")
    if not token.isascii():
        raise RuntimeError(f"{_HTTP_TOKEN_ENV} must contain only ASCII characters.")
    if len(token) < _MIN_BEARER_TOKEN_LENGTH:
        raise RuntimeError(
            f"{_HTTP_TOKEN_ENV} must be at least {_MIN_BEARER_TOKEN_LENGTH} characters "
            "(generate it from at least 32 random bytes)."
        )

    api_key = os.environ.get("SIEVE_API_KEY", "")
    if api_key and secrets.compare_digest(
        token.encode("utf-8"), api_key.encode("utf-8")
    ):
        raise RuntimeError(
            f"{_HTTP_TOKEN_ENV} must be independent from SIEVE_API_KEY."
        )

    return SingleOwnerBearerVerifier(token)


@mcp.tool(
    annotations={
        "readOnlyHint": False,
        "destructiveHint": False,
        "openWorldHint": True,
    }
)
async def sieve_screen(
    company_name: str = "",
    deal_id: str = "",
    website_url: str = "",
    pitch_deck_text: str = "",
    description: str = "",
    confirm: bool = False,
) -> dict:
    """Start a Quick Screen on a startup.

    Quick Screen is a feature inside Sieve Invest by ArceusX.
    Sieve reads a pitch deck, shows deck-page references when available,
    scores against a 148-scoring-point rubric (68 scored questions), and lists
    questions to ask the founder. When outside research is enabled, Sieve can
    check up to three material claims against outside sources. Returns an analysis ID.
    If the company was previously screened, returns the existing deal
    (set confirm=true to re-screen).

    Two ways to use:
    - v3 (recommended): First add documents with sieve_dataroom_add, then
      call sieve_screen(deal_id=...) to analyze everything in the data room.
    - v2 (legacy): Call sieve_screen(company_name=..., website_url=...) directly.
      At least one of website_url or pitch_deck_text is required in this mode.

    Args:
        company_name: Name of the startup to screen (v2 flow, or to create new deal).
        deal_id: Screen an existing deal by ID (v3 flow -- use after sieve_dataroom_add).
        website_url: Company website URL (v2 flow).
        pitch_deck_text: Extracted pitch deck text (v2 flow).
        description: Brief company description (optional).
        confirm: Set to true to re-screen an existing deal.
    """
    return await client.screen(
        company_name=company_name,
        deal_id=deal_id,
        website_url=website_url,
        pitch_deck_text=pitch_deck_text,
        description=description,
        confirm=confirm,
    )


@mcp.tool(
    annotations={
        "readOnlyHint": True,
        "destructiveHint": False,
        "openWorldHint": True,
    }
)
async def sieve_status(deal_id: str) -> dict:
    """Check the progress of a Quick Screen.

    Returns which IMPACT-X groups are complete, their scores within the
    148-scoring-point rubric (68 scored questions), overall progress percentage,
    and current phase.

    Args:
        deal_id: The deal ID returned by sieve_screen.
    """
    return await client.status(deal_id)


@mcp.tool(
    annotations={
        "readOnlyHint": True,
        "destructiveHint": False,
        "openWorldHint": True,
    }
)
async def sieve_results(deal_id: str, sections: str = "") -> dict:
    """Get the completed Quick Screen for a deal.

    Includes the score on a 148-scoring-point rubric (68 scored questions).
    Shows deck-page references when available, questions to ask the founder,
    and any meeting suggestion the API returned. External evidence on up to
    three material claims is included when available.

    Args:
        deal_id: The deal ID returned by sieve_screen.
        sections: Comma-separated filter (e.g. 'summary,strengths,concerns').
                  Options: summary, profiles, findings, questions, strengths, concerns, external_evidence.
                  Empty returns everything. Score and decision are always included.
    """
    return await client.results(deal_id, sections=sections)


@mcp.tool(
    annotations={
        "readOnlyHint": True,
        "destructiveHint": False,
        "openWorldHint": True,
    }
)
async def sieve_usage() -> dict:
    """Check your Sieve API usage for the current billing period.

    Shows screens used, monthly limit, tier, and organization name.
    """
    return await client.usage()


@mcp.tool(
    annotations={
        "readOnlyHint": True,
        "destructiveHint": False,
        "openWorldHint": True,
    }
)
async def sieve_deals(search: str = "", limit: int = 20) -> dict:
    """List deals in your Sieve pipeline.

    Search by company name or list all deals. Returns deal metadata
    including Sieve scores for screened deals.

    Args:
        search: Search by company name (partial match). Empty returns all.
        limit: Maximum results to return (1-100, default 20).
    """
    return await client.deals(search=search, limit=limit)


@mcp.tool(
    annotations={
        "readOnlyHint": False,
        "destructiveHint": False,
        "openWorldHint": True,
    }
)
async def sieve_memo(deal_id: str, generate: bool = False, memo_type: str = "internal") -> dict:
    """Get or generate an investment memo for a deal.

    If generate=false (default), retrieves the existing memo.
    If generate=true, creates a new memo.
    Requires a completed Quick Screen.

    Args:
        deal_id: The deal ID (from sieve_deals or sieve_screen).
        generate: Set to true to generate a new memo.
        memo_type: 'internal' (IC-facing, full risks) or 'external' (founder-facing). Default: internal.
    """
    return await client.memo(deal_id=deal_id, generate=generate, memo_type=memo_type)


@mcp.tool(
    annotations={
        "readOnlyHint": False,
        "destructiveHint": False,
        "openWorldHint": True,
    }
)
async def sieve_dataroom_add(
    title: str,
    company_name: str = "",
    deal_id: str = "",
    website_url: str = "",
    document_type: str = "other",
    file_path: str = "",
    text: str = "",
    url: str = "",
) -> dict:
    """Add a document to a deal's data room. Creates the deal if needed.

    This is the primary way to get documents into Sieve Invest for a Quick Screen.
    Upload a pitch deck or any other document, then call sieve_screen
    to score what is in the data room.

    Provide company_name to create a new deal (or find existing),
    or deal_id to add to an existing deal.

    Provide exactly one content source: file_path (local file),
    text (raw text/markdown), or url (fetch from URL).

    Args:
        title: Document title (e.g. "Pitch Deck Q1 2026").
        company_name: Company name -- creates deal if new, finds existing if not.
        deal_id: Add to an existing deal (from sieve_deals or previous sieve_dataroom_add).
        website_url: Company website URL (used when creating a new deal).
        document_type: Type: 'pitch_deck', 'financials', 'legal', or 'other'.
        file_path: Path to a local file (PDF, DOCX, XLSX). The tool reads and uploads it.
        text: Raw text or markdown content (alternative to file).
        url: URL to fetch document from (alternative to file).
    """
    return await client.dataroom_add(
        company_name=company_name,
        deal_id=deal_id,
        website_url=website_url,
        title=title,
        document_type=document_type,
        file_path=file_path,
        text=text,
        url=url,
    )


@mcp.tool(
    annotations={
        "readOnlyHint": True,
        "destructiveHint": False,
        "openWorldHint": True,
    }
)
async def sieve_dataroom(deal_id: str) -> dict:
    """List all documents in a deal's data room.

    Shows what files and content have been uploaded for a deal,
    along with their processing status.

    Args:
        deal_id: The deal ID (from sieve_deals or sieve_dataroom_add).
    """
    return await client.dataroom(deal_id)


def main(argv: Sequence[str] | None = None) -> None:
    """Entry point — supports stdio (default) and HTTP transports."""
    arguments = list(sys.argv[1:] if argv is None else argv)
    transport = arguments[0] if arguments else "stdio"

    if transport == "http":
        mcp.auth = _http_auth_from_env()
        host = os.environ.get(_HTTP_HOST_ENV, "").strip() or "127.0.0.1"

        mcp.run(
            transport="streamable-http",
            host=host,
            port=int(os.environ.get("PORT", 8080)),
        )
    elif transport == "stdio":
        mcp.run(transport="stdio")
    else:
        print(
            f"Unsupported transport {transport!r}; expected 'stdio' or 'http'.",
            file=sys.stderr,
        )
        raise SystemExit(2)


if __name__ == "__main__":
    main()
