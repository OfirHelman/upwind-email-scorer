# API Contract (v1)

The contract between the Gmail Add-on and the backend.

## Add-on → Backend

The Add-on sends 4 fields per email:

- `subject` — email subject line
- `from` — raw From header (e.g., `"PayPal Security" <x@gmail.com>`)
- `reply_to` — raw Reply-To header (can be null)
- `body_html` — raw HTML body

Example:

```json
{
  "subject": "Urgent: verify your account",
  "from": "\"PayPal Security\" <random@gmail.com>",
  "reply_to": "scammer@gmail.com",
  "body_html": "<p>Click <a href='http://bit.ly/x'>here</a></p>"
}
```

**Scope lock:** even if scoring rules change later, the Add-on will only ever send these 4 fields. New rules must extract what they need from these inputs.

## Backend → Add-on

The backend sends back 4 fields:

- `score` — number from 0 to 100
- `verdict` — one of: `"safe"`, `"suspicious"`, `"malicious"`
- `triggered_rules` — list of rules that fired, each with `id` and `label`
- `llm_summary` — 1-sentence explanation from the LLM

Example:

```json
{
  "score": 80,
  "verdict": "malicious",
  "triggered_rules": [
    { "id": "url_shortener", "label": "URL shortener used" },
    { "id": "display_name_spoofing", "label": "Display name spoofing" }
  ],
  "llm_summary": "Creates false urgency and asks for credentials."
}
```
