from datetime import datetime
from agents import BaseAgent
from agents.search_agent import SearchAgent
from agents.price_agent import PriceAgent
from agents.contract_agent import ContractAgent
from agents.negotiation_agent import NegotiationAgent
from agents.community_agent import CommunityAgent
from models.data_models import (
    UserRequirement, Property, RentalReport, AgentMessage,
    PriceAnalysis, ContractReview, NegotiationStrategy, CommunityEvaluation
)
from knowledge import PROPERTIES


class Orchestrator:
    def __init__(self):
        self.search_agent = SearchAgent()
        self.price_agent = PriceAgent()
        self.contract_agent = ContractAgent()
        self.negotiation_agent = NegotiationAgent()
        self.community_agent = CommunityAgent()
        self.agents: dict[str, BaseAgent] = {
            "search": self.search_agent,
            "price": self.price_agent,
            "contract": self.contract_agent,
            "negotiation": self.negotiation_agent,
            "community": self.community_agent,
        }
        self.workflow_log: list[dict] = []
        self.agent_communications: list[dict] = []

    def run(self, requirement: UserRequirement) -> RentalReport:
        start_time = datetime.now()
        self._log("orchestrator", "系统启动", f"开始处理用户租赁需求：{requirement.city} {requirement.district}")

        report = RentalReport(user_requirement=requirement)

        self._log("orchestrator", "调度搜索Agent", "将用户需求发送给房源搜索专家")
        search_result = self._step_search(requirement)
        report.agent_messages.append(search_result)
        report.matched_properties = search_result.data.get("matched_properties", [])

        if not report.matched_properties:
            self._log("orchestrator", "搜索结束", "未找到匹配房源，流程终止")
            report.final_recommendation = self._generate_no_result_recommendation(requirement)
            return report

        top_properties = report.matched_properties[:3]

        self._log("orchestrator", "调度价格Agent", f"对{len(top_properties)}套房源进行价格分析")
        self._broadcast_result(search_result, [self.price_agent])
        price_result = self._step_price(top_properties)
        report.agent_messages.append(price_result)
        report.price_analyses = price_result.data.get("price_analyses", [])

        self._log("orchestrator", "调度合同Agent", f"对{len(top_properties)}套房源进行合同审查")
        self._broadcast_result(search_result, [self.contract_agent])
        contract_result = self._step_contract(top_properties)
        report.agent_messages.append(contract_result)
        report.contract_reviews = contract_result.data.get("contract_reviews", [])

        self._log("orchestrator", "调度谈判Agent", "结合价格分析结果制定谈判策略")
        self._broadcast_result(price_result, [self.negotiation_agent])
        negotiation_result = self._step_negotiation(top_properties, report.price_analyses)
        report.agent_messages.append(negotiation_result)
        report.negotiation_strategies = negotiation_result.data.get("negotiation_strategies", [])

        self._log("orchestrator", "调度社区Agent", f"评估{len(top_properties)}套房源所在社区")
        self._broadcast_result(search_result, [self.community_agent])
        community_result = self._step_community(top_properties)
        report.agent_messages.append(community_result)
        report.community_evaluations = community_result.data.get("community_evaluations", [])

        self._log("orchestrator", "综合评估", "汇总所有Agent分析结果，生成最终推荐")
        report.final_recommendation = self._generate_final_recommendation(report)

        elapsed = (datetime.now() - start_time).total_seconds()
        self._log("orchestrator", "流程完成", f"所有Agent协作完成，耗时{elapsed:.2f}秒")

        return report

    def _step_search(self, requirement: UserRequirement) -> AgentMessage:
        result = self.search_agent.process({
            "requirement": requirement,
            "properties": PROPERTIES,
        })
        self._record_communication("orchestrator", self.search_agent.name, "搜索房源", result.content[:100])
        return result

    def _step_price(self, properties: list[Property]) -> AgentMessage:
        result = self.price_agent.process({"properties": properties})
        self._record_communication("orchestrator", self.price_agent.name, "价格分析", result.content[:100])
        return result

    def _step_contract(self, properties: list[Property]) -> AgentMessage:
        result = self.contract_agent.process({"properties": properties})
        self._record_communication("orchestrator", self.contract_agent.name, "合同审查", result.content[:100])
        return result

    def _step_negotiation(self, properties: list[Property], price_analyses: list[PriceAnalysis]) -> AgentMessage:
        result = self.negotiation_agent.process({
            "properties": properties,
            "price_analyses": price_analyses,
        })
        self._record_communication("orchestrator", self.negotiation_agent.name, "谈判策略", result.content[:100])
        return result

    def _step_community(self, properties: list[Property]) -> AgentMessage:
        result = self.community_agent.process({"properties": properties})
        self._record_communication("orchestrator", self.community_agent.name, "社区评估", result.content[:100])
        return result

    def _broadcast_result(self, message: AgentMessage, target_agents: list[BaseAgent]):
        for agent in target_agents:
            agent.receive_message(message)
            self._record_communication(
                message.agent_name, agent.name, "信息传递",
                f"传递{message.agent_role}分析结果"
            )

    def _log(self, source: str, action: str, detail: str):
        self.workflow_log.append({
            "timestamp": datetime.now().isoformat(),
            "source": source,
            "action": action,
            "detail": detail,
        })

    def _record_communication(self, from_agent: str, to_agent: str, action: str, detail: str):
        self.agent_communications.append({
            "timestamp": datetime.now().isoformat(),
            "from": from_agent,
            "to": to_agent,
            "action": action,
            "detail": detail,
        })

    def _generate_no_result_recommendation(self, req: UserRequirement) -> str:
        return (
            f"很抱歉，根据您的需求（{req.city} {req.district}，"
            f"预算{req.budget_min}-{req.budget_max}元），"
            f"暂时没有找到合适的房源。\n\n"
            f"💡 建议：\n"
            f"  1. 适当扩大预算范围（当前：{req.budget_min}-{req.budget_max}元）\n"
            f"  2. 考虑周边区域（如扩大到相邻区域）\n"
            f"  3. 放宽部分非核心需求（如朝向、装修等）\n"
            f"  4. 考虑合租方式以降低成本"
        )

    def _generate_final_recommendation(self, report: RentalReport) -> str:
        lines = ["🎯 最终推荐报告", "=" * 50]

        if not report.matched_properties:
            return self._generate_no_result_recommendation(report.user_requirement)

        best_property = report.matched_properties[0]
        best_analysis = next(
            (a for a in report.price_analyses if a.property_id == best_property.id), None
        )
        best_review = next(
            (r for r in report.contract_reviews if r.property_id == best_property.id), None
        )
        best_strategy = next(
            (s for s in report.negotiation_strategies if s.property_id == best_property.id), None
        )

        lines.append(f"\n🏆 最佳推荐：{best_property.title}")
        lines.append(f"📍 位置：{best_property.location.city} {best_property.location.district} {best_property.location.street}")
        lines.append(f"💰 租金：{best_property.price}元/月")
        lines.append(f"📐 面积：{best_property.area}㎡ | {best_property.bedrooms}室{best_property.living_rooms}厅")
        lines.append(f"🧭 朝向：{best_property.orientation.value} | 🏠 装修：{best_property.decoration.value}")
        lines.append(f"🚇 地铁距离：{best_property.location.distance_to_subway}km")

        if best_analysis:
            lines.append(f"\n📊 价格评估：{best_analysis.price_level}（偏差{best_analysis.discount_rate:+.1f}%）")
            if best_analysis.discount_rate > 0:
                lines.append(f"   ✅ 低于市场均价，性价比不错")
            elif best_analysis.discount_rate > -5:
                lines.append(f"   ⚖️ 接近市场均价，价格合理")
            else:
                lines.append(f"   ⚠️ 高于市场均价，建议议价")

        if best_review:
            risk_emoji = {"低风险": "🟢", "中风险": "🟡", "高风险": "🔴"}
            lines.append(f"\n📋 合同风险：{risk_emoji.get(best_review.overall_risk.value, '⚪')} {best_review.overall_risk.value}")

        if best_strategy:
            lines.append(f"\n🤝 建议目标价：{best_strategy.target_price}元/月")
            lines.append(f"   底线价格：{best_strategy.bottom_price}元/月")
            lines.append(f"   可节省：{best_property.price - best_strategy.target_price:.0f} - {best_property.price - best_strategy.bottom_price:.0f}元/月")

        lines.append(f"\n💡 综合建议：")

        if best_analysis and best_analysis.discount_rate > 5:
            lines.append("  • 该房源价格低于市场均价，性价比高，建议尽快签约")
        elif best_analysis and best_analysis.discount_rate < -5:
            lines.append("  • 该房源价格偏高，建议积极议价或考虑其他房源")
        else:
            lines.append("  • 该房源价格合理，可以适度议价争取优惠")

        if best_review and best_review.overall_risk.value == "高风险":
            lines.append("  • ⚠️ 合同存在高风险条款，签约前务必仔细审查并协商修改")
        elif best_review and best_review.missing_clauses:
            lines.append("  • 📝 合同有缺失条款，建议补充完善后再签约")

        lines.append("  • 签约前实地看房，确认房屋实际状况与描述一致")
        lines.append("  • 入住前拍照记录房屋现状，避免退租纠纷")

        lines.append(f"\n{'=' * 50}")
        lines.append(f"📋 本次分析由 {len(self.agents)} 个专业Agent协作完成")
        lines.append(f"🔄 Agent间共发生 {len(self.agent_communications)} 次协作通信")

        return "\n".join(lines)

    def get_workflow_summary(self) -> str:
        lines = ["🔄 Agent协作流程", "=" * 40]
        for log in self.workflow_log:
            lines.append(f"  [{log['source']}] {log['action']}: {log['detail']}")
        lines.append(f"\n📡 Agent通信记录：")
        for comm in self.agent_communications:
            lines.append(f"  {comm['from']} → {comm['to']}: {comm['action']} - {comm['detail']}")
        return "\n".join(lines)

    def get_agent_status(self) -> str:
        lines = ["🤖 Agent状态面板", "=" * 40]
        for name, agent in self.agents.items():
            info = agent.get_info()
            lines.append(f"  [{info['role']}] {info['name']}")
            lines.append(f"    描述：{info['description']}")
            lines.append(f"    发送消息：{info['messages_sent']} | 协作次数：{info['collaborations']}")
        return "\n".join(lines)
