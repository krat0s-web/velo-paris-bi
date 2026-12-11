import sqlite3
from pathlib import Path

from etl.export import export
from etl.load import load, parse_row

HEADER = "id_compteur;nom_compteur;sum_counts;date;coordinates\n"


def write(tmp_path: Path, *lines: str) -> Path:
    p = tmp_path / "raw.csv"
    p.write_text(HEADER + "\n".join(lines) + "\n", encoding="utf-8")
    return p


def test_utc_converted_to_paris_time():
    _, (_, day, hour, _) = parse_row(
        {"id_compteur": "a", "nom_compteur": "A", "sum_counts": "5", "date": "2026-07-01T22:00:00+00:00", "coordinates": ""}
    )
    # 22 h UTC en été = minuit à Paris, donc le lendemain
    assert (day, hour) == ("2026-07-02", 0)


def test_cleaning_rules_and_report(tmp_path):
    raw = write(
        tmp_path,
        "a;Rue A;10;2026-01-05T08:00:00+00:00;48.85, 2.35",
        "a;Rue A;10;2026-01-05T08:00:00+00:00;48.85, 2.35",   # doublon
        "a;Rue A;;2026-01-05T09:00:00+00:00;48.85, 2.35",     # comptage manquant
        "a;Rue A;-3;2026-01-05T10:00:00+00:00;48.85, 2.35",   # négatif
        "a;Rue A;4;pas-une-date;48.85, 2.35",                  # date invalide
        ";Rue X;4;2026-01-05T11:00:00+00:00;",                 # compteur manquant
    )
    rep = load(raw, tmp_path / "t.db")
    assert rep.read == 6 and rep.loaded == 1
    assert rep.rejected == {
        "comptage manquant": 1, "comptage négatif": 1, "date invalide": 1,
        "compteur manquant": 1, "doublon (compteur, jour, heure)": 1,
    }


def test_marts_and_export(tmp_path):
    # lundi 5 et mardi 6 janvier 2026, samedi 10
    lines = []
    for day, n in (("05", 10), ("06", 30), ("10", 50)):
        for h in (8, 9):
            lines.append(f"a;Rue A;{n};2026-01-{day}T0{h - 1}:00:00+00:00;48.85, 2.35")
    rep = load(write(tmp_path, *lines), tmp_path / "t.db")
    assert rep.loaded == 6

    data = export(tmp_path / "t.db", tmp_path / "out" / "data.json")
    assert data["kpis"]["total"] == 180
    assert data["kpis"]["record_day"] == "2026-01-10" and data["kpis"]["record_total"] == 100
    assert [x["total"] for x in data["daily"]] == [20, 60, 100]
    assert data["daily"][2]["avg7"] == 60                       # (20 + 60 + 100) / 3
    weekend = [x for x in data["hourly"] if x["kind"] == "weekend" and x["hour"] == 8]
    assert weekend[0]["avg_total"] == 50
    assert {x["dow"] for x in data["heatmap"]} == {0, 1, 5}     # lun, mar, sam
    assert (tmp_path / "out" / "data.json").exists()


def test_db_enforces_constraints(tmp_path):
    load(write(tmp_path, "a;Rue A;1;2026-01-05T08:00:00+00:00;"), tmp_path / "t.db")
    con = sqlite3.connect(tmp_path / "t.db")
    try:
        con.execute("INSERT INTO readings VALUES ('a','2026-01-05',9,-1)")
        raised = False
    except sqlite3.IntegrityError:
        raised = True
    assert raised
