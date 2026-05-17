## Security

This is a security tool for a security company, so security decisions 
were treated as first-class throughout the project.

### Implemented

1. Shared-secret API authentication. Every request to /api/v1/analyze 
   must include an X-Addon-Token header matching the token stored in 
   the backend's environment. Without it, the endpoint returns 401. 
   Prevents abuse of the LLM endpoint by random callers.

2. Validation at the boundary. Incoming JSON is parsed into a typed 
   AnalyzeRequest dataclass. Missing fields, wrong types, or over-length 
   fields are rejected with 400. Untrusted data never reaches business 
   logic.

3. Per-field length limits. subject: 1000 chars, headers: 1000 chars, 
   body_html: 200,000 chars.

4. Flask-level request size limit. Requests larger than 256 KB are 
   rejected with 413 before any code touches the body.

5. Prompt-injection defenses (two layers):
   - System prompt instructs Claude to treat anything inside <email> 
     tags as data, and to flag injection attempts explicitly.
   - Email body is sanitized to plain text (HTML tags + scripts stripped) 
     before being sent to the LLM. Reduces attack surface and token cost.

6. Safe HTML parsing. Rule logic uses BeautifulSoup to inspect HTML — 
   never to render or execute it. Scripts are never run.

7. Graceful LLM failure. Network errors, malformed responses, and 
   missing credentials fall back to a safe default rather than crashing 
   the endpoint.

8. Per-rule error isolation. A single buggy rule cannot crash the 
   engine; failures are logged and the other rules continue.

9. Secrets in .env. The Anthropic API key and the auth token live 
   in a .env file that is gitignored. No secrets in code.

10. Generic error responses. Unhandled exceptions return 
    {"error": "Internal server error"} to clients. The full exception 
    is logged server-side. No stack traces, file paths, or library 
    versions are leaked.

### Future work (honest limitations)

- Rate limiting — single shared token has no per-client quotas. 
  Would add Flask-Limiter or move rate limiting to a reverse proxy.
- HTTPS / TLS — local dev runs over HTTP. Production deployment would 
  terminate TLS at the platform.
- Token rotation — shared secret is static. Production would rotate 
  via a secrets manager (AWS Secrets Manager, GCP Secret Manager).
- Logging hygiene refinement — tracebacks logged on unhandled 
  exceptions could in rare cases include snippets of email content. 
  Would add a custom exception serializer in production.
- Per-rule weighting — rules currently contribute uniform 20 pts. 
  With real false-positive/negative data, weights should be tuned.
- Per-rule unit tests — architecture supports them but they weren't 
  built for v1.
- LLM score and narrative tone can occasionally drift apart (e.g., score 56 
  with a 'safe-sounding' summary). Final verdict is still computed correctly 
  from combined score, but I'd tune prompt-to-score consistency in production.
- LLM over-flags legitimate bank notifications that use urgent language 
  ("click here to view secure message"). Production would add domain 
  allowlists for verified senders and a feedback loop for false positives.

### Threat model

- The Add-on is the only trusted client (enforced by shared secret).
- All email content (headers, body, links) is untrusted.
- External LLM responses are untrusted (validated and clamped).
- The backend runs in an environment where .env is not accessible 
  to other processes/users.