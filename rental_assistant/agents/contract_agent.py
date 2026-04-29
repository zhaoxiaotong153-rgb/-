import random
from agents import BaseAgent
from models.data_models import (
    AgentMessage, Property, ContractReview, ContractClause, RiskLevel
)
from knowledge import CONTRACT_TEMPLATES


class ContractAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            name="合同审查专家",
            role="contract_review",
            description="审查租赁合同条款，识别风险点，提供法律建议",
        )

    def process(self, input_data: dict) -> AgentMessage:
        properties: list[Property] = input_data.get("properties", [])
        if not properties:
            return self.send_message("未提供房源信息，无法审查合同", confidence=0.0)

        reviews = []
        for prop in properties:
            review = self._review_contract(prop)
            reviews.append(review)

        summary = self._generate_summary(reviews)
        return self.send_message(
            content=summary,
            data={"contract_reviews": reviews},
            confidence=0.88,
        )

    def _review_contract(self, prop: Property) -> ContractReview:
        clauses = []
        risk_count = {"low": 0, "medium": 0, "high": 0}

        risk_key_map = {RiskLevel.LOW: "low", RiskLevel.MEDIUM: "medium", RiskLevel.HIGH: "high"}

        for clause in CONTRACT_TEMPLATES["standard_clauses"]:
            filled_content = self._fill_clause_template(clause["content"], prop)
            risk = self._assess_clause_risk(clause["type"], prop)
            key = risk_key_map[risk]
            risk_count[key] += 1

            clauses.append(ContractClause(
                clause_type=clause["type"],
                content=filled_content,
                risk_level=risk,
                suggestion=self._get_clause_suggestion(clause["type"], risk),
            ))

        for risk_clause in CONTRACT_TEMPLATES["risk_clauses"]:
            if random.random() > 0.4:
                risk_map = {"低风险": RiskLevel.LOW, "中风险": RiskLevel.MEDIUM, "高风险": RiskLevel.HIGH}
                risk = risk_map.get(risk_clause["risk"], RiskLevel.MEDIUM)
                key = risk_key_map[risk]
                risk_count[key] += 1

                clauses.append(ContractClause(
                    clause_type=risk_clause["type"],
                    content=risk_clause["content"],
                    risk_level=risk,
                    suggestion=risk_clause["suggestion"],
                ))

        missing = []
        for item in CONTRACT_TEMPLATES["missing_important"]:
            if random.random() > 0.5:
                missing.append(item)

        if risk_count.get("high", 0) > 0:
            overall_risk = RiskLevel.HIGH
        elif risk_count.get("medium", 0) > 1:
            overall_risk = RiskLevel.MEDIUM
        else:
            overall_risk = RiskLevel.LOW

        summary_text = self._generate_contract_summary(prop, clauses, missing, overall_risk)

        return ContractReview(
            property_id=prop.id,
            overall_risk=overall_risk,
            clauses=clauses,
            missing_clauses=missing,
            summary=summary_text,
        )

    def _fill_clause_template(self, template: str, prop: Property) -> str:
        content = template
        content = content.replace("__元", f"{prop.price}元")
        content = content.replace("__个月", "2个月")
        content = content.replace("__天", "30天")
        content = content.replace("__年__月__日至__年__月__日", "2026年5月1日至2027年4月30日")
        content = content.replace("__", prop.payment_method)
        return content

    def _assess_clause_risk(self, clause_type: str, prop: Property) -> RiskLevel:
        risk_map = {
            "租期": RiskLevel.LOW,
            "租金": RiskLevel.LOW,
            "押金": RiskLevel.MEDIUM if prop.deposit > prop.price else RiskLevel.LOW,
            "维修责任": RiskLevel.MEDIUM,
            "违约责任": RiskLevel.MEDIUM,
            "转租条款": RiskLevel.LOW,
            "用途限制": RiskLevel.LOW,
        }
        return risk_map.get(clause_type, RiskLevel.LOW)

    def _get_clause_suggestion(self, clause_type: str, risk: RiskLevel) -> str:
        suggestions = {
            "押金": "建议确认押金金额不超过一个月租金，并明确退还条件和时间",
            "维修责任": "建议明确区分自然损耗和人为损坏的维修责任",
            "违约责任": "建议违约金不超过两个月租金，并约定双方对等违约责任",
        }
        return suggestions.get(clause_type, "条款基本合理，注意仔细阅读")

    def _generate_contract_summary(self, prop, clauses, missing, overall_risk) -> str:
        risk_emoji = {"低风险": "🟢", "中风险": "🟡", "高风险": "🔴"}
        lines = [f"该房源合同整体风险等级：{risk_emoji.get(overall_risk.value, '⚪')} {overall_risk.value}"]

        high_risk = [c for c in clauses if c.risk_level == RiskLevel.HIGH]
        medium_risk = [c for c in clauses if c.risk_level == RiskLevel.MEDIUM]

        if high_risk:
            lines.append(f"⚠️ 发现 {len(high_risk)} 个高风险条款，需重点关注")
        if medium_risk:
            lines.append(f"⚡ 发现 {len(medium_risk)} 个中风险条款，建议协商修改")
        if missing:
            lines.append(f"📝 缺失 {len(missing)} 个重要条款，建议补充")

        return "；".join(lines)

    def _generate_summary(self, reviews: list[ContractReview]) -> str:
        from knowledge import PROPERTIES
        lines = ["📋 合同审查报告\n"]

        for i, review in enumerate(reviews, 1):
            prop = next((p for p in PROPERTIES if p.id == review.property_id), None)
            title = prop.title if prop else review.property_id

            risk_emoji = {"低风险": "🟢", "中风险": "🟡", "高风险": "🔴"}
            lines.append(f"\n  【房源{i}】{title}")
            lines.append(f"    整体评估：{risk_emoji.get(review.overall_risk.value, '⚪')} {review.overall_risk.value}")
            lines.append(f"    {review.summary}")

            lines.append(f"\n    📑 条款明细：")
            for clause in review.clauses:
                emoji = risk_emoji.get(clause.risk_level.value, "⚪")
                lines.append(f"      {emoji} [{clause.clause_type}] {clause.content}")
                if clause.risk_level != RiskLevel.LOW:
                    lines.append(f"         💡 {clause.suggestion}")

            if review.missing_clauses:
                lines.append(f"\n    ⚠️ 缺失重要条款：")
                for mc in review.missing_clauses:
                    lines.append(f"      ❌ {mc['type']}：{mc['description']}")

        return "\n".join(lines)
