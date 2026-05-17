import re
from email.utils import parseaddr

from app.rules.base import AnalyzeRequest, TriggeredRule


BRAND_DOMAINS: dict[str, frozenset[str]] = {
    "paypal": frozenset({"paypal.com"}),
    "amazon": frozenset({"amazon.com", "amazon.co.uk", "amazon.de"}),
    "microsoft": frozenset({"microsoft.com", "outlook.com", "office.com", "live.com"}),
    "google": frozenset({"google.com", "gmail.com", "googlemail.com"}),
    "apple": frozenset({"apple.com", "icloud.com", "me.com"}),
    "netflix": frozenset({"netflix.com"}),
    "facebook": frozenset({"facebook.com", "fb.com"}),
    "instagram": frozenset({"instagram.com"}),
    "linkedin": frozenset({"linkedin.com"}),
    "dropbox": frozenset({"dropbox.com", "dropboxmail.com"}),
    "github": frozenset({"github.com"}),
    "chase": frozenset({"chase.com"}),
    "wellsfargo": frozenset({"wellsfargo.com"}),
    "bankofamerica": frozenset({"bankofamerica.com"}),
}


def _extract_domain(address: str) -> str | None:
    if "@" not in address:
        return None

    domain = address.rsplit("@", 1)[1].strip().lower()
    return domain or None


def _domain_matches(domain: str, legit_domains: frozenset[str]) -> bool:
    return any(
        domain == legit or domain.endswith("." + legit)
        for legit in legit_domains
    )


def check(request: AnalyzeRequest) -> TriggeredRule | None:
    """Fires when the From display name names a known brand but the email domain isn't that brand's."""
    display_name, address = parseaddr(request.from_)
    if not display_name or not address:
        return None

    display_lower = display_name.lower()
    domain = _extract_domain(address)
    if domain is None:
        return None

    for keyword, legit_domains in BRAND_DOMAINS.items():
        if not re.search(rf"\b{re.escape(keyword)}\b", display_lower):
            continue

        if not _domain_matches(domain, legit_domains):
            return TriggeredRule(
                id="display_name_spoofing",
                label="Display name claims a known service but the domain doesn't match",
            )

    return None
