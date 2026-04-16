from pathlib import Path
from tokenizers import Tokenizer, models, trainers, pre_tokenizers, decoders, normalizers

ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = ROOT / "datasets" / "raw"
ARTIFACTS_DIR = Path(__file__).resolve().parent / "artifacts"
ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)

train_file = RAW_DIR / "train.txt"
val_file = RAW_DIR / "val.txt"

print("ROOT:", ROOT)
print("RAW_DIR:", RAW_DIR)
print("train file:", train_file)
print("val file:", val_file)

if not train_file.exists():
    raise FileNotFoundError(f"Missing file: {train_file}")

if not val_file.exists():
    raise FileNotFoundError(f"Missing file: {val_file}")

corpus_files = [str(train_file), str(val_file)]

tokenizer = Tokenizer(models.BPE())

tokenizer.normalizer = normalizers.Sequence([
    normalizers.NFC(),
])

tokenizer.pre_tokenizer = pre_tokenizers.ByteLevel()
tokenizer.decoder = decoders.ByteLevel()

trainer = trainers.BpeTrainer(
    vocab_size=32000,
    special_tokens=["<pad>", "<bos>", "<eos>", "<unk>"],
)

tokenizer.train(corpus_files, trainer)
tokenizer.save(str(ARTIFACTS_DIR / "tokenizer.json"))

print("saved tokenizer to", ARTIFACTS_DIR / "tokenizer.json")