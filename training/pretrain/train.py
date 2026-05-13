from pathlib import Path
import math
import torch
from torch.optim import AdamW
from tokenizers import Tokenizer

from .config import ModelConfig, TrainConfig
from .model import MiniGPT
from .data import TokenDataset
from .checkpoint import save_checkpoint, load_checkpoint, find_latest_checkpoint
from .scheduler import get_lr
from .logger import TrainLogger

ROOT = Path(__file__).resolve().parents[2]
TOKENIZER_PATH = ROOT / "training" / "tokenizer" / "artifacts" / "tokenizer.json"


def get_device(config: TrainConfig) -> str:
    if config.device != "cpu":
        return config.device
    if torch.cuda.is_available():
        return "cuda"
    if torch.backends.mps.is_available():
        return "mps"
    return "cpu"


def evaluate(model: MiniGPT, dataset: TokenDataset, device: str, seq_len: int) -> float | None:
    if len(dataset) <= seq_len + 1:
        print(
            f"[eval] skipped: val dataset too small "
            f"(tokens={len(dataset)}, required>{seq_len + 1})"
        )
        return None

    model.eval()
    losses = []

    with torch.no_grad():
        for _ in range(10):
            x, y = dataset.get_batch(batch_size=4, seq_len=seq_len, device=device)
            out = model(x, labels=y)
            losses.append(out["loss"].item())

    model.train()
    return sum(losses) / len(losses)


@torch.no_grad()
def generate_sample(model: MiniGPT, tokenizer: Tokenizer, device: str, prompt: str) -> str:
    model.eval()

    encoded = tokenizer.encode(prompt)
    input_ids = torch.tensor([encoded.ids], dtype=torch.long, device=device)

    output_ids = model.generate(
        input_ids=input_ids,
        max_new_tokens=40,
        temperature=0.8,
        top_k=20,
    )

    text = tokenizer.decode(output_ids[0].tolist())
    model.train()
    return text


def main():
    model_config = ModelConfig()
    train_config = TrainConfig()

    device = get_device(train_config)
    print(f"using device: {device}")

    tokenizer = Tokenizer.from_file(str(TOKENIZER_PATH))
    model = MiniGPT(model_config).to(device)

    train_data = TokenDataset(train_config.train_tokens_path)
    val_data = TokenDataset(train_config.val_tokens_path)

    print(f"train tokens: {len(train_data)}")
    print(f"val tokens: {len(val_data)}")

    logger = TrainLogger(train_config.log_dir)

    optimizer = AdamW(
        model.parameters(),
        lr=train_config.learning_rate,
        weight_decay=train_config.weight_decay,
    )

    start_step = 0
    latest_checkpoint = find_latest_checkpoint(train_config.checkpoint_dir)
    if latest_checkpoint is not None:
        start_step, _ = load_checkpoint(model, optimizer, latest_checkpoint, device)

    for step in range(start_step + 1, train_config.max_steps + 1):
        lr = get_lr(
            step=step,
            max_steps=train_config.max_steps,
            warmup_steps=train_config.warmup_steps,
            max_lr=train_config.learning_rate,
            min_lr=train_config.min_learning_rate,
        )
        for param_group in optimizer.param_groups:
            param_group["lr"] = lr

        optimizer.zero_grad()
        total_loss = 0.0

        for _ in range(train_config.gradient_accumulation_steps):
            x, y = train_data.get_batch(
                batch_size=train_config.batch_size,
                seq_len=model_config.max_seq_len,
                device=device,
            )

            out = model(x, labels=y)
            loss = out["loss"] / train_config.gradient_accumulation_steps
            loss.backward()
            total_loss += loss.item()

        torch.nn.utils.clip_grad_norm_(model.parameters(), train_config.grad_clip)
        optimizer.step()

        if step % 10 == 0:
            ppl = math.exp(total_loss) if total_loss < 20 else float("inf")
            print(f"step={step} lr={lr:.6f} loss={total_loss:.4f} ppl={ppl:.2f}")
            logger.log_metrics(
                {
                    "step": step,
                    "split": "train",
                    "lr": lr,
                    "loss": total_loss,
                    "ppl": ppl if math.isfinite(ppl) else None,
                }
            )

        if step % train_config.sample_interval == 0:
            sample_text = generate_sample(model, tokenizer, device, prompt="Привет, это")
            print("\n=== SAMPLE ===")
            print(sample_text)
            print("==============\n")
            logger.log_sample(step, "Привет, это", sample_text)

        if step % train_config.eval_interval == 0:
            val_loss = evaluate(model, val_data, device, model_config.max_seq_len)
            if val_loss is not None:
                val_ppl = math.exp(val_loss) if val_loss < 20 else float("inf")
                print(f"[eval] step={step} val_loss={val_loss:.4f} val_ppl={val_ppl:.2f}")
                logger.log_metrics(
                    {
                        "step": step,
                        "split": "val",
                        "loss": val_loss,
                        "ppl": val_ppl if math.isfinite(val_ppl) else None,
                    }
                )

        if step % train_config.save_interval == 0:
            save_checkpoint(
                model,
                optimizer,
                step,
                train_config.checkpoint_dir,
                extra={"lr": lr},
            )


if __name__ == "__main__":
    main()