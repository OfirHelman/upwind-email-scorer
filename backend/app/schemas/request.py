from __future__ import annotations

from dataclasses import dataclass

MAX_SUBJECT_LEN = 1000
MAX_HEADER_LEN = 1000
MAX_BODY_LEN = 200_000


@dataclass
class AnalyzeRequest:
    subject: str
    from_: str
    reply_to: str | None
    body_html: str

    @classmethod
    def from_dict(cls, data: dict) -> AnalyzeRequest:
        if not isinstance(data, dict):
            raise ValueError("Request body must be a JSON object")

        for field in ("subject", "from", "body_html"):
            if field not in data:
                raise ValueError(f"Missing required field: '{field}'")

        subject = data["subject"]
        from_ = data["from"]
        body_html = data["body_html"]
        reply_to = data.get("reply_to")

        if not isinstance(subject, str):
            raise ValueError("Field 'subject' must be a string")
        if not isinstance(from_, str):
            raise ValueError("Field 'from' must be a string")
        if not isinstance(body_html, str):
            raise ValueError("Field 'body_html' must be a string")
        if reply_to is not None and not isinstance(reply_to, str):
            raise ValueError("Field 'reply_to' must be a string or null")

        if len(subject) > MAX_SUBJECT_LEN:
            raise ValueError(f"Field 'subject' exceeds maximum length of {MAX_SUBJECT_LEN} characters")
        if len(from_) > MAX_HEADER_LEN:
            raise ValueError(f"Field 'from' exceeds maximum length of {MAX_HEADER_LEN} characters")
        if reply_to is not None and len(reply_to) > MAX_HEADER_LEN:
            raise ValueError(f"Field 'reply_to' exceeds maximum length of {MAX_HEADER_LEN} characters")
        if len(body_html) > MAX_BODY_LEN:
            raise ValueError(f"Field 'body_html' exceeds maximum length of {MAX_BODY_LEN} characters")

        return cls(
            subject=subject,
            from_=from_,
            reply_to=reply_to,
            body_html=body_html,
        )
