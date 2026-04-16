import math


def get_lr(step: int, max_steps: int, warmup_steps: int, max_lr: float, min_lr: float) -> float:
    if step < warmup_steps:
        return max_lr * (step + 1) / warmup_steps

    progress = (step - warmup_steps) / max(1, max_steps - warmup_steps)
    progress = min(max(progress, 0.0), 1.0)

    cosine_decay = 0.5 * (1.0 + math.cos(math.pi * progress))
    return min_lr + cosine_decay * (max_lr - min_lr)