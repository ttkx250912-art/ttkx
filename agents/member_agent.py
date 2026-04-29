from __future__ import annotations

import sqlite3
from .base import AgentResult


class MemberOperationAgent:
    """负责识别低活跃会员和给出活动建议。"""

    name = "会员运营 Agent"

    def __init__(self, db_path: str):
        self.db_path = db_path

    def _connect(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def analyze(self) -> AgentResult:
        with self._connect() as conn:
            low_active = conn.execute(
                """
                SELECT name, phone, balance, total_spent, last_visit
                FROM members
                WHERE last_visit < date('now','-10 day') OR balance < 20
                ORDER BY last_visit ASC, balance ASC
                LIMIT 8
                """
            ).fetchall()
            top_members = conn.execute(
                """
                SELECT name, total_spent, balance, last_visit
                FROM members
                ORDER BY total_spent DESC
                LIMIT 5
                """
            ).fetchall()

        low_details = [
            f"{row['name']}：余额 {row['balance']:.2f} 元，累计消费 {row['total_spent']:.2f} 元，最近到店 {row['last_visit']}"
            for row in low_active
        ]
        if not low_details:
            low_details = ["暂时没有明显低活跃或低余额会员。"]

        top_details = [f"{row['name']}：累计消费 {row['total_spent']:.2f} 元" for row in top_members]

        return AgentResult(
            title="会员运营分析",
            summary=f"系统识别出 {len(low_active)} 名需要重点维护的会员。",
            details=["低活跃/低余额会员："] + low_details + ["高价值会员："] + top_details,
            suggestions=[
                "可以向低活跃会员推送 10 元上机券或充值满减活动，降低流失概率。",
                "对高价值会员可以设置生日提醒、专属座位优先预约等服务，提高复购率。",
                "余额低但最近到店的会员，可以优先推送充值活动。",
            ],
            data={
                "low_active_count": len(low_active),
                "top_member_count": len(top_members),
            },
        )
