from .config import settings
from .chat_template import build_prompt
from .schemas import ChatMessage
from .backends.minigpt_backend import MiniGPTBackend
from .backends.hf_backend import HFBackend


class InferenceEngine:
    def __init__(self) -> None:
        if settings.backend == "minigpt":
            self.backend = MiniGPTBackend()
        elif settings.backend == "hf":
            self.backend = HFBackend()
        else:
            raise ValueError(f"Unsupported backend: {settings.backend}")

    def generate(
        self,
        messages: list[ChatMessage],
        max_new_tokens: int | None = None,
        temperature: float | None = None,
        top_p: float | None = None,
    ) -> str:
        if settings.backend == "hf":
            text = self.backend.generate(
                messages=messages,
                max_new_tokens=max_new_tokens,
                temperature=temperature,
                top_p=top_p,
            )
        else:
            prompt = build_prompt(messages)
            text = self.backend.generate(
                prompt=prompt,
                max_new_tokens=max_new_tokens,
                temperature=temperature,
                top_p=top_p,
            )

        return text