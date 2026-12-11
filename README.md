[![PyPI version](https://badge.fury.io/py/sieve-mcp.svg)](https://pypi.org/project/sieve-mcp/)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![MCP Compatible](https://img.shields.io/badge/MCP-Compatible-green.svg)](https://modelcontextprotocol.io)

<p align="center">
  <img src="assets/sieve-icon-400.png" alt="Sieve logo" width="160">
</p>

# Sieve MCP Server — AI-Powered Venture Capital Due Diligence

**Sieve gives authenticated MCP clients access to the diligence in your Sieve account.** Read deals, data rooms, completed results, memos, and usage; start a new or confirmed re-screen only when requested. Responses include available evidence and open questions when the underlying analysis provides them.

> **"Show me the existing Sieve results for Acme Corp"** → Sieve retrieves the completed diligence available to your API key. Starting or re-running a screen is a separate, credit-consuming request.

## Why Sieve?

Most VCs screen 50+ deals a month. Most of those are obvious passes — but you still spend 2-3 hours per deal on basic diligence before you know that. Sieve does that work in 5 minutes.

### What You Get

| Capability | Details |
|---|---|
| **Investment Memo** | Full analyst-grade memo with executive summary, key strengths, critical concerns, and actionable recommendation — not a ChatGPT summary |
| **Deal Scoring (0-140)** | Quantified Sieve Score across 7 IMPACT-X dimensions — structured, repeatable, comparable across your portfolio |
| **Red Flag Detection** | Automatically surfaces deal-breakers: founder risk, market timing issues, unsustainable unit economics, missing traction, competitive threats |
| **Evidence Verification** | Every finding tagged as Documented, Discovered, Inferred, or Missing — cross-references pitch deck claims against real-world evidence |
| **Competitive Landscape** | Maps competitors, identifies moat strength, evaluates defensibility and switching costs |
| **Financial Model Assessment** | Evaluates unit economics, pricing power, revenue model viability, and path to profitability |
| **Market Sizing** | TAM/SAM/SOM analysis with timing assessment — is the market ready? |
| **Team Evaluation** | Founder-market fit, team completeness, domain expertise, execution track record |
| **Traction Analysis** | Growth metrics, customer validation, revenue signals, engagement patterns |
| **Real-time Deal Chat** | Ask follow-up questions, challenge findings, explore what-if scenarios, dig into any dimension |
| **Sector-Aware Analysis** | Adapts benchmarks for fintech, healthtech, deeptech, climate, SaaS, consumer, and more |
| **Stage-Calibrated** | Different expectations for pre-seed vs seed vs Series A — doesn't penalize early-stage for missing late-stage metrics |

### What Makes Sieve Different

- **Not a wrapper around ChatGPT.** Sieve runs a structured multi-agent analysis pipeline with real-time web research, evidence verification, and domain-specific benchmarks.
- **We tell you what we don't know.** Every finding is evidence-typed (Documented / Discovered / Inferred / Missing) so you see exactly what's verified and where the gaps are.
- **Repeatable framework.** The same IMPACT-X methodology every time, so you can compare deals apples-to-apples across your portfolio.
- **Built by VCs.** Not a generic AI tool adapted for investing — purpose-built for the way investors actually evaluate deals.

### IMPACT-X Framework

| Dimension | What Sieve evaluates |
|---|---|
| **I** — Innovators | Founding team quality, experience, domain expertise |
| **M** — Market | Opportunity size, timing, tailwinds |
| **P** — Product | Solution strength, differentiation, technical depth |
| **A** — Advantage | Competitive moat, defensibility, switching costs |
| **C** — Commerce | Business model, unit economics, pricing power |
| **T** — Traction | Growth metrics, validation signals, customer evidence |
| **X** — X-Factor | Unique qualities, timing advantages, intangibles |

Each dimension scores 0-20. Total Sieve Score ranges from 0-140.

## Quick Start

### Install

```bash
pip install sieve-mcp
```

Or run directly without installing:

```bash
uvx sieve-mcp
```

### Get Your API Key

1. Sign up free at [app.sieve.arceusxventures.com](https://app.sieve.arceusxventures.com)
2. Go to **Settings** → copy your API key
3. Free tier: 2 screens/month. Pro: unlimited.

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

`sieve_usage` only reads account usage; it does not consume a screen credit. Confirm that all eight tools below appear before starting analysis.

## Available Tools

| Tool | What it does | Effect |
|---|---|---|
| `sieve_dataroom_add` | Add a file, text, or URL to a deal's data room; creates the deal when needed | Writes account data; does not start a screen |
| `sieve_dataroom` | List the documents and processing state in a deal's data room | Read-only |
| `sieve_screen` | Start a Quick Screen for a deal or company | Consumes one monthly screen credit when a new analysis starts |
| `sieve_status` | Poll analysis progress and current scores | Read-only |
| `sieve_results` | Get completed diligence results, including score, decision, strengths, and concerns | Read-only |
| `sieve_deals` | List or search deals in the pipeline | Read-only |
| `sieve_memo` | Retrieve an existing investment memo, or generate one with `generate=true` | Read-only by default; `generate=true` creates a new memo |
| `sieve_usage` | Check tier, monthly screen usage, and allowance | Read-only; no screen credit consumed |

### Confirmation and screen credits

- Starting a new analysis with `sieve_screen` consumes one monthly screen credit. Free-tier credits are included before a paid plan is needed.
- If a deal already has a completed screen, the default `confirm=false` returns that existing result without consuming another credit. Set `confirm=true` only after the user explicitly approves a credit-consuming re-screen.
- `sieve_dataroom_add` changes account data but does not start an analysis. Call `sieve_screen` separately when the data room is ready.
- `sieve_memo` retrieves an existing memo by default. Set `generate=true` only when the user explicitly asks to create or regenerate one.
- Keep credit-consuming and write/generate tools out of Cline's `autoApprove` list.

## Example Workflow

Just talk to your AI assistant naturally:

**1. Screen a startup**
> "Run a Sieve screen on Acme Corp at acme.com"

**2. Check progress**
> "What's the status of that Sieve analysis?"

**3. Get the full diligence results**
> "Show me the Sieve results for Acme Corp"

**4. Explore the deal**
> "What are the red flags? Anything that should kill this deal?"
>
> "How strong is their competitive moat? Who are the main competitors?"
>
> "Walk me through their unit economics — is this business model viable?"
>
> "How does the founding team stack up? Any gaps?"
>
> "What's the market timing like? Is this too early or too late?"
>
> "Compare this deal to the last three I screened"

**5. Check your usage**
> "How many Sieve screens do I have left this month?"

### Pro tip: Upload a pitch deck for deeper analysis

Paste pitch deck text or founder meeting notes for maximum accuracy:

> "Screen Acme Corp — here's their pitch deck text: [paste]. Also check acme.com"

Sieve cross-references every pitch deck claim against real-world evidence. When a founder says "fastest-growing in the category," Sieve checks if that's actually true.

### More things you can ask

| Use case | Example prompt |
|---|---|
| **Quick pass/take meeting** | "Screen this company and give me the bottom line" |
| **Investment memo for IC** | "Generate a full investment memo I can present to my partners" |
| **Red flag check** | "What are the deal-breakers for this startup?" |
| **Competitive analysis** | "Who competes with this company and how defensible are they?" |
| **Financial viability** | "Does their business model make sense? What are the unit economics?" |
| **Team assessment** | "Evaluate the founding team — any gaps or concerns?" |
| **Market validation** | "Is the market real? What's the TAM and timing?" |
| **Batch screening** | "Screen these 5 startups and rank them by Sieve Score" |
| **Follow-up prep** | "Based on this analysis, what questions should I ask the founders?" |
| **Portfolio comparison** | "How does this deal compare to others I've screened?" |

## Who Uses Sieve

- **Solo GPs** screening 50+ deals/month — stop spending hours on obvious passes
- **Angel investors** evaluating startups outside their domain — Sieve brings sector expertise
- **Emerging fund managers** building a repeatable diligence process — consistent framework, every time
- **Accelerators** standardizing evaluation — compare apples to apples across your cohort

## Environment Variables

| Variable | Required | Default | Description |
|---|---|---|---|
| `SIEVE_API_KEY` | Yes | — | Your Sieve API key ([get one free](https://app.sieve.arceusxventures.com/settings)) |
| `SIEVE_API_URL` | No | `https://api.sieve.arceusxventures.com` | API base URL |
| `SIEVE_MCP_BEARER_TOKEN` | HTTP only | — | Dedicated bearer token for the MCP HTTP transport. Must be at least 43 characters, generated from at least 32 random bytes, and must not equal `SIEVE_API_KEY`. HTTP refuses to start without it. |
| `SIEVE_MCP_HTTP_HOST` | No | `127.0.0.1` | HTTP bind address. Keep the loopback default except inside an isolated container or behind an authenticated TLS reverse proxy. |
| `PORT` | No | `8080` | HTTP listen port. |

## HTTP security model

The default stdio transport communicates only with the local client process and does not use HTTP authentication. HTTP is opt-in, binds to loopback by default, and requires `Authorization: Bearer <SIEVE_MCP_BEARER_TOKEN>` on MCP requests. The HTTP token is a transport credential; it is deliberately separate from the `SIEVE_API_KEY` used for calls to the Sieve API.

### Upgrading to 0.4.0

Version 0.4.0 makes breaking, fail-closed changes to HTTP mode. Existing HTTP and Docker users must set a dedicated `SIEVE_MCP_BEARER_TOKEN`; reusing `SIEVE_API_KEY` is rejected. Direct HTTP runs now bind to `127.0.0.1` unless `SIEVE_MCP_HTTP_HOST` is explicitly set; the supplied Docker image sets it to `0.0.0.0` for container networking, so publish the port only on a trusted interface or behind an authenticated TLS proxy. Unsupported transport arguments now print a concise error and exit with status 2 instead of falling through to stdio. This release requires `fastmcp>=4.1.8,<5`; 4.1.8 is the lowest FastMCP release tested with this package, not a claim that it first introduced the authentication API.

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

Then run the container. The image explicitly binds to `0.0.0.0` because container port publishing cannot reach a loopback-only listener; the mandatory bearer verifier still fails closed if the HTTP token is absent or invalid.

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

## Also Available As

Sieve isn't just an MCP server. Use it however fits your workflow:

- **Web App** — [app.sieve.arceusxventures.com](https://app.sieve.arceusxventures.com) — Full experience with real-time deal chat and document upload
- **REST API** — [api.sieve.arceusxventures.com/api/docs](https://api.sieve.arceusxventures.com/api/docs) — Integrate into custom deal flow pipelines
- **Android App** — Screen startups on the go

## Links

- **Website**: [sieve.arceusxventures.com](https://sieve.arceusxventures.com)
- **Web App**: [app.sieve.arceusxventures.com](https://app.sieve.arceusxventures.com)
- **API Docs**: [api.sieve.arceusxventures.com/api/docs](https://api.sieve.arceusxventures.com/api/docs)
- **PyPI**: [pypi.org/project/sieve-mcp](https://pypi.org/project/sieve-mcp/)
- **Contact**: [hello@arceusxventures.com](mailto:hello@arceusxventures.com)

## License

MIT

---

Built by [ArceusX Ventures](https://sieve.arceusxventures.com) — from VCs, for VCs.

<!-- mcp-name: io.github.lmwharton/sieve-mcp -->
