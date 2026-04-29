from abc import ABC, abstractmethod
from datetime import datetime
from models.data_models import AgentMessage


class BaseAgent(ABC):
    def __init__(self, name: str, role: str, description: str):
        self.name = name
        self.role = role
        self.description = description
        self.message_history: list[AgentMessage] = []
        self.collaboration_log: list[dict] = []

    @abstractmethod
    def process(self, input_data: dict) -> AgentMessage:
        pass

    def send_message(self, content: str, data: dict = None, confidence: float = 1.0) -> AgentMessage:
        msg = AgentMessage(
            agent_name=self.name,
            agent_role=self.role,
            content=content,
            data=data or {},
            confidence=confidence,
        )
        self.message_history.append(msg)
        return msg

    def receive_message(self, message: AgentMessage):
        self.collaboration_log.append({
            "from": message.agent_name,
            "role": message.agent_role,
            "content": message.content,
            "timestamp": datetime.now().isoformat(),
        })

    def log_collaboration(self, target_agent: str, action: str, detail: str):
        self.collaboration_log.append({
            "to": target_agent,
            "action": action,
            "detail": detail,
            "timestamp": datetime.now().isoformat(),
        })

    def get_info(self) -> dict:
        return {
            "name": self.name,
            "role": self.role,
            "description": self.description,
            "messages_sent": len(self.message_history),
            "collaborations": len(self.collaboration_log),
        }

    def __repr__(self):
        return f"<{self.__class__.__name__} name='{self.name}' role='{self.role}'>"
