from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


@dataclass
class ModelConfig:
    vocab_size: int = 9496
    hidden_size: int = 256
    num_layers: int = 4
    num_heads: int = 4
    max_seq_len: int = 128
    dropout: float = 0.1


@dataclass
class TrainConfig:
    batch_size: int = 2
    learning_rate: float = 3e-4
    min_learning_rate: float = 3e-5
    weight_decay: float = 0.1
    max_steps: int = 4000
    eval_interval: int = 50
    save_interval: int = 100
    sample_interval: int = 50
    warmup_steps: int = 50
    gradient_accumulation_steps: int = 2
    grad_clip: float = 1.0

    checkpoint_dir: str = str(ROOT / "checkpoints")
    log_dir: str = str(ROOT / "logs")
    train_tokens_path: str = str(ROOT / "datasets" / "tokenized" / "train.bin")
    val_tokens_path: str = str(ROOT / "datasets" / "tokenized" / "val.bin")
    device: str = "cpu"