"""Exporte les vues SQL en JSON pour le tableau de bord statique."""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path


def rows(con: sqlite3.Connection, sql: str) -> list[dict]:
    cur = con.execute(sql)
    cols = [c[0] for c in cur.description]
    return [dict(zip(cols, r)) for r in cur]


def export(db_path: Path, out: Path) -> dict:
    con = sqlite3.connect(db_path)
    data = {
        "kpis": rows(con, "SELECT * FROM kpis")[0],
        "daily": rows(con, "SELECT d, ROUND(total) total, counters, ROUND(avg7) avg7 FROM daily ORDER BY d"),
        "hourly": rows(con, "SELECT kind, hour, ROUND(avg_total) avg_total FROM hourly_profile ORDER BY kind, hour"),
        "heatmap": rows(con, "SELECT dow, hour, ROUND(avg_total) avg_total FROM heatmap ORDER BY dow, hour"),
        "monthly": rows(con, "SELECT month, ROUND(total) total FROM monthly ORDER BY month"),
        "top": rows(con, "SELECT rank, name, lat, lon, ROUND(total) total FROM top_counters ORDER BY rank LIMIT 15"),
    }
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")))
    con.close()
    return data
