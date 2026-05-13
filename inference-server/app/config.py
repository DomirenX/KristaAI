import os
import re
from dataclasses import dataclass
from pathlib import Path
from dotenv import load_dotenv

ENV_PATH = Path(__file__).resolve().parent.parent / "models" / ".env"
load_dotenv(dotenv_path=ENV_PATH)

ROOT = Path(__file__).resolve().parents[2]


def find_latest_checkpoint(checkpoint_dir: str) -> str | None:
    path = Path(checkpoint_dir)
    if not path.exists():
        return None
    checkpoints = list(path.glob("checkpoint_step_*.pt"))
    if not checkpoints:
        return None

    def step_num(p: Path) -> int:
        match = re.search(r"checkpoint_step_(\d+)\.pt", p.name)
        return int(match.group(1)) if match else 0

    checkpoints.sort(key=step_num)
    return str(checkpoints[-1])


@dataclass
class Settings:
    backend: str = os.getenv("BACKEND", "minigpt")
    model_id: str = os.getenv("MODEL_ID", "Qwen/Qwen2.5-1.5B-Instruct")
    host: str = os.getenv("HOST", "127.0.0.1")
    port: int = int(os.getenv("PORT", "8000"))
    max_new_tokens: int = int(os.getenv("MAX_NEW_TOKENS", "128"))
    temperature: float = float(os.getenv("TEMPERATURE", "0.8"))
    top_p: float = float(os.getenv("TOP_P", "0.95"))
    device: str = os.getenv("DEVICE", "mps")

    tokenizer_path: str = os.getenv(
        "TOKENIZER_PATH",
        str(ROOT / "training" / "tokenizer" / "artifacts" / "tokenizer.json"),
    )
    checkpoint_path: str = os.getenv(
        "CHECKPOINT_PATH",
        find_latest_checkpoint(str(ROOT / "checkpoints"))
        or str(ROOT / "checkpoints" / "checkpoint_step_2000.pt"),
    )


settings = Settings()