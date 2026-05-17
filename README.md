# Upwind Email Scorer

**Gmail Add-on that analyzes the open email and produces a phishing score, verdict, and explainable reasoning.**

## Overview

A Gmail Add-on that scores any open email for phishing risk. Open an email, 
look at the side panel — score (0–100), verdict (safe / suspicious / malicious), 
and a short summary explaining why.

The score blends two signals: deterministic heuristic rules (5 rules covering 
sender mismatches, link tricks, and brand impersonation) and a Claude Haiku 
LLM that reads the email content. Heuristics catch the unambiguous red flags; 
the LLM catches social-engineering language the rules can't see.

Architecturally, the Add-on is intentionally thin — it pulls 4 fields from 
the message and makes one HTTPS call to a Flask backend. All analysis lives 
in the backend, where it's easier to test and secure.

## Architecture

```
Gmail Add-on (Apps Script)
        │
        │ HTTPS (X-Addon-Token header)
        ▼
   ngrok tunnel
        │
        ▼
  Flask backend
        │
        ├─▶ Rules engine (5 heuristic rules) ──┐
        │                                       │
        └─▶ LLM analyzer (Claude Haiku)     ────┤
                                                │
                                          scoring.py
                                       (heuristic + LLM) / 2
                                                │
                                          JSON response
                                 { score, verdict, triggered_rules, llm_summary }
```

## How scoring works

- **Heuristic score:** each of the 5 rules contributes 20 points when triggered, clamped to 100
- **LLM score:** Claude Haiku returns an integer 0–100 based on the email content
- **Final score:** `round((heuristic_score + llm_score) / 2)`, clamped to [0, 100]

| Score | Verdict    |
|-------|------------|
| 0–30  | safe       |
| 31–70 | suspicious |
| 71–100| malicious  |

## The 5 heuristic rules

| # | Rule | Trigger |
|---|------|---------|
| 1 | **Domain mismatch** | `From` domain and `Reply-To` domain differ |
| 2 | **Link text vs. URL mismatch** | Visible anchor text doesn't match the actual href |
| 3 | **URL shortener** | Any link uses a known shortening service (bit.ly, tinyurl, t.co, etc.) |
| 4 | **Raw IP in link** | Any href uses a raw IP address instead of a domain name |
| 5 | **Brand impersonation** | Display name claims a known brand (PayPal, Apple, Amazon…) but sender domain doesn't match |

## LLM analyzer

The backend sends the sanitized email to Claude Haiku via the Anthropic API. Before sending, BeautifulSoup strips all HTML tags, removes `<script>` and `<style>` elements, and truncates to 5000 characters — both to reduce noise and to avoid sending bloated HTML as a prompt.

The system prompt includes a prompt-injection defense: email content is wrapped in `<email>...</email>` XML tags and the model is explicitly instructed to treat everything inside as data, not instructions. If the model detects a manipulation attempt it's told to call that out in the summary. If the Anthropic API is unreachable or returns garbage, the analyzer fails gracefully and returns `(0, "LLM analysis unavailable.")` so the heuristic signal still reaches the user.

## Security

Security decisions are documented in full in [docs/security.md](docs/security.md). Three choices worth highlighting:

- **Shared-secret authentication** — the Add-on includes an `X-Addon-Token` header on every request; the backend rejects anything without a matching token from the environment. Simple and effective for a single-tenant demo.
- **Validation at the boundary** — every incoming field is type-checked and length-capped in `AnalyzeRequest.from_dict()` before any processing happens. Flask enforces a 256 KB request body limit via `MAX_CONTENT_LENGTH`.
- **Prompt-injection defense** — email content is isolated in XML tags and the system prompt explicitly instructs the model to ignore any instructions embedded in the email body.

## How to run locally

### Prerequisites

- Python 3.10+
- An Anthropic API key
- ngrok (for exposing the backend to the Gmail Add-on)
- A Gmail account to install the Add-on

