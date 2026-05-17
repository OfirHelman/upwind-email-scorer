from __future__ import annotations

from dataclasses import dataclass, asdict


VALID_VERDICTS = ("safe", "suspicious", "malicious")


@dataclass
class TriggeredRule:
    id: str
    label: str


@dataclass
class AnalyzeResponse:
    score: int
    verdict: str
    triggered_rules: list[TriggeredRule]
    llm_summary: str

    def to_dict(self) -> dict:
        return {
            "score": self.score,
            "verdict": self.verdict,
            "triggered_rules": [asdict(rule) for rule in self.triggered_rules],
            "llm_summary": self.llm_summary,
        }
