import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from models.data_models import UserRequirement, HouseType, Orientation, DecorationLevel
from agents.orchestrator import Orchestrator


BANNER = r"""
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║     🏠  多Agent协作智能租赁助手  🏠                          ║
║                                                              ║
║     Multi-Agent Collaborative Rental Assistant               ║
║                                                              ║
║     🔍 搜索 | 💰 价格 | 📋 合同 | 🤝 谈判 | 🏘️ 社区        ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
"""

DIVIDER = "─" * 60
DOUBLE_DIVIDER = "═" * 60


def print_slow(text: str, delay: float = 0.01):
    print(text)


def print_agent_thinking(agent_name: str, action: str):
    print(f"\n  🤖 {agent_name} 正在{action}...")


def get_input(prompt: str, default: str = "") -> str:
    if default:
        result = input(f"  {prompt} [{default}]: ").strip()
        return result if result else default
    return input(f"  {prompt}: ").strip()


def get_yes_no(prompt: str, default: bool = True) -> bool:
    default_str = "Y/n" if default else "y/N"
    result = input(f"  {prompt} [{default_str}]: ").strip().lower()
    if not result:
        return default
    return result in ["y", "yes", "是"]


def select_option(prompt: str, options: list, allow_empty: bool = True) -> str:
    print(f"\n  {prompt}")
    for i, opt in enumerate(options, 1):
        print(f"    {i}. {opt}")
    if allow_empty:
        choice = input(f"  请选择 (直接回车跳过): ").strip()
    else:
        choice = input(f"  请选择: ").strip()
    if not choice and allow_empty:
        return ""
    try:
        idx = int(choice) - 1
        if 0 <= idx < len(options):
            return options[idx]
    except ValueError:
        pass
    return ""


def collect_requirements() -> UserRequirement:
    print(f"\n{DOUBLE_DIVIDER}")
    print("  📝 请输入您的租房需求")
    print(DOUBLE_DIVIDER)

    city = get_input("城市", "北京")
    district = select_option(
        "选择区域",
        ["朝阳区", "海淀区", "丰台区", "通州区", "昌平区", "西城区", "东城区", "不限"],
    )
    if district == "不限":
        district = ""

    print(f"\n  💰 预算范围")
    budget_min = float(get_input("最低预算（元/月）", "0"))
    budget_max = float(get_input("最高预算（元/月）", "6000"))

    house_type_str = select_option(
        "租房类型",
        ["整租", "合租", "公寓", "不限"],
    )
    house_type = None
    if house_type_str == "整租":
        house_type = HouseType.WHOLE_RENT
    elif house_type_str == "合租":
        house_type = HouseType.SHARED
    elif house_type_str == "公寓":
        house_type = HouseType.APARTMENT

    bedrooms = int(get_input("最少卧室数", "1"))

    orientation_str = select_option(
        "朝向偏好",
        ["南", "东南", "西南", "东", "北", "不限"],
    )
    orientation = None
    for o in Orientation:
        if o.value == orientation_str:
            orientation = o
            break

    decoration_str = select_option(
        "装修要求",
        ["豪装", "精装", "简装", "不限"],
    )
    decoration = None
    for d in DecorationLevel:
        if d.value == decoration_str:
            decoration = d
            break

    subway_required = get_yes_no("是否要求靠近地铁？", True)
    max_distance = float(get_input("地铁最远距离（km）", "2.0")) if subway_required else 10.0

    facilities_input = get_input("必备设施（用逗号分隔，如：空调,洗衣机,冰箱）", "")
    facilities = [f.strip() for f in facilities_input.split(",") if f.strip()] if facilities_input else []

    move_in_date = get_input("预计入住日期（如：2026-05-01）", "")

    requirement = UserRequirement(
        city=city,
        district=district,
        budget_min=budget_min,
        budget_max=budget_max,
        house_type=house_type,
        bedrooms=bedrooms,
        orientation=orientation,
        decoration=decoration,
        subway_required=subway_required,
        max_distance_to_subway=max_distance,
        facilities_required=facilities,
        move_in_date=move_in_date,
    )

    print(f"\n{DIVIDER}")
    print("  ✅ 需求确认：")
    print(f"    📍 城市：{city} | 区域：{district or '不限'}")
    print(f"    💰 预算：{budget_min}-{budget_max}元/月")
    print(f"    🏠 类型：{house_type_str} | 卧室：{bedrooms}室")
    print(f"    🧭 朝向：{orientation_str} | 装修：{decoration_str}")
    print(f"    🚇 近地铁：{'是' if subway_required else '否'}")
    if facilities:
        print(f"    🔧 设施：{', '.join(facilities)}")
    if move_in_date:
        print(f"    📅 入住：{move_in_date}")

    return requirement


