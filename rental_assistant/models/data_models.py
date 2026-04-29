from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


class HouseType(Enum):
    APARTMENT = "公寓"
    SINGLE_ROOM = "单间"
    WHOLE_RENT = "整租"
    SHARED = "合租"


class Orientation(Enum):
    SOUTH = "南"
    NORTH = "北"
    EAST = "东"
    WEST = "西"
    SOUTH_EAST = "东南"
    SOUTH_WEST = "西南"
    NORTH_EAST = "东北"
    NORTH_WEST = "西北"


class DecorationLevel(Enum):
    LUXURY = "豪装"
    FINE = "精装"
    SIMPLE = "简装"
    NONE = "毛坯"


class RiskLevel(Enum):
    LOW = "低风险"
    MEDIUM = "中风险"
    HIGH = "高风险"


@dataclass
class Location:
    city: str
    district: str
    street: str = ""
    subway_stations: list = field(default_factory=list)
    distance_to_subway: float = 0.0


@dataclass
class Property:
    id: str
    title: str
    location: Location
    house_type: HouseType
    orientation: Orientation
    area: float
    bedrooms: int
    living_rooms: int
    bathrooms: int
    floor: str
    total_floors: int
    decoration: DecorationLevel
    price: float
    deposit: float
    payment_method: str
    facilities: list = field(default_factory=list)
    images: list = field(default_factory=list)
    description: str = ""
    landlord_id: str = ""
    available_date: str = ""
    contact_phone: str = ""


@dataclass
class UserRequirement:
    city: str = ""
    district: str = ""
    budget_min: float = 0
    budget_max: float = 5000
    house_type: Optional[HouseType] = None
    area_min: float = 0
    area_max: float = 200
    bedrooms: int = 1
    orientation: Optional[Orientation] = None
    decoration: Optional[DecorationLevel] = None
    subway_required: bool = False
    max_distance_to_subway: float = 2.0
    facilities_required: list = field(default_factory=list)
    move_in_date: str = ""


@dataclass
class PriceAnalysis:
    property_id: str
    market_avg_price: float
    price_per_sqm: float
    market_avg_price_per_sqm: float
    price_level: str
    discount_rate: float
    comparable_properties: list = field(default_factory=list)
    price_trend: str = ""
    suggestion: str = ""


@dataclass
class ContractClause:
    clause_type: str
    content: str
    risk_level: RiskLevel
    suggestion: str = ""


@dataclass
class ContractReview:
    property_id: str
    overall_risk: RiskLevel
    clauses: list = field(default_factory=list)
    missing_clauses: list = field(default_factory=list)
    summary: str = ""


@dataclass
class NegotiationStrategy:
    property_id: str
    target_price: float
    bottom_price: float
    leverage_points: list = field(default_factory=list)
    negotiation_steps: list = field(default_factory=list)
    tips: list = field(default_factory=list)


@dataclass
class CommunityEvaluation:
    district: str
    safety_score: float
    convenience_score: float
    environment_score: float
    traffic_score: float
    overall_score: float
    nearby_facilities: list = field(default_factory=list)
    pros: list = field(default_factory=list)
    cons: list = field(default_factory=list)


@dataclass
class AgentMessage:
    agent_name: str
    agent_role: str
    content: str
    data: dict = field(default_factory=dict)
    confidence: float = 1.0


@dataclass
class RentalReport:
    user_requirement: UserRequirement
    matched_properties: list = field(default_factory=list)
    price_analyses: list = field(default_factory=list)
    contract_reviews: list = field(default_factory=list)
    negotiation_strategies: list = field(default_factory=list)
    community_evaluations: list = field(default_factory=list)
    agent_messages: list = field(default_factory=list)
    final_recommendation: str = ""
