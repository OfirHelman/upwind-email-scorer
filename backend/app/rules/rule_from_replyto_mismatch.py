from email.utils import parseaddr

from app.rules.base import AnalyzeRequest, TriggeredRule


def _extract_domain(raw_header: str | None) -> str | None:
    if not raw_header:
        return None

    _, address = parseaddr(raw_header)
    if "@" not in address:
        return None

    domain = address.rsplit("@", 1)[1].strip().lower()
    return domain or None


def check(request: AnalyzeRequest) -> TriggeredRule | None:
    """Fires when the From-address domain differs from the Reply-To-address domain."""
    from_domain = _extract_domain(request.from_)
    reply_to_domain = _extract_domain(request.reply_to)

    if from_domain is None or reply_to_domain is None:
        return None

    if from_domain != reply_to_domain:
        return TriggeredRule(
            id="from_replyto_mismatch",
            label="From and Reply-To domains don't match",
        )

    return None
