from urllib.parse import urlparse

from bs4 import BeautifulSoup

from app.rules.base import AnalyzeRequest, TriggeredRule


SHORTENERS = frozenset({
    "bit.ly",
    "tinyurl.com",
    "t.co",
    "goo.gl",
    "ow.ly",
    "is.gd",
    "buff.ly",
    "rebrand.ly",
    "cutt.ly",
    "shorturl.at",
    "tiny.cc",
    "lnkd.in",
})


def _extract_domain(url: str) -> str | None:
    if not url:
        return None

    netloc = urlparse(url).netloc.strip().lower()
    if not netloc:
        return None

    if netloc.startswith("www."):
        netloc = netloc[4:]

    return netloc or None


def check(request: AnalyzeRequest) -> TriggeredRule | None:
    """Fires when any <a> href uses a known URL-shortener domain."""
    try:
        soup = BeautifulSoup(request.body_html, "html.parser")
    except Exception:
        return None

    for a_tag in soup.find_all("a", href=True):
        domain = _extract_domain(a_tag["href"])
        if domain is None:
            continue

        if domain in SHORTENERS:
            return TriggeredRule(
                id="url_shortener",
                label="Link uses a URL shortener",
            )

    return None
