from agents import BaseAgent
from models.data_models import AgentMessage, Property, NegotiationStrategy, PriceAnalysis
from knowledge import DISTRICT_PRICE_DATA


class NegotiationAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            name="谈判策略专家",
            role="negotiation",
            description="制定租金谈判策略，提供砍价技巧和谈判步骤",
        )

    def process(self, input_data: dict) -> AgentMessage:
        properties: list[Property] = input_data.get("properties", [])
        price_analyses: list[PriceAnalysis] = input_data.get("price_analyses", [])
        if not properties:
            return self.send_message("未提供房源信息，无法制定谈判策略", confidence=0.0)

        strategies = []
        for prop in properties:
            analysis = next((a for a in price_analyses if a.property_id == prop.id), None)
            strategy = self._create_strategy(prop, analysis)
            strategies.append(strategy)

        summary = self._generate_summary(strategies)
        return self.send_message(
            content=summary,
            data={"negotiation_strategies": strategies},
            confidence=0.82,
        )

    def _create_strategy(self, prop: Property, analysis: PriceAnalysis = None) -> NegotiationStrategy:
        leverage_points = self._identify_leverage(prop, analysis)
        target_price = self._calculate_target_price(prop, analysis)
        bottom_price = self._calculate_bottom_price(prop, analysis)
        steps = self._create_negotiation_steps(prop, target_price, leverage_points)
        tips = self._generate_tips(prop, analysis)

        return NegotiationStrategy(
            property_id=prop.id,
            target_price=target_price,
            bottom_price=bottom_price,
            leverage_points=leverage_points,
            negotiation_steps=steps,
            tips=tips,
        )

    def _identify_leverage(self, prop: Property, analysis: PriceAnalysis = None) -> list[str]:
        points = []

        if analysis and analysis.discount_rate < 0:
            points.append(f"该房源高于市场均价{abs(analysis.discount_rate):.1f}%，有降价空间")

        if prop.location.distance_to_subway > 1.0:
            points.append("距离地铁较远，通勤不便，可作为议价理由")

        if prop.decoration.value in ["简装", "毛坯"]:
            points.append("装修水平一般，可要求降价或由房东改善装修")

        if prop.available_date and prop.available_date > "2026-05-15":
            points.append("房源空置期较长，房东可能更愿意降价出租")

        if len(prop.facilities) < 5:
            points.append("配套设施不够齐全，可作为议价筹码")

        if prop.payment_method == "押一付三":
            points.append("可尝试协商改为押一付一，减轻资金压力")

        district_data = DISTRICT_PRICE_DATA.get(prop.location.district, {})
        if "上涨" not in district_data.get("price_trend", ""):
            points.append("区域租金趋势平稳或下行，有利于租方议价")

        if not points:
            points.append("房源整体条件不错，可从长租意愿和付款方式入手议价")

        return points

    def _calculate_target_price(self, prop: Property, analysis: PriceAnalysis = None) -> float:
        if analysis and analysis.market_avg_price > 0:
            target = min(prop.price, analysis.market_avg_price) * 0.95
        else:
            target = prop.price * 0.92
        return round(target, -1)

    def _calculate_bottom_price(self, prop: Property, analysis: PriceAnalysis = None) -> float:
        if analysis and analysis.market_avg_price > 0:
            bottom = min(prop.price, analysis.market_avg_price) * 0.88
        else:
            bottom = prop.price * 0.85
        return round(bottom, -1)

    def _create_negotiation_steps(self, prop: Property, target_price: float, leverages: list[str]) -> list[dict]:
        steps = [
            {
                "step": 1,
                "action": "建立良好关系",
                "detail": "先表达对房源的兴趣和诚意，与房东建立信任感",
                "script": f"您好，我对这套{prop.title}很感兴趣，想详细了解一下...",
            },
            {
                "step": 2,
                "action": "展示市场了解",
                "detail": "用市场数据说明当前租金水平，暗示价格偏高",
                "script": f"我了解到同区域类似房源的价格大概在{target_price}元左右...",
            },
            {
                "step": 3,
                "action": "提出核心诉求",
                "detail": "基于议价筹码，明确提出目标价格",
                "script": f"考虑到{leverages[0] if leverages else '综合因素'}，您看{target_price}元/月可以吗？",
            },
            {
                "step": 4,
                "action": "让步与交换",
                "detail": "在价格上适当让步，换取其他有利条件",
                "script": "如果价格方面不好再降，能不能改成押一付一？或者包物业费？",
            },
            {
                "step": 5,
                "action": "确定最终方案",
                "detail": "确认最终价格和条款，避免后续纠纷",
                "script": "那我们就按这个价格签合同吧，麻烦把约定好的条款都写进去。",
            },
        ]
        return steps

    def _generate_tips(self, prop: Property, analysis: PriceAnalysis = None) -> list[str]:
        tips = [
            "🕐 选择合适时机：月底、年底房东更愿意降价，因为不想房屋空置",
            "🤝 表现长租意愿：承诺签长期合同可能获得更优惠的价格",
            "💰 付款方式谈判：押一付一比押一付三更有议价空间",
            "📝 白纸黑字：所有口头承诺都要写入合同",
            "🔍 货比三家：让房东知道你在看其他房源，增加紧迫感",
        ]

        if prop.price > 5000:
            tips.append("💵 高价房源议价空间更大，可尝试更大幅度砍价")

        if analysis and analysis.discount_rate > 5:
            tips.append("📊 该房源已低于市场价，议价空间有限，建议不要过度压价")

        return tips

    def _generate_summary(self, strategies: list[NegotiationStrategy]) -> str:
        from knowledge import PROPERTIES
        lines = ["🤝 谈判策略报告\n"]

        for i, strategy in enumerate(strategies, 1):
            prop = next((p for p in PROPERTIES if p.id == strategy.property_id), None)
            title = prop.title if prop else strategy.property_id

            lines.append(f"\n  【房源{i}】{title}")
            lines.append(f"    🎯 目标价格：{strategy.target_price}元/月")
            lines.append(f"    📉 底线价格：{strategy.bottom_price}元/月")
            lines.append(f"    💰 议价空间：{prop.price - strategy.target_price:.0f} - {prop.price - strategy.bottom_price:.0f}元")

            lines.append(f"\n    💪 议价筹码：")
            for lp in strategy.leverage_points:
                lines.append(f"      • {lp}")

            lines.append(f"\n    📋 谈判步骤：")
            for step in strategy.negotiation_steps:
                lines.append(f"      第{step['step']}步 - {step['action']}：{step['detail']}")
                lines.append(f"        💬 话术：\"{step['script']}\"")

            lines.append(f"\n    💡 实用技巧：")
            for tip in strategy.tips:
                lines.append(f"      {tip}")

        return "\n".join(lines)
