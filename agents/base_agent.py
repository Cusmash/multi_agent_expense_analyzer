from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any, Dict


@dataclass
class Message:
    sender: str
    recipient: str
    payload: Dict[str, Any]


class Agent(ABC):
    def __init__(self, name: str) -> None:
        self.name = name

    @abstractmethod
    def handle(self, message: Message) -> Message:
        """Process an incoming message and return a new message."""
        raise NotImplementedError

    def log(self, text: str) -> None:
        print(f"[{self.name}] {text}")
