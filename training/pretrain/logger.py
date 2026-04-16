from pathlib import Path
import json


class TrainLogger:
    def __init__(self, log_dir: str):
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)

        self.metrics_file = self.log_dir / "metrics.jsonl"
        self.samples_file = self.log_dir / "samples.txt"

    def log_metrics(self, payload: dict):
        with self.metrics_file.open("a", encoding="utf-8") as f:
            f.write(json.dumps(payload, ensure_ascii=False) + "\n")

    def log_sample(self, step: int, prompt: str, text: str):
        with self.samples_file.open("a", encoding="utf-8") as f:
            f.write(f"\n===== STEP {step} =====\n")
            f.write(f"PROMPT:\n{prompt}\n\n")
            f.write(f"GENERATED:\n{text}\n")
            f.write("\n=======================\n")