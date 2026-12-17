[![PyPI version](https://badge.fury.io/py/sieve-mcp.svg)](https://pypi.org/project/sieve-mcp/)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![MCP Compatible](https://img.shields.io/badge/MCP-Compatible-green.svg)](https://modelcontextprotocol.io)

<p align="center">
  <img src="assets/sieve-icon-400.png" alt="Sieve logo" width="160">
</p>

# Sieve MCP Server

**Sieve Invest by ArceusX, for investors.** Sieve is the shared brand. Screen is a feature inside Sieve Invest.

Sieve reads a pitch deck, shows deck-page references when available, scores against a 148-scoring-point rubric (68 scored questions), and lists questions to ask the founder. Screen checks up to three material claims against outside sources, one web search each; a claim it can't check stays not verified.

This package is headless. Its text and logo include no founder name or face.

This server gives authenticated MCP clients access to the Sieve Invest account for your API key. You can read deals, data rooms, completed Screen results, memos, and usage. A new screen, or a re-screen, starts only when you request it.

Sieve Raise by ArceusX, for founders, is not live yet. This package does not include Sieve Raise.

### What a Screen does

- Reads a pitch deck.
- Shows deck-page references when available.
- Checks up to three material deck claims against outside sources, one web search each, so up to three web searches per screen. On by default; MCP clients have no setting for it. A claim it can't check stays "not verified", with the gap named. `sieve_results` returns this as the `external_evidence` section.
- Scores against a 148-scoring-point rubric (68 scored questions).
- Lists questions to ask the founder.

Completed results can also include the IMPACT-X groups the API returns: Innovators, Market, Product, Advantage, Commerce, Traction, and X-Factor. Those groups are part of the same 148-scoring-point rubric (68 scored questions).

## Quick Start

### Install

This README describes the current source. The `pip` and `uvx` commands below install the latest published PyPI release, which can still use older feature wording.

```bash
pip install sieve-mcp
```

Or run directly without installing:

```bash
uvx sieve-mcp
```

### Get your API key

1. Open [app.sieve.arceusxventures.com](https://app.sieve.arceusxventures.com)
2. Go to **Settings** and copy your API key

### Claude Desktop

Add to your `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "sieve": {
      "command": "uvx",
      "args": ["sieve-mcp"],
      "env": {
        "SIEVE_API_KEY": "your-api-key"
      }
    }
  }
}
```

### Claude Code

```bash
claude mcp add sieve -- uvx sieve-mcp
export SIEVE_API_KEY="your-api-key"
```

### Cursor / Windsurf

Add to your MCP settings:

```json
{
  "mcpServers": {
    "sieve": {
      "command": "uvx",
      "args": ["sieve-mcp"],
      "env": {
        "SIEVE_API_KEY": "your-api-key"
      }
    }
  }
}
```

### Cline

In the Cline IDE extension, open **MCP Servers** → **Configure** → **Configure MCP Servers**, then add:

```json
{
  "mcpServers": {
    "sieve": {
      "command": "uvx",
      "args": ["sieve-mcp"],
      "env": {
        "SIEVE_API_KEY": "your-api-key"
      },
      "disabled": false,
      "autoApprove": []
    }
  }
}
```

Cline CLI uses the same server definition in `~/.cline/data/settings/cline_mcp_settings.json` (or the path set by `CLINE_MCP_SETTINGS_PATH`). Keep `autoApprove` empty so Cline asks before tools that create data or spend a screen credit.

For a no-credit connection smoke test, ask Cline:

> Call `sieve_usage` and report my tier and remaining screen allowance. Do not start a screen.

`sieve_usage` only reads account usage; it does not consume a screen credit. Confirm that all eight tools below appear before starting a Screen.

## Available Tools

| Tool | What it does | Effect |
|---|---|---|
| `sieve_dataroom_add` | Add a file, text, or URL to a deal's data room; creates the deal when needed | Writes account data; does not start a screen |
| `sieve_dataroom` | List the documents and processing state in a deal's data room | Read-only |
| `sieve_screen` | Start a Screen, a feature inside Sieve Invest, for a deal or company | Consumes one monthly screen credit when a new analysis starts |
| `sieve_status` | Poll Screen progress and current scores | Read-only |
| `sieve_results` | Get a completed Screen: rubric score, deck-page references when available, questions to ask the founder, and external evidence when available | Read-only |
| `sieve_deals` | List or search deals in the pipeline | Read-only |
| `sieve_memo` | Retrieve an existing memo, or generate one with `generate=true` | Read-only by default; `generate=true` creates a new memo |
| `sieve_usage` | Check tier, monthly screen usage, and allowance | Read-only; no screen credit consumed |

### Confirmation and screen credits

- Starting a new analysis with `sieve_screen` consumes one monthly screen credit.
- If a deal already has a completed screen, the default `confirm=false` returns that existing result without consuming another credit. Set `confirm=true` only after the user explicitly approves a credit-consuming re-screen.
- `sieve_dataroom_add` changes account data but does not start an analysis. Call `sieve_screen` separately when the data room is ready.
- `sieve_memo` retrieves an existing memo by default. Set `generate=true` only when the user explicitly asks to create or regenerate one.
- Keep credit-consuming and write/generate tools out of Cline's `autoApprove` list.

## Example workflow

Illustrative label: Cedar Lattice. Cedar Lattice is not a real company. These examples show no founder name or face.

**1. Start a Screen**

> "Run a Screen on Cedar Lattice. Pitch deck text: [paste]."

**2. Check progress**

> "What's the status of that Screen?"

**3. Read the results**

> "Show the Cedar Lattice Screen: the rubric score, deck-page references when available, and questions to ask the founder."

**4. Memo and account usage**

> "Retrieve the memo for this deal."
>
> "How many screens are left on this account?"

Sieve reads the pitch deck, shows deck-page references when available, scores against a 148-scoring-point rubric (68 scored questions), and lists questions to ask the founder. Screen checks up to three material claims against outside sources, one web search each; a claim it can't check stays not verified.

## Environment Variables

| Variable | Required | Default | Description |
|---|---|---|---|
| `SIEVE_API_KEY` | Yes | — | Your Sieve Invest API key ([settings](https://app.sieve.arceusxventures.com/settings)) |
| `SIEVE_API_URL` | No | `https://api.sieve.arceusxventures.com` | API base URL |
| `SIEVE_MCP_BEARER_TOKEN` | HTTP only | — | Dedicated bearer token for the MCP HTTP transport. Must be at least 43 characters, generated from at least 32 random bytes, and must not equal `SIEVE_API_KEY`. HTTP refuses to start without it. |
| `SIEVE_MCP_HTTP_HOST` | No | `127.0.0.1` | HTTP bind address. Keep the loopback default except inside an isolated container or behind an authenticated TLS reverse proxy. |
| `PORT` | No | `8080` | HTTP listen port. |

## HTTP security model

The default stdio transport communicates only with the local client process and does not use HTTP authentication. HTTP is opt-in, binds to loopback by default, and requires `Authorization: Bearer <SIEVE_MCP_BEARER_TOKEN>` on MCP requests. The HTTP token is a transport credential; it is deliberately separate from the `SIEVE_API_KEY` used for calls to the Sieve API.

### Upgrading to 0.4.0

Version 0.4.0 makes breaking, fail-closed changes to HTTP mode. Existing HTTP and Docker users must set a dedicated `SIEVE_MCP_BEARER_TOKEN`; reusing `SIEVE_API_KEY` is rejected. Direct HTTP runs now bind to `127.0.0.1` unless `SIEVE_MCP_HTTP_HOST` is explicitly set; the supplied Docker image sets it to `0.0.0.0` for container networking, so publish the port only on a trusted interface or behind an authenticated TLS proxy. Unsupported transport arguments now print a concise error and exit with status 2 instead of falling through to stdio. This release requires `fastmcp>=4.1.8,<5`; 4.1.8 is the lowest FastMCP release tested with this package, not a statement that it first introduced the authentication API.

Generate a dedicated token from 32 random bytes and keep it in a secret manager or a local environment file that is excluded from version control:

```bash
python -c 'import secrets; print(secrets.token_urlsafe(32))'
```

This bearer-token mode is for one owner and that owner's trusted MCP clients. It has one identity, no per-user authorization, no revocation service, and no safe way to distinguish users sharing the token. **Do not use it as shared-key multi-user hosting.** A hosted or multi-user service requires a separate OAuth/OIDC design with per-user identities, consent, token expiry/revocation, audience validation, TLS, and authorization policy; that hosted OAuth work is outside this package's single-owner HTTP mode.

## Running with Docker

Create the gitignored `.env` file containing two different credentials:

```dotenv
SIEVE_API_KEY=your-sieve-api-key
SIEVE_MCP_BEARER_TOKEN=your-separately-generated-random-token
```

Then run the container. The image explicitly binds to `0.0.0.0` because container port publishing cannot reach a loopback-only listener; the mandatory bearer-token check still fails closed if the HTTP token is absent or invalid.

```bash
docker build -t sieve-mcp .
docker run --rm -p 127.0.0.1:8080:8080 --env-file ./.env sieve-mcp
```

Connect to `http://127.0.0.1:8080/mcp` with the dedicated token in the `Authorization` header. Do not publish this single-owner mode on a public interface.

## Development

```bash
# Install locally
pip install -e .

# Run in stdio mode (for MCP clients)
sieve-mcp

# Run in HTTP mode (for remote/container deployment)
export SIEVE_MCP_BEARER_TOKEN="$(python -c 'import secrets; print(secrets.token_urlsafe(32))')"
sieve-mcp http
# Configure the client with the value in $SIEVE_MCP_BEARER_TOKEN.
```

## Also available

Account and API links use the existing hostnames:

- **Web app** — [app.sieve.arceusxventures.com](https://app.sieve.arceusxventures.com)
- **REST API** — [api.sieve.arceusxventures.com/api/docs](https://api.sieve.arceusxventures.com/api/docs)
- **Sieve Raise by ArceusX, for founders** — not live yet

## Links

- **Website**: [sieve.arceusxventures.com](https://sieve.arceusxventures.com)
- **Web app**: [app.sieve.arceusxventures.com](https://app.sieve.arceusxventures.com)
- **API docs**: [api.sieve.arceusxventures.com/api/docs](https://api.sieve.arceusxventures.com/api/docs)
- **PyPI**: [pypi.org/project/sieve-mcp](https://pypi.org/project/sieve-mcp/)
- **Contact**: [hello@arceusxventures.com](mailto:hello@arceusxventures.com)

## License

MIT

---

[Sieve Invest by ArceusX](https://sieve.arceusxventures.com)

<!-- mcp-name: io.github.lmwharton/sieve-mcp -->
