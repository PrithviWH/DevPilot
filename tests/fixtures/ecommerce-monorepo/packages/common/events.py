from typing import Dict, Any

class EventBus:
    """Mock in-memory event bus simulating asynchronous message publishing."""
    published_events = []

    @classmethod
    def publish(cls, topic: str, payload: Dict[str, Any]) -> None:
        cls.published_events.append({"topic": topic, "payload": payload})
