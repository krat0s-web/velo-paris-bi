"""Chargement du CSV brut dans SQLite avec nettoyage et rapport de qualité."""
from __future__ import annotations

import csv
import sqlite3
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

PARIS = ZoneInfo("Europe/Paris")
SCHEMA = Path(__file__).with_name("schema.sql")


@dataclass
class Report:
    read: int = 0
    loaded: int = 0
    rejected: dict[str, int] = field(default_factory=dict)

    def reject(self, why: str) -> None:
        self.rejected[why] = self.rejected.get(why, 0) + 1


def parse_row(row: dict[str, str]):
    """Renvoie (compteur, lecture) ou lève ValueError avec le motif de rejet."""
    cid = (row.get("id_compteur") or "").strip()
    if not cid:
        raise ValueError("compteur manquant")
    try:
        n = float(row["sum_counts"])
    except (TypeError, ValueError):
        raise ValueError("comptage manquant") from None
    if n < 0:
        raise ValueError("comptage négatif")
    try:
        ts = datetime.fromisoformat(row["date"]).astimezone(PARIS)  # UTC -> heure de Paris
    except (TypeError, ValueError):
        raise ValueError("date invalide") from None
    lat = lon = None
    if row.get("coordinates"):
        try:
            lat, lon = (float(x) for x in row["coordinates"].split(","))
        except ValueError:
            pass
    return (cid, row["nom_compteur"].strip(), lat, lon), (cid, ts.strftime("%Y-%m-%d"), ts.hour, n)


def load(csv_path: Path, db_path: Path) -> Report:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    if db_path.exists():
        db_path.unlink()
    con = sqlite3.connect(db_path)
    con.executescript(SCHEMA.read_text())
    rep = Report()
    counters: dict[str, tuple] = {}
    batch: list[tuple] = []
    with open(csv_path, newline="", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f, delimiter=";"):
            rep.read += 1
            try:
                c, r = parse_row(row)
            except ValueError as e:
                rep.reject(str(e))
                continue
            counters[c[0]] = c
            batch.append(r)
            if len(batch) >= 50_000:
                con.executemany("INSERT OR IGNORE INTO readings VALUES (?,?,?,?)", batch)
                batch.clear()
    con.executemany("INSERT OR IGNORE INTO readings VALUES (?,?,?,?)", batch)
    con.executemany("INSERT INTO counters VALUES (?,?,?,?)", counters.values())
    (rep.loaded,) = con.execute("SELECT COUNT(*) FROM readings").fetchone()
    dup = rep.read - sum(rep.rejected.values()) - rep.loaded
    if dup:
        rep.rejected["doublon (compteur, jour, heure)"] = dup
    con.executescript((Path(__file__).with_name("marts.sql")).read_text())
    con.commit()
    con.close()
    return rep
