from app.schemas.response import TriggeredRule

POINTS_PER_RULE = 20
SAFE_THRESHOLD = 30
SUSPICIOUS_THRESHOLD = 70


def compute_score_and_verdict(
    triggered_rules: list[TriggeredRule],
    llm_score: int,
) -> tuple[int, str]:
    """Combine heuristic and LLM signals into a final score (0–100) and verdict."""
    heuristic_score = min(len(triggered_rules) * POINTS_PER_RULE, 100)
    final_score = max(0, min(100, round((heuristic_score + llm_score) / 2)))

    if final_score <= SAFE_THRESHOLD:
        verdict = "safe"
    elif final_score <= SUSPICIOUS_THRESHOLD:
        verdict = "suspicious"
    else:
        verdict = "malicious"

    return final_score, verdict
