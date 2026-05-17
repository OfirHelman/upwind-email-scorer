import logging

from app.rules.base import AnalyzeRequest, RuleFunction, TriggeredRule
from app.rules.rule_from_replyto_mismatch import check as from_replyto_mismatch
from app.rules.rule_link_text_mismatch import check as link_text_mismatch
from app.rules.rule_url_shortener import check as url_shortener
from app.rules.rule_raw_ip_link import check as raw_ip_link
from app.rules.rule_display_name_spoofing import check as display_name_spoofing


logger = logging.getLogger(__name__)


RULES: list[RuleFunction] = [
    from_replyto_mismatch,
    link_text_mismatch,
    url_shortener,
    raw_ip_link,
    display_name_spoofing,
]


def run_rules(request: AnalyzeRequest) -> list[TriggeredRule]:
    """Run all heuristic rules and return the list of rules that fired."""
    triggered: list[TriggeredRule] = []

    for rule in RULES:
        try:
            result = rule(request)
        except Exception:
            logger.warning("Rule %s crashed", rule.__name__, exc_info=True)
            continue

        if result is not None:
            triggered.append(result)

    return triggered
