from typing import Callable

from app.schemas.request import AnalyzeRequest
from app.schemas.response import TriggeredRule

RuleFunction = Callable[[AnalyzeRequest], TriggeredRule | None]
