import os
from dataclasses import dataclass
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

ROOT = Path(__file__).resolve().parents[2]


@dataclass
class Settings:
    backend: str = os.getenv("BACKEND", "minigpt")
    model_id: str = os.getenv("MODEL_ID", "Qwen/Qwen2.5-1.5B-Instruct")
    host: str = os.getenv("HOST", "127.0.0.1")
    port: int = int(os.getenv("PORT", "8000"))
    max_new_tokens: int = int(os.getenv("MAX_NEW_TOKENS", "128"))
    temperature: float = float(os.getenv("TEMPERATURE", "0.8"))
    top_p: float = float(os.getenv("TOP_P", "0.95"))
    device: str = os.getenv("DEVICE", "cpu")

    tokenizer_path: str = os.getenv(
        "TOKENIZER_PATH",
        str(ROOT / "training" / "tokenizer" / "artifacts" / "tokenizer.json"),
    )
    checkpoint_path: str = os.getenv(
        "CHECKPOINT_PATH",
        str(ROOT / "checkpoints" / "checkpoint_step_200.pt"),
    )


settings = Settings()