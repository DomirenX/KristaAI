from pathlib import Path
import torch


def save_checkpoint(model, optimizer, step: int, checkpoint_dir: str, extra: dict | None = None):
    path = Path(checkpoint_dir)
    path.mkdir(parents=True, exist_ok=True)

    checkpoint_path = path / f"checkpoint_step_{step}.pt"
    payload = {
        "step": step,
        "model_state_dict": model.state_dict(),
        "optimizer_state_dict": optimizer.state_dict() if optimizer is not None else None,
    }

    if extra:
        payload["extra"] = extra

    torch.save(payload, checkpoint_path)
    print(f"saved checkpoint: {checkpoint_path}")


def load_checkpoint(model, optimizer, checkpoint_path: str, device: str):
    checkpoint = torch.load(checkpoint_path, map_location=device)

    model.load_state_dict(checkpoint["model_state_dict"])

    if optimizer is not None and checkpoint.get("optimizer_state_dict") is not None:
        optimizer.load_state_dict(checkpoint["optimizer_state_dict"])

    step = checkpoint.get("step", 0)
    extra = checkpoint.get("extra", {})
    print(f"loaded checkpoint from {checkpoint_path} at step={step}")
    return step, extra


def find_latest_checkpoint(checkpoint_dir: str) -> str | None:
    path = Path(checkpoint_dir)

    if not path.exists():
        return None

    checkpoints = sorted(path.glob("checkpoint_step_*.pt"))
    if not checkpoints:
        return None

    return str(checkpoints[-1])