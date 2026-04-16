from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

@dataclass
class SFTConfig:
    train_file: str = str(ROOT / "training" / "sft" / "data" / "train.jsonl")
    val_file: str = str(ROOT / "training" / "sft" / "data" / "val.jsonl")
    tokenizer_path: str = str(ROOT / "training" / "tokenizer" / "artifacts" / "tokenizer.json")
    checkpoint_path: str = str(ROOT / "checkpoints" / "checkpoint_step_900.pt")
    output_dir: str = str(ROOT / "checkpoints" / "sft")

    batch_size: int = 2
    learning_rate: float = 1e-4
    weight_decay: float = 0.01
    max_steps: int = 400
    eval_interval: int = 25
    save_interval: int = 100
    grad_clip: float = 1.0

    max_seq_len: int = 128
    device: str = "cpu"