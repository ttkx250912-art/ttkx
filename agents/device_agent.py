from __future__ import annotations

import sqlite3
from .base import AgentResult


class DeviceMaintenanceAgent:
    """负责设备巡检、维护提醒和故障风险判断。"""

    name = "设备巡检 Agent"

    def __init__(self, db_path: str):
        self.db_path = db_path

    def _connect(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def analyze(self) -> AgentResult:
        with self._connect() as conn:
            risky_devices = conn.execute(
                """
                SELECT code, area, status, use_hours, last_maintenance
                FROM devices
                WHERE status != '正常' OR use_hours >= 500 OR last_maintenance < date('now','-30 day')
                ORDER BY status DESC, use_hours DESC
                LIMIT 10
                """
            ).fetchall()
            normal_count = conn.execute(
                "SELECT COUNT(*) AS total FROM devices WHERE status = '正常'"
            ).fetchone()["total"]
            total_count = conn.execute("SELECT COUNT(*) AS total FROM devices").fetchone()["total"]

        details = [
            f"{row['code']}（{row['area']}）：状态 {row['status']}，累计使用 {row['use_hours']} 小时，上次维护 {row['last_maintenance']}"
            for row in risky_devices
        ]
        if not details:
            details = ["当前没有明显需要维护的设备。"]

        suggestions = []
        if risky_devices:
            suggestions.append("建议优先检查状态异常或累计使用时间超过 500 小时的设备。")
            suggestions.append("如果设备集中在同一区域，可以安排闭店后统一维护，减少对营业的影响。")
        else:
            suggestions.append("设备整体状态正常，可以保持每周一次的例行巡检。")

        return AgentResult(
            title="设备巡检分析",
            summary=f"当前共有 {total_count} 台设备，其中 {normal_count} 台状态正常，{len(risky_devices)} 台需要关注。",
            details=details,
            suggestions=suggestions,
            data={"total": total_count, "normal": normal_count, "risky": len(risky_devices)},
        )