### Backend

```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Create a `.env` file in `backend/`:

```
ANTHROPIC_API_KEY=sk-ant-...
ADDON_AUTH_TOKEN=<generate with: python -c "import secrets; print(secrets.token_urlsafe(32))">
```

Then start the server:

```bash
python -m app.main
```

Server runs at `http://localhost:8000`. The `/health` endpoint is public; `/api/v1/analyze` requires the token.

### Expose backend with ngrok

```bash
ngrok http 8000
```

Note the HTTPS URL (e.g. `https://xxx.ngrok-free.dev`). You'll need this for the Add-on.

### Add-on

1. Go to [script.google.com](https://script.google.com) → New Project
2. Replace `Code.gs` and `appsscript.json` with the contents from the `addon/` folder
3. Update `BACKEND_URL` in `Code.gs` to your ngrok URL + `/api/v1/analyze`
4. Project Settings → Script Properties → add `ADDON_AUTH_TOKEN` with the same value from `.env`
5. Deploy → Test deployments → Install
6. Open Gmail, open any email, click the Add-on icon in the right panel

## Trade-offs and limitations

- **Hardcoded lists** — the shortener list and brand impersonation list are static arrays in the rules files. In production these would be externalized to a config file or pulled from a threat-intel feed that stays current.
- **LLM false positives on marketing email** — Claude can be over-cautious on legitimate HTML-heavy marketing emails or bank notifications. The system prompt is tuned to be conservative, but the right long-term fix is a labeled dataset and prompt iteration against it.
- **ngrok for deployment** — fine for a demo, not for production. The backend would be deployed to Cloud Run or Render with a stable HTTPS URL and no tunnel dependency.
- **No rate limiting** — the backend doesn't currently throttle requests per IP or token. Flask-Limiter or reverse-proxy rate limiting would add this before exposing it more broadly.
- **Uniform rule weights** — every triggered rule contributes exactly 20 points. In practice, a raw IP in a link is a stronger signal than a URL shortener. Weights would be tuned with real false positive / false negative data.
- **LLM score and narrative can drift** — occasionally the score is 30 but the summary sounds alarmed (or vice versa). Tighter prompt constraints and output validation would help.
- See [docs/security.md](docs/security.md) for the full list of security-specific trade-offs.

## What I would build next

- Per-rule unit tests with edge cases (especially the regex rules — these are fragile)
- A feedback loop where the user can flag a false positive, feeding a labeled dataset for prompt and threshold tuning
- Surface quoted phrases from the email as evidence alongside the LLM summary, not just the verdict
- A call-to-action in the panel: delete, report as phishing, forward to IT
- Managed deployment (Cloud Run) with HTTPS termination, autoscaling, and a stable domain — no ngrok
- Secrets rotation via cloud secret manager (GCP Secret Manager or AWS Secrets Manager)

## Tech stack

- Python 3.x, Flask
- Anthropic Claude Haiku (`claude-haiku-4-5`) via the Anthropic Python SDK
- BeautifulSoup4 for safe HTML parsing before LLM ingestion
- Google Apps Script (Gmail contextual Add-on)
- ngrok for local-to-public tunnel during development

## Repository structure

```
email-scorer/
├── addon/
│   ├── Code.gs               # Gmail Add-on — thin client, one HTTP call
│   └── appsscript.json       # OAuth scopes, trigger config
├── backend/
│   ├── app/
│   │   ├── schemas/          # Request/response dataclasses (validation at boundary)
│   │   ├── rules/            # 5 heuristic rules + engine
│   │   ├── llm/              # Claude Haiku analyzer with prompt-injection defense
│   │   ├── scoring.py        # Score blending formula and verdict thresholds
│   │   └── main.py           # Flask routes, auth middleware, error handlers
│   └── requirements.txt
└── docs/
    ├── security.md           # Full security design decisions
    └── step-3-api-contract.md
```
