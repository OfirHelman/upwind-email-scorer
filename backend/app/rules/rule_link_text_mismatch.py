import re
from urllib.parse import urlparse

from bs4 import BeautifulSoup

from app.rules.base import AnalyzeRequest, TriggeredRule


_TLD_PATTERN = re.compile(r"\.[a-zA-Z]{2,}")


def _extract_domain(url: str) -> str | None:
    if not url:
        return None

    netloc = urlparse(url).netloc.strip().lower()
    if not netloc:
        return None

    if netloc.startswith("www."):
        netloc = netloc[4:]

    return netloc or None


def _looks_like_url(text: str) -> bool:
    stripped = text.strip()
    if not stripped:
        return False

    lowered = stripped.lower()
    if "http://" in lowered or "https://" in lowered or "www." in lowered:
        return True

    return bool(_TLD_PATTERN.search(stripped))


def check(request: AnalyzeRequest) -> TriggeredRule | None:
    """Fires when an <a> tag's visible text looks like a URL but points to a different domain."""
    try:
        soup = BeautifulSoup(request.body_html, "html.parser")
    except Exception:
        return None

    for a_tag in soup.find_all("a", href=True):
        href = a_tag["href"]
        display_text = a_tag.get_text(strip=True)

        if not _looks_like_url(display_text):
            continue

        text_for_parse = display_text
        if "://" not in text_for_parse:
            text_for_parse = "http://" + text_for_parse.lstrip("/")

        text_domain = _extract_domain(text_for_parse)
        href_domain = _extract_domain(href)

        if text_domain is None or href_domain is None:
            continue

        if text_domain != href_domain:
            return TriggeredRule(
                id="link_text_mismatch",
                label="Link text doesn't match URL",
            )

    return None
