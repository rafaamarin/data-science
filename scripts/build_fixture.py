#!/usr/bin/env python3
"""Copy and sanitize the four portfolio notebooks into this repo.

Run from anywhere:

    python3 scripts/build_fixture.py

Sources are the UNIR tree that sits next to this repo. Destinations are
project folders with generic ``data/`` paths. Re-running overwrites the
copied notebooks and the listings CSV.
"""

from __future__ import annotations

import json
import re
import shutil
from pathlib import Path
from typing import Any


REPO_ROOT = Path(__file__).resolve().parents[1]
UNIR_ROOT = REPO_ROOT.parent

HOME_RE = re.compile(r"/Users/[^/\s\"']+")
UNIR_RE = re.compile(r"(?:/Users/[^/\s\"']+/Documents/unir|/Users/[^/\s\"']+/Documents)")

SOURCES = {
    "wine": UNIR_ROOT / "data-science" / "wine_mlp_nn.ipynb",
    "rent": UNIR_ROOT / "notebooks-rafa" / "rent_price_prediction.ipynb",
    "nlp": UNIR_ROOT / "notebooks-rafa" / "entrega3_rafael_marin.ipynb",
    "eurosat": UNIR_ROOT / "notebooks-rafa" / "Marin_Rafael_Actividad6.ipynb",
    "listings": UNIR_ROOT / "notebooks-rafa" / "data" / "Datos.csv",
}

DEST = {
    "wine": REPO_ROOT / "wine-mlp" / "wine_mlp_nn.ipynb",
    "rent": REPO_ROOT / "madrid-rent-tabular" / "madrid_rent_prediction.ipynb",
    "nlp": REPO_ROOT / "madrid-rent-nlp" / "madrid_rent_nlp.ipynb",
    "listings": REPO_ROOT / "madrid-rent-nlp" / "data" / "madrid_listings.csv",
    "eurosat": REPO_ROOT / "eurosat-cnn" / "eurosat_cnn.ipynb",
}


def join_source(cell: dict[str, Any]) -> str:
    source = cell.get("source", "")
    if isinstance(source, list):
        return "".join(source)
    return str(source)


def set_source(cell: dict[str, Any], text: str) -> None:
    cell["source"] = [text] if text.endswith("\n") else [text + "\n"]


def redact_text(text: str) -> str:
    text = UNIR_RE.sub("<repo>", text)
    text = HOME_RE.sub("~", text)
    text = text.replace(
        "<repo>/02-deep-learning/data/eurosat/EuroSAT",
        "data/eurosat/EuroSAT",
    )
    return text


def redact_obj(obj: Any) -> Any:
    if isinstance(obj, str):
        return redact_text(obj)
    if isinstance(obj, list):
        return [redact_obj(item) for item in obj]
    if isinstance(obj, dict):
        return {key: redact_obj(value) for key, value in obj.items()}
    return obj


