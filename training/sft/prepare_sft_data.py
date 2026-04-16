from pathlib import Path
import json
import random

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "training" / "sft" / "data"

SOURCE_FILE = DATA_DIR / "krista_sft.jsonl"
TRAIN_FILE = DATA_DIR / "train.jsonl"
VAL_FILE = DATA_DIR / "val.jsonl"

def main():
    if not SOURCE_FILE.exists():
        raise FileNotFoundError(f"Missing source file: {SOURCE_FILE}")
    
    records = []
    with SOURCE_FILE.open("r", encoding = "utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                records.append(json.loads(line))

    random.seed(42)
    random.shuffle(records)

    split_idx = int(len(records) * 0.9)
    train_records = records[:split_idx]
    val_records = records[split_idx:]

    with TRAIN_FILE.open("w", encoding = "utf-8") as f:
        for record in train_records:
            f.write(json.dumps(record, ensure_ascii = False) + "\n")

    with VAL_FILE.open("w", encoding = "utf-8") as f:
        for record in val_records:
            f.write(json.dumps(record, ensure_ascii = False) + "\n")

    print(f"total records: {len(records)}")
    print(f"train records: {len(train_records)}")
    print(f"val records: {len(val_records)}")
    print(f"saved: {TRAIN_FILE}")
    print(f"saved: {VAL_FILE}")

if __name__ == "__main__":
    main()