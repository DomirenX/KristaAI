from pathlib import Path
import sys
import torch
from tokenizers import Tokenizer

from .config import ModelConfig, TrainConfig
from .model import MiniGPT
from .checkpoint import load_checkpoint, find_latest_checkpoint


ROOT = Path(__file__).resolve().parents[2]
TOKENIZER_PATH = ROOT / "training" / "tokenizer" / "artifacts" / "tokenizer.json"


def get_device(train_config: TrainConfig) -> str:
    if train_config.device == "cuda" and torch.cuda.is_available():
        return "cuda"
    if train_config.device == "mps" and torch.backends.mps.is_available():
        return "mps"
    return "cpu"


def main():
    model_config = ModelConfig()
    train_config = TrainConfig()
    device = get_device(train_config)

    tokenizer = Tokenizer.from_file(str(TOKENIZER_PATH))

    model = MiniGPT(model_config).to(device)
    #checkpoint_path = find_latest_checkpoint(train_config.checkpoint_dir)
    checkpoint_path = str(ROOT / "checkpoints" / "checkpoint_step_900.pt")

    if checkpoint_path is None:
        raise FileNotFoundError("No checkpoint found")

    load_checkpoint(model, None, checkpoint_path, device)
    model.eval()

    if len(sys.argv) > 1:
        prompt = " ".join(sys.argv[1:]).strip()
    else:
        prompt = input("Введите prompt: ").strip()

    if not prompt:
        prompt = "Привет, это"

    encoded = tokenizer.encode(prompt)
    input_ids = torch.tensor([encoded.ids], dtype=torch.long, device=device)

    with torch.no_grad():
        output_ids = model.generate(
            input_ids=input_ids,
            max_new_tokens=40,
            temperature=0.1,
            top_k=3,
        )

    tokens = output_ids[0].tolist()
    text = tokenizer.decode(tokens)

    print("\n=== PROMPT ===")
    print(prompt)
    print("\n=== GENERATED ===")
    print(text)


if __name__ == "__main__":
    main()