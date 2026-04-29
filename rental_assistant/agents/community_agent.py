from agents import BaseAgent
from models.data_models import AgentMessage, Property, CommunityEvaluation
from knowledge import COMMUNITY_DATA


class CommunityAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            name="社区评估专家",
            role="community_evaluation",
            description="评估社区环境、安全、便利性，提供居住体验参考",
        )

    def process(self, input_data: dict) -> AgentMessage:
        properties: list[Property] = input_data.get("properties", [])
        if not properties:
            return self.send_message("未提供房源信息，无法评估社区", confidence=0.0)

        evaluated_districts = set()
        evaluations = []

        for prop in properties:
            if prop.location.district not in evaluated_districts:
                evaluation = self._evaluate_community(prop)
                evaluations.append(evaluation)
                evaluated_districts.add(prop.location.district)

        summary = self._generate_summary(evaluations)
        return self.send_message(
            content=summary,
            data={"community_evaluations": evaluations},
            confidence=0.80,
        )

    def _evaluate_community(self, prop: Property) -> CommunityEvaluation:
        district = prop.location.district
        data = COMMUNITY_DATA.get(district, {})

        if not data:
            return CommunityEvaluation(
                district=district,
                safety_score=7.0,
                convenience_score=7.0,
                environment_score=7.0,
                traffic_score=7.0,
                overall_score=7.0,
                nearby_facilities=["数据不足"],
                pros=["暂无数据"],
                cons=["暂无数据"],
            )

        safety = data["safety_score"]
        convenience = data["convenience_score"]
        environment = data["environment_score"]
        traffic = data["traffic_score"]

        if prop.location.distance_to_subway <= 0.5:
            traffic = min(traffic + 0.5, 10.0)
        elif prop.location.distance_to_subway > 2.0:
            traffic = max(traffic - 0.5, 5.0)

        overall = round((safety * 0.25 + convenience * 0.25 + environment * 0.25 + traffic * 0.25), 1)

        return CommunityEvaluation(
            district=district,
            safety_score=safety,
            convenience_score=convenience,
            environment_score=environment,
            traffic_score=traffic,
            overall_score=overall,
            nearby_facilities=data.get("nearby_facilities", []),
            pros=data.get("pros", []),
            cons=data.get("cons", []),
        )

    def _score_bar(self, score: float) -> str:
        filled = int(score)
        empty = 10 - filled
        return "█" * filled + "░" * empty + f" {score}/10"

    def _generate_summary(self, evaluations: list[CommunityEvaluation]) -> str:
        lines = ["🏘️ 社区评估报告\n"]

        for i, ev in enumerate(evaluations, 1):
            lines.append(f"\n  【区域{i}】{ev.district}")
            lines.append(f"    综合评分：{self._score_bar(ev.overall_score)}")
            lines.append(f"    🛡️ 安全指数：{self._score_bar(ev.safety_score)}")
            lines.append(f"    🏪 便利指数：{self._score_bar(ev.convenience_score)}")
            lines.append(f"    🌳 环境指数：{self._score_bar(ev.environment_score)}")
            lines.append(f"    🚇 交通指数：{self._score_bar(ev.traffic_score)}")

            lines.append(f"\n    📍 周边配套：{', '.join(ev.nearby_facilities)}")

            lines.append(f"\n    ✅ 优势：")
            for pro in ev.pros:
                lines.append(f"      • {pro}")

            lines.append(f"\n    ❌ 不足：")
            for con in ev.cons:
                lines.append(f"      • {con}")

        return "\n".join(lines)
