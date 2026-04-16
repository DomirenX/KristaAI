from typing import List
from .schemas import ChatMessage


def build_prompt(messages: List[ChatMessage]) -> str:
    parts: list[str] = []

    for msg in messages:
      if msg.role == "system":
          parts.append(f"System: {msg.content}")
      elif msg.role == "user":
          parts.append(f"User: {msg.content}")
      elif msg.role == "assistant":
          parts.append(f"Assistant: {msg.content}")
      elif msg.role == "tool":
          parts.append(f"Tool: {msg.content}")

    parts.append("Assistant:")
    return "\n".join(parts)