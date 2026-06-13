from pathlib import Path

import pandas as pd

DATA_DIR = Path(__file__).resolve().parent / "data"


def load_vocab(level: int) -> pd.DataFrame:
    """Load cumulative HSK vocabulary from level 1 through ``level``."""
    if not 1 <= int(level) <= 6:
        raise ValueError("HSK level must be between 1 and 6.")

    frames: list[pd.DataFrame] = []
    for current_level in range(1, int(level) + 1):
        file_path = DATA_DIR / f"hsk{current_level}.csv"
        if not file_path.exists():
            raise FileNotFoundError(f"Vocabulary file not found: {file_path}")

        frame = pd.read_csv(file_path)
        frame["source_level"] = current_level
        frames.append(frame)

    return pd.concat(frames, ignore_index=True)
