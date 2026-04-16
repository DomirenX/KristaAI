from pathlib import Path
import sys
import torch
from tokenizers import Tokenizer

from app.config import settings

# добавляем корень проекта krista-ai в sys.path
PROJECT_ROOT = Path(__file__).resolve().parents[3]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from training.pretrain.config import ModelConfig
from training.pretrain.model import MiniGPT


class MiniGPTBackend:
    def __init__(self) -> None:
        self.device = self._get_device(settings.device)
        self.model_config = ModelConfig()

        tokenizer_path = Path(settings.tokenizer_path)
        checkpoint_path = Path(settings.checkpoint_path)

        if not tokenizer_path.exists():
            raise FileNotFoundError(f"Tokenizer not found: {tokenizer_path}")

        if not checkpoint_path.exists():
            raise FileNotFoundError(f"Checkpoint not found: {checkpoint_path}")

        self.tokenizer = Tokenizer.from_file(str(tokenizer_path))
        self.model = MiniGPT(self.model_config).to(self.device)

        checkpoint = torch.load(checkpoint_path, map_location=self.device)
        self.model.load_state_dict(checkpoint["model_state_dict"])
        self.model.eval()

        print(f"loaded MiniGPT checkpoint: {checkpoint_path}")
        print(f"using device: {self.device}")

    def generate(
        self,
        prompt: str,
        max_new_tokens: int | None = None,
        temperature: float | None = None,
        top_p: float | None = None,
    ) -> str:
        max_new_tokens = max_new_tokens or settings.max_new_tokens
        temperature = temperature if temperature is not None else settings.temperature

        encoded = self.tokenizer.encode(prompt)
        input_ids = torch.tensor([encoded.ids], dtype=torch.long, device=self.device)

        with torch.no_grad():
            output_ids = self.model.generate(
                input_ids=input_ids,
                max_new_tokens=max_new_tokens,
                temperature=temperature,
                top_k=20,
            )

        tokens = output_ids[0].tolist()
        text = self.tokenizer.decode(tokens)
        return text.strip()

    def _get_device(self, requested: str) -> str:
        if requested == "cuda" and torch.cuda.is_available():
            return "cuda"
        if requested == "mps" and torch.backends.mps.is_available():
            return "mps"
        return "cpu"