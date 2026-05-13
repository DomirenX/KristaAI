from pathlib import Path
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

from app.config import settings
from app.schemas import ChatMessage


class HFBackend:
    def __init__(self) -> None:
        self.device = self._get_device(settings.device)
        print(f"loading HF model: {settings.model_id}")
        self.tokenizer = AutoTokenizer.from_pretrained(settings.model_id)
        self.model = AutoModelForCausalLM.from_pretrained(
            settings.model_id,
            torch_dtype=torch.float16,
            device_map="auto" if self.device == "cuda" else None,
        ).to(self.device)
        self.model.eval()
        print(f"loaded HF model on {self.device}")

    def generate(
        self,
        messages: list[ChatMessage],
        max_new_tokens: int | None = None,
        temperature: float | None = None,
        top_p: float | None = None,
    ) -> str:
        max_new_tokens = max_new_tokens or settings.max_new_tokens
        temperature = temperature if temperature is not None else settings.temperature
        top_p = top_p or settings.top_p

        hf_messages = []
        for m in messages:
            msg: dict[str, str] = {"role": m.role, "content": m.content}
            if m.name is not None:
                msg["name"] = m.name
            hf_messages.append(msg)

        applied = self.tokenizer.apply_chat_template(
            hf_messages, tokenize=False, add_generation_prompt=True
        )

        inputs = self.tokenizer(applied, return_tensors="pt").to(self.device)

        with torch.no_grad():
            outputs = self.model.generate(
                **inputs,
                max_new_tokens=max_new_tokens,
                temperature=temperature,
                top_p=top_p,
                do_sample=temperature > 0,
                pad_token_id=self.tokenizer.eos_token_id,
            )

        generated = outputs[0][inputs["input_ids"].shape[1]:]
        text = self.tokenizer.decode(generated, skip_special_tokens=True)
        return text.strip()

    def _get_device(self, requested: str) -> str:
        if requested == "cuda" and torch.cuda.is_available():
            return "cuda"
        if requested == "mps" and torch.backends.mps.is_available():
            return "mps"
        return "cpu"
