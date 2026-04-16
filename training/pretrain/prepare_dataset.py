from pathlib import Path
import numpy as np
from tokenizers import Tokenizer

ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = ROOT / "datasets" / "raw"
TOKENIZED_DIR = ROOT / "datasets" / "tokenized"
TOKENIZER_PATH = ROOT / "training" / "tokenizer" / "artifacts" / "tokenizer.json"

TOKENIZED_DIR.mkdir(parents=True, exist_ok=True)


def main():
    print("ROOT:", ROOT)
    print("RAW_DIR:", RAW_DIR)
    print("TOKENIZED_DIR:", TOKENIZED_DIR)
    print("TOKENIZER_PATH:", TOKENIZER_PATH)

    if not TOKENIZER_PATH.exists():
        raise FileNotFoundError(f"Missing tokenizer: {TOKENIZER_PATH}")

    train_text_path = RAW_DIR / "train.txt"
    val_text_path = RAW_DIR / "val.txt"

    if not train_text_path.exists():
        raise FileNotFoundError(f"Missing file: {train_text_path}")

    if not val_text_path.exists():
        raise FileNotFoundError(f"Missing file: {val_text_path}")

    tokenizer = Tokenizer.from_file(str(TOKENIZER_PATH))

    train_text = train_text_path.read_text(encoding="utf-8")
    val_text = val_text_path.read_text(encoding="utf-8")

    train_ids = tokenizer.encode(train_text).ids
    val_ids = tokenizer.encode(val_text).ids

    np.array(train_ids, dtype=np.uint16).tofile(TOKENIZED_DIR / "train.bin")
    np.array(val_ids, dtype=np.uint16).tofile(TOKENIZED_DIR / "val.bin")

    print(f"train tokens: {len(train_ids)}")
    print(f"val tokens: {len(val_ids)}")
    print("saved tokenized dataset")


if __name__ == "__main__":
    main()