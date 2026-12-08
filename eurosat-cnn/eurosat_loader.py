"""Locate a local EuroSAT RGB dataset without machine-specific paths."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Union

import pandas as pd

PathLike = Union[str, Path]
DATASET_COLUMNS = ["image_path", "label", "category"]
DATASET_RELATIVE_PATHS = (
    Path("data/eurosat/EuroSAT"),
    Path("eurosat/EuroSAT"),
)


def _is_eurosat_dataset(path: Path) -> bool:
    return (
        path.is_dir()
        and (path / "train.csv").is_file()
        and (path / "validation.csv").is_file()
        and (path / "test.csv").is_file()
        and (path / "AnnualCrop").is_dir()
    )


def find_eurosat_dataset(start_path: PathLike | None = None) -> Path:
    env_dir = os.environ.get("EUROSAT_DIR")
    if env_dir:
        candidate = Path(env_dir).expanduser().resolve()
        if _is_eurosat_dataset(candidate):
            return candidate

    start = Path(start_path or Path.cwd()).expanduser().resolve()
    if start.is_file():
        start = start.parent

    checked: list[Path] = []
    for root in (start, *start.parents):
        for relative in DATASET_RELATIVE_PATHS:
            candidate = (root / relative).resolve()
            if candidate in checked:
                continue
            checked.append(candidate)
            if _is_eurosat_dataset(candidate):
                return candidate

    checked_txt = "\n".join(f"- {path}" for path in checked)
    raise FileNotFoundError(
        "EuroSAT dataset not found. Set EUROSAT_DIR or place the RGB dump at "
        "data/eurosat/EuroSAT (train.csv, validation.csv, test.csv, class folders).\n"
        f"Checked:\n{checked_txt}"
    )


def _read_split(dataset_dir: Path, split: str) -> pd.DataFrame:
    if split not in {"train", "validation", "test"}:
        raise ValueError("split must be 'train', 'validation', or 'test'")

    csv_path = dataset_dir / f"{split}.csv"
    dataframe = pd.read_csv(csv_path, dtype=str)
    column_map = {
        "Filename": "image_path",
        "Label": "label",
        "ClassName": "category",
    }
    if not set(column_map).issubset(dataframe.columns):
        raise ValueError(f"Unexpected columns in {csv_path}: {list(dataframe.columns)}")
    return dataframe.rename(columns=column_map)[DATASET_COLUMNS].dropna(
        subset=DATASET_COLUMNS
    ).reset_index(drop=True)


def load_eurosat_dataset(
    start_path: PathLike | None = None,
    split: str = "train",
) -> tuple[Path, pd.DataFrame]:
    dataset_dir = find_eurosat_dataset(start_path)
    return dataset_dir, _read_split(dataset_dir, split)
