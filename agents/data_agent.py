from __future__ import annotations

import sqlite3
from datetime import date
from .base import AgentResult


class DataAnalysisAgent:
    """负责营业额、上座率、热门时段等经营数据分析。"""

    name = "数据分析 Agent"

    def __init__(self, db_path: str):
        self.db_path = db_path

    def _connect(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def analyze(self) -> AgentResult:
        today = date.today().isoformat()
        with self._connect() as conn:
            revenue = conn.execute(
                "SELECT COALESCE(SUM(amount), 0) AS total FROM orders WHERE order_date = ?",
                (today,),
            ).fetchone()["total"]
            orders = conn.execute(
                "SELECT COUNT(*) AS total FROM orders WHERE order_date = ?", (today,)
            ).fetchone()["total"]
            seats = conn.execute("SELECT COUNT(*) AS total FROM seats").fetchone()["total"]
            using_seats = conn.execute(
                "SELECT COUNT(*) AS total FROM seats WHERE status = '使用中'"
            ).fetchone()["total"]
            active_members = conn.execute(
                "SELECT COUNT(*) AS total FROM members WHERE last_visit >= date('now','-7 day')"
            ).fetchone()["total"]
            hours = conn.execute(
                """
                SELECT strftime('%H', created_at) AS hour, COUNT(*) AS order_count,
                       COALESCE(SUM(amount), 0) AS amount
                FROM orders
                WHERE order_date = ?
                GROUP BY hour
                ORDER BY order_count DESC
                LIMIT 3
                """,
                (today,),
            ).fetchall()

        occupancy = round(using_seats / seats * 100, 1) if seats else 0
        hot_hours = [f"{row['hour']}:00 订单 {row['order_count']} 单，收入 {row['amount']:.2f} 元" for row in hours]
        if not hot_hours:
            hot_hours = ["今天暂时没有订单数据，可以先查看昨日或本周数据。"]

        suggestions = []
        if occupancy >= 80:
            suggestions.append("当前上座率较高，可以提醒前台优先安排空闲座位，并关注排队用户。")
        elif occupancy <= 40:
            suggestions.append("当前上座率偏低，可以在会员群推送限时优惠，提高空闲机器利用率。")
        else:
            suggestions.append("当前上座率比较平稳，可以继续观察晚高峰时段的变化。")

        if revenue < 500:
            suggestions.append("今日营业额还不高，可以结合低活跃会员做一次小范围活动推送。")
        else:
            suggestions.append("今日营业额表现正常，可以重点复盘热门时段的消费来源。")

        return AgentResult(
            title="今日经营数据分析",
            summary=f"今日共有 {orders} 笔订单，营业额 {revenue:.2f} 元，当前上座率 {occupancy}% 。",
            details=[
                f"当前使用中的座位为 {using_seats}/{seats} 台。",
                f"最近 7 天有到店记录的会员数量为 {active_members} 人。",
                "热门时段：" + "；".join(hot_hours),
            ],
            suggestions=suggestions,
            data={
                "revenue": revenue,
                "orders": orders,
                "occupancy": occupancy,
                "active_members": active_members,
                "hot_hours": hot_hours,
            },
        )
