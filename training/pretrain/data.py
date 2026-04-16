import numpy as np
import torch


class TokenDataset:
    def __init__(self, path: str):
        self.tokens = np.memmap(path, dtype=np.uint16, mode="r")

    def __len__(self):
        return len(self.tokens)

    def get_batch(
        self,
        batch_size: int,
        seq_len: int,
        device: str,
    ):
        max_start = len(self.tokens) - seq_len - 1

        if max_start <= 0:
            raise ValueError(
                f"Dataset too small for seq_len={seq_len}. "
                f"Token count={len(self.tokens)}. "
                f"You need more tokens or a smaller seq_len."
            )

        starts = torch.randint(0, max_start, (batch_size,))

        x_list = []
        y_list = []

        for start in starts:
            start = int(start.item())
            chunk = self.tokens[start : start + seq_len + 1]
            x_list.append(torch.tensor(chunk[:-1], dtype=torch.long))
            y_list.append(torch.tensor(chunk[1:], dtype=torch.long))

        x = torch.stack(x_list).to(device)
        y = torch.stack(y_list).to(device)
        return x, y