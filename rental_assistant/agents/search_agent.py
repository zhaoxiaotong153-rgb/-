from agents import BaseAgent
from models.data_models import AgentMessage, Property, UserRequirement, HouseType


class SearchAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            name="房源搜索专家",
            role="search",
            description="根据用户需求智能匹配房源，支持多维度筛选和排序",
        )

    def process(self, input_data: dict) -> AgentMessage:
        requirement: UserRequirement = input_data.get("requirement")
        properties: list[Property] = input_data.get("properties", [])

        if not requirement:
            return self.send_message("未提供用户需求，无法搜索房源", confidence=0.0)

        matched = self._filter_properties(requirement, properties)
        scored = self._score_properties(requirement, matched)
        scored.sort(key=lambda x: x[1], reverse=True)
        results = [prop for prop, score in scored]

        summary = self._generate_summary(requirement, results)

        return self.send_message(
            content=summary,
            data={"matched_properties": results, "scores": {p.id: s for p, s in scored}},
            confidence=0.9 if results else 0.3,
        )

    def _filter_properties(self, req: UserRequirement, properties: list[Property]) -> list[Property]:
        filtered = []
        for prop in properties:
            if req.city and prop.location.city != req.city:
                continue
            if req.district and prop.location.district != req.district:
                continue
            if not (req.budget_min <= prop.price <= req.budget_max):
                continue
            if req.house_type and prop.house_type != req.house_type:
                continue
            if not (req.area_min <= prop.area <= req.area_max):
                continue
            if req.bedrooms and prop.bedrooms < req.bedrooms:
                continue
            if req.orientation and prop.orientation != req.orientation:
                continue
            if req.decoration and prop.decoration != req.decoration:
                continue
            if req.subway_required and prop.location.distance_to_subway > req.max_distance_to_subway:
                continue
            if req.facilities_required:
                if not all(f in prop.facilities for f in req.facilities_required):
                    continue
            filtered.append(prop)
        return filtered

    def _score_properties(self, req: UserRequirement, properties: list[Property]) -> list[tuple]:
        scored = []
        for prop in properties:
            score = 0.0
            budget_mid = (req.budget_min + req.budget_max) / 2
            price_diff = abs(prop.price - budget_mid) / budget_mid
            score += max(0, 30 - price_diff * 30)

            if prop.orientation in [req.orientation]:
                score += 15
            elif prop.orientation in ["南", "东南", "西南"]:
                score += 10

            if prop.location.distance_to_subway <= 0.5:
                score += 20
            elif prop.location.distance_to_subway <= 1.0:
                score += 15
            elif prop.location.distance_to_subway <= 2.0:
                score += 8

            facility_match = len(set(req.facilities_required) & set(prop.facilities))
            if req.facilities_required:
                score += (facility_match / len(req.facilities_required)) * 20
            else:
                score += min(len(prop.facilities) / 8, 1.0) * 15

            if prop.decoration.value in ["精装", "豪装"]:
                score += 10
            elif prop.decoration.value == "简装":
                score += 5

            scored.append((prop, round(score, 1)))
        return scored

    def _generate_summary(self, req: UserRequirement, results: list[Property]) -> str:
        lines = [f"🔍 房源搜索结果：根据您的需求，共找到 {len(results)} 套匹配房源\n"]

        if not results:
            lines.append("❌ 未找到完全匹配的房源，建议：")
            lines.append("  • 适当扩大预算范围")
            lines.append("  • 考虑周边区域")
            lines.append("  • 放宽部分非核心需求")
            return "\n".join(lines)

        for i, prop in enumerate(results[:5], 1):
            lines.append(f"\n  【房源{i}】{prop.title}")
            lines.append(f"    📍 位置：{prop.location.district} {prop.location.street}")
            lines.append(f"    💰 租金：{prop.price}元/月 ({prop.payment_method})")
            lines.append(f"    📐 面积：{prop.area}㎡ | {prop.bedrooms}室{prop.living_rooms}厅")
            lines.append(f"    🧭 朝向：{prop.orientation.value} | 🏠 楼层：{prop.floor}")
            lines.append(f"    🚇 地铁：{prop.location.distance_to_subway}km")
            lines.append(f"    🔧 配置：{', '.join(prop.facilities[:5])}{'...' if len(prop.facilities) > 5 else ''}")

        if len(results) > 5:
            lines.append(f"\n  ...还有 {len(results) - 5} 套房源未显示")

        return "\n".join(lines)
