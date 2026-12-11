"""python -m etl [--skip-download]"""
from __future__ import annotations

import argparse
from pathlib import Path

from .export import export
from .extract import download
from .load import load

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--skip-download", action="store_true", help="réutilise data/raw/comptages.csv")
    args = ap.parse_args()
    raw = ROOT / "data" / "raw" / "comptages.csv"
    if not args.skip_download or not raw.exists():
        print("Téléchargement…")
        download(raw)
    rep = load(raw, ROOT / "data" / "velo.db")
    print(f"lignes lues : {rep.read:,} | chargées : {rep.loaded:,}")
    for why, n in rep.rejected.items():
        print(f"  rejetées ({why}) : {n:,}")
    data = export(ROOT / "data" / "velo.db", ROOT / "web" / "data.json")
    print("export web/data.json :", data["kpis"])


if __name__ == "__main__":
    main()
