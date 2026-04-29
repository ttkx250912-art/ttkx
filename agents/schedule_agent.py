from __future__ import annotations

import sqlite3
from .base import AgentResult


class ScheduleAgent:
    """负责根据订单时段和座位情况给出排班建议。"""

    name = "排班建议 Agent"

    def __init__(self, db_path: str):
        self.db_path = db_path

    def _connect(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def analyze(self) -> AgentResult:
        with self._connect() as conn:
            hourly = conn.execute(
                """
                SELECT strftime('%H', created_at) AS hour, COUNT(*) AS order_count
                FROM orders
                WHERE order_date >= date('now','-7 day')
                GROUP BY hour
                ORDER BY order_count DESC
                LIMIT 5
                """
            ).fetchall()

        details = []
        suggestions = []
        for row in hourly:
            hour = int(row["hour"])
            count = row["order_count"]
            details.append(f"{hour}:00 左右最近一周订单量 {count} 单")
            if count >= 6:
                suggestions.append(f"{hour}:00 前后客流较高，建议安排 2 名员工同时在岗。")
            else:
                suggestions.append(f"{hour}:00 前后可以保持 1 名员工在岗，并关注临时开黑用户。")

        if not details:
            details = ["最近一周订单数据不足，暂时无法判断明显高峰。"]
            suggestions = ["可以先按照下午 14:00 到晚上 22:00 作为重点营业时段安排人员。"]

        return AgentResult(
            title="排班建议分析",
            summary="系统根据最近一周订单时段，给出了前台和巡场人员的安排参考。",
            details=details,
            suggestions=suggestions[:5],
            data={"hour_count": len(hourly)},
        )
