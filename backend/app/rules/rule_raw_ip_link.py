import ipaddress
from urllib.parse import urlparse

from bs4 import BeautifulSoup

from app.rules.base import AnalyzeRequest, TriggeredRule


def _is_ip_address(host: str | None) -> bool:
    if not host:
        return False

    candidate = host.strip()
    if candidate.startswith("[") and candidate.endswith("]"):
        candidate = candidate[1:-1]

    try:
        ipaddress.ip_address(candidate)
    except ValueError:
        return False

    return True


def check(request: AnalyzeRequest) -> TriggeredRule | None:
    """Fires when any <a> href points to a raw IPv4 or IPv6 address instead of a domain."""
    try:
        soup = BeautifulSoup(request.body_html, "html.parser")
    except Exception:
        return None

    for a_tag in soup.find_all("a", href=True):
        host = urlparse(a_tag["href"]).hostname
        if _is_ip_address(host):
            return TriggeredRule(
                id="raw_ip_link",
                label="Link uses a raw IP address",
            )

    return None
