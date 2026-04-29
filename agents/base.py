from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List


@dataclass
class AgentResult:
    """统一的 Agent 输出结构，方便前端展示。"""

    title: str
    summary: str
    details: List[str]
    suggestions: List[str]
    data: Dict[str, Any]