def load_nb(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def dump_nb(path: Path, notebook: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(notebook, ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8",
    )


def first_code_cell(notebook: dict[str, Any]) -> dict[str, Any]:
    for cell in notebook["cells"]:
        if cell.get("cell_type") == "code":
            return cell
    raise ValueError("no code cell")


def patch_rent(notebook: dict[str, Any]) -> None:
    cell = first_code_cell(notebook)
    text = join_source(cell)
    if "from pathlib import Path" not in text:
        text = text.replace("import re\n", "import os\nimport re\nfrom pathlib import Path\n", 1)
    if "DATA_DIR" not in text:
        text = text.rstrip() + (
            "\n\n"
            "DATA_DIR = Path(os.environ.get('DATA_DIR', Path.cwd() / 'data'))\n"
            "RENTS_CSV = DATA_DIR / 'madrid_rents.csv'\n"
        )
    set_source(cell, text)

    for cell in notebook["cells"]:
        src = join_source(cell)
        if "20221108_1667901786.csv" in src:
            src = src.replace(
                "pd.read_csv('20221108_1667901786.csv')",
                "pd.read_csv(RENTS_CSV)",
            )
            set_source(cell, src)


def patch_nlp(notebook: dict[str, Any]) -> None:
    cell = first_code_cell(notebook)
    text = join_source(cell)
    if "from pathlib import Path" not in text:
        text = text.replace("import os\n", "import os\nfrom pathlib import Path\n", 1)
    if "DATA_DIR" not in text:
        text = text.rstrip() + (
            "\n\n"
            "DATA_DIR = Path(os.environ.get('DATA_DIR', Path.cwd() / 'data'))\n"
            "LISTINGS_CSV = DATA_DIR / 'madrid_listings.csv'\n"
        )
    set_source(cell, text)

    for cell in notebook["cells"]:
        src = join_source(cell)
        if 'pd.read_csv("data/Datos.csv")' in src:
            src = src.replace(
                'pd.read_csv("data/Datos.csv")',
                "pd.read_csv(LISTINGS_CSV)",
            )
            set_source(cell, src)


LOADER_BLOCK_OLD = '''# Localizar eurosat_loader (repo root o 02-deep-learning)
module_candidates = [
    Path.cwd() / "02-deep-learning",
    Path.cwd().parent / "02-deep-learning",
    Path.cwd(),
]
for module_dir in module_candidates:
    if (module_dir / "eurosat_loader.py").exists():
        if str(module_dir) not in sys.path:
            sys.path.insert(0, str(module_dir))
        break
else:
    raise FileNotFoundError("eurosat_loader.py not found in the workspace.")

from eurosat_loader import load_eurosat_dataset
'''

LOADER_BLOCK_NEW = """# eurosat_loader.py lives next to this notebook.
from eurosat_loader import load_eurosat_dataset
"""


def patch_eurosat(notebook: dict[str, Any]) -> None:
    first = first_code_cell(notebook)
    first_src = join_source(first)
    first_src = first_src.replace("import sys\n", "")
    first_src = first_src.replace("from pathlib import Path\n\n", "\n")
    set_source(first, first_src)

    for cell in notebook["cells"]:
        src = join_source(cell)
        if LOADER_BLOCK_OLD in src:
            src = src.replace(LOADER_BLOCK_OLD, LOADER_BLOCK_NEW)
            set_source(cell, src)
        elif cell.get("cell_type") == "markdown" and "02-deep-learning/data/eurosat" in src:
            src = src.replace(
                "Usamos el loader local, que apunta a `02-deep-learning/data/eurosat/EuroSAT`.",
                "Usamos el loader local (`eurosat_loader.py`). El dataset se busca en "
                "`data/eurosat/EuroSAT` relativo al notebook, o en `$EUROSAT_DIR`.",
            )
            set_source(cell, src)


def sanitize_outputs(notebook: dict[str, Any]) -> None:
    for cell in notebook["cells"]:
        if "outputs" in cell:
            cell["outputs"] = redact_obj(cell["outputs"])


def main() -> None:
    missing = [str(path) for path in SOURCES.values() if not path.exists()]
    if missing:
        raise SystemExit("Missing sources:\n" + "\n".join(missing))

    wine = load_nb(SOURCES["wine"])
    sanitize_outputs(wine)
    dump_nb(DEST["wine"], wine)

    rent = load_nb(SOURCES["rent"])
    patch_rent(rent)
    sanitize_outputs(rent)
    dump_nb(DEST["rent"], rent)

    nlp = load_nb(SOURCES["nlp"])
    patch_nlp(nlp)
    sanitize_outputs(nlp)
    dump_nb(DEST["nlp"], nlp)

    DEST["listings"].parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(SOURCES["listings"], DEST["listings"])

    eurosat = load_nb(SOURCES["eurosat"])
    patch_eurosat(eurosat)
    sanitize_outputs(eurosat)
    dump_nb(DEST["eurosat"], eurosat)

    for label, path in DEST.items():
        print(f"{label}: {path.relative_to(REPO_ROOT)} ({path.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