def run_analysis(requirement: UserRequirement):
    orchestrator = Orchestrator()

    print(f"\n{DOUBLE_DIVIDER}")
    print("  🚀 启动多Agent协作分析")
    print(DOUBLE_DIVIDER)

    print_agent_thinking("房源搜索专家", "搜索匹配房源")
    print_slow("  └── 正在根据需求筛选房源...")

    print_agent_thinking("价格分析专家", "分析租金合理性")
    print_slow("  └── 正在对比市场均价...")

    print_agent_thinking("合同审查专家", "审查合同条款")
    print_slow("  └── 正在识别风险条款...")

    print_agent_thinking("谈判策略专家", "制定谈判方案")
    print_slow("  └── 正在计算议价空间...")

    print_agent_thinking("社区评估专家", "评估社区环境")
    print_slow("  └── 正在综合评估周边配套...")

    print(f"\n  ⏳ 各Agent正在协作分析中...\n")

    report = orchestrator.run(requirement)

    print(f"\n{DOUBLE_DIVIDER}")
    print("  📊 分析结果")
    print(DOUBLE_DIVIDER)

    for msg in report.agent_messages:
        print(f"\n{DIVIDER}")
        print(msg.content)

    print(f"\n{DOUBLE_DIVIDER}")
    print("  🏆 最终推荐")
    print(DOUBLE_DIVIDER)
    print(report.final_recommendation)

    if get_yes_no("\n是否查看Agent协作详情？", False):
        print(f"\n{DIVIDER}")
        print(orchestrator.get_workflow_summary())

    if get_yes_no("是否查看Agent状态？", False):
        print(f"\n{DIVIDER}")
        print(orchestrator.get_agent_status())

    return orchestrator


def quick_demo():
    print(f"\n{DOUBLE_DIVIDER}")
    print("  🎬 快速演示模式")
    print(DOUBLE_DIVIDER)
    print("  使用预设需求进行演示：北京朝阳区，预算3000-6000元，整租\n")

    requirement = UserRequirement(
        city="北京",
        district="朝阳区",
        budget_min=3000,
        budget_max=6000,
        house_type=HouseType.WHOLE_RENT,
        bedrooms=1,
        subway_required=True,
        max_distance_to_subway=1.5,
        facilities_required=["空调", "洗衣机"],
    )

    return run_analysis(requirement)


def show_help():
    print(f"""
{DOUBLE_DIVIDER}
  📖 使用帮助
{DOUBLE_DIVIDER}

  本系统是一个多Agent协作的智能租赁助手，由5个专业Agent协同工作：

  🔍 房源搜索专家
     根据您的需求（预算、区域、户型等）智能匹配房源
     支持多维度筛选和综合评分排序

  💰 价格分析专家
     分析房源租金的合理性，对比市场均价
     判断价格水平，提供价格趋势和购买建议

  📋 合同审查专家
     审查租赁合同中的各项条款
     识别高风险条款，提示缺失的重要条款

  🤝 谈判策略专家
     基于价格分析结果制定谈判策略
     提供目标价格、底线价格和具体谈判话术

  🏘️ 社区评估专家
     评估房源所在社区的安全、便利、环境和交通
     提供周边配套信息和居住体验参考

  🎯 编排器 (Orchestrator)
     协调各Agent的工作流程，管理Agent间通信
     综合所有分析结果生成最终推荐

{DOUBLE_DIVIDER}
""")


def main():
    print(BANNER)

    while True:
        print(f"\n{DIVIDER}")
        print("  请选择操作：")
        print("    1. 🏠 开始租房（自定义需求）")
        print("    2. 🎬 快速演示")
        print("    3. 📖 使用帮助")
        print("    4. 🚪 退出")
        print(DIVIDER)

        choice = input("  请输入选项 (1-4): ").strip()

        if choice == "1":
            requirement = collect_requirements()
            run_analysis(requirement)
        elif choice == "2":
            quick_demo()
        elif choice == "3":
            show_help()
        elif choice == "4":
            print("\n  👋 感谢使用多Agent协作智能租赁助手，祝您找到满意的房源！\n")
            break
        else:
            print("  ❌ 无效选项，请重新选择")


if __name__ == "__main__":
    main()
