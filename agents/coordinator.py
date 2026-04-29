from __future__ import annotations

from datetime import datetime
from typing import List
from .base import AgentResult
from .data_agent import DataAnalysisAgent
from .device_agent import DeviceMaintenanceAgent
from .member_agent import MemberOperationAgent
from .schedule_agent import ScheduleAgent


class CoordinatorAgent:
    """总控 Agent：根据管理员问题选择合适的子 Agent，并整合结果。"""

    def __init__(self, db_path: str):
        self.data_agent = DataAnalysisAgent(db_path)
        self.member_agent = MemberOperationAgent(db_path)
        self.device_agent = DeviceMaintenanceAgent(db_path)
        self.schedule_agent = ScheduleAgent(db_path)

    def route(self, question: str) -> List[AgentResult]:
        text = question.strip().lower()
        results: List[AgentResult] = []

        if any(key in text for key in ["会员", "充值", "余额", "活动", "优惠", "流失"]):
            results.append(self.member_agent.analyze())
        if any(key in text for key in ["设备", "机器", "电脑", "故障", "维修", "巡检", "维护"]):
            results.append(self.device_agent.analyze())
        if any(key in text for key in ["排班", "员工", "客流", "高峰", "人手"]):
            results.append(self.schedule_agent.analyze())
        if any(key in text for key in ["营业", "收入", "订单", "上座", "座位", "使用率", "今天", "日报"]):
            results.append(self.data_agent.analyze())

        if not results:
            results = [
                self.data_agent.analyze(),
                self.member_agent.analyze(),
                self.device_agent.analyze(),
                self.schedule_agent.analyze(),
            ]
        return results

    def daily_report(self) -> str:
        sections = [
            self.data_agent.analyze(),
            self.member_agent.analyze(),
            self.device_agent.analyze(),
            self.schedule_agent.analyze(),
        ]
        lines = [
            "电竞馆 AI 智能运营日报",
            f"生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M')}",
            "",
        ]
        for item in sections:
            lines.append(f"【{item.title}】")
            lines.append(item.summary)
            lines.append("主要信息：")
            lines.extend([f"- {detail}" for detail in item.details[:8]])
            lines.append("建议：")
            lines.extend([f"- {suggestion}" for suggestion in item.suggestions[:5]])
            lines.append("")
        return "\n".join(lines)
