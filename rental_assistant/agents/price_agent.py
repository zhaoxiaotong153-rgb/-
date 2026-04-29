from agents import BaseAgent
from models.data_models import AgentMessage, Property, PriceAnalysis
from knowledge import DISTRICT_PRICE_DATA, PROPERTIES


class PriceAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            name="价格分析专家",
            role="price_analysis",
            description="分析租金合理性，对比市场均价，提供价格趋势判断",
        )

    def process(self, input_data: dict) -> AgentMessage:
        properties: list[Property] = input_data.get("properties", [])
        if not properties:
            return self.send_message("未提供房源信息，无法进行价格分析", confidence=0.0)

        analyses = []
        for prop in properties:
            analysis = self._analyze_price(prop)
            analyses.append(analysis)

        summary = self._generate_summary(analyses)
        return self.send_message(
            content=summary,
            data={"price_analyses": analyses},
            confidence=0.85,
        )

    def _analyze_price(self, prop: Property) -> PriceAnalysis:
        district_data = DISTRICT_PRICE_DATA.get(prop.location.district, {})
        market_avg_per_sqm = district_data.get("avg_price_per_sqm", 50)
        price_trend = district_data.get("price_trend", "数据不足")

        price_per_sqm = round(prop.price / prop.area, 1)
        market_avg_price = round(market_avg_per_sqm * prop.area, 0)
        discount_rate = round((market_avg_price - prop.price) / market_avg_price * 100, 1)

        comparables = self._find_comparables(prop)

        if discount_rate > 10:
            price_level = "低于市场价"
            suggestion = "该房源价格明显低于市场均价，性价比高，但需注意是否存在隐性问题（如房屋状况、产权等）"
        elif discount_rate > 0:
            price_level = "略低于市场价"
            suggestion = "该房源价格合理偏低，有一定议价空间，建议尝试小幅砍价"
        elif discount_rate > -10:
            price_level = "接近市场价"
            suggestion = "该房源价格与市场均价基本持平，属于正常范围"
        else:
            price_level = "高于市场价"
            suggestion = "该房源价格偏高，建议与房东协商降价或寻找其他房源"

        return PriceAnalysis(
            property_id=prop.id,
            market_avg_price=market_avg_price,
            price_per_sqm=price_per_sqm,
            market_avg_price_per_sqm=market_avg_per_sqm,
            price_level=price_level,
            discount_rate=discount_rate,
            comparable_properties=comparables,
            price_trend=price_trend,
            suggestion=suggestion,
        )

    def _find_comparables(self, prop: Property) -> list[dict]:
        comparables = []
        for p in PROPERTIES:
            if p.id == prop.id:
                continue
            if p.location.district == prop.location.district and p.house_type == prop.house_type:
                comparables.append({
                    "id": p.id,
                    "title": p.title,
                    "price": p.price,
                    "area": p.area,
                    "price_per_sqm": round(p.price / p.area, 1),
                })
        return comparables[:3]

    def _generate_summary(self, analyses: list[PriceAnalysis]) -> str:
        lines = ["💰 价格分析报告\n"]

        for i, a in enumerate(analyses, 1):
            prop = next((p for p in PROPERTIES if p.id == a.property_id), None)
            title = prop.title if prop else a.property_id

            emoji = "🟢" if a.discount_rate > 0 else "🟡" if a.discount_rate > -10 else "🔴"
            lines.append(f"\n  {emoji} 【房源{i}】{title}")
            lines.append(f"    📊 该房源：{a.price_per_sqm}元/㎡ | 市场均价：{a.market_avg_price_per_sqm}元/㎡")
            lines.append(f"    📈 该房源月租：{prop.price}元 | 市场参考价：{a.market_avg_price}元")
            lines.append(f"    📉 价格水平：{a.price_level}（偏差{a.discount_rate:+.1f}%）")
            lines.append(f"    📊 区域趋势：{a.price_trend}")
            lines.append(f"    💡 建议：{a.suggestion}")

            if a.comparable_properties:
                lines.append(f"    🔄 同区域可比房源：")
                for cp in a.comparable_properties:
                    lines.append(f"       - {cp['title']}：{cp['price']}元/月（{cp['price_per_sqm']}元/㎡）")

        return "\n".join(lines)
