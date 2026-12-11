"""Téléchargement des comptages vélo (Open Data Paris, licence ODbL)."""
from __future__ import annotations

import urllib.parse
import urllib.request
from pathlib import Path

BASE = "https://opendata.paris.fr/api/explore/v2.1/catalog/datasets/comptage-velo-donnees-compteurs/exports/csv"
FIELDS = "id_compteur,nom_compteur,sum_counts,date,coordinates"


def download(dest: Path) -> Path:
    dest.parent.mkdir(parents=True, exist_ok=True)
    url = BASE + "?" + urllib.parse.urlencode({"select": FIELDS, "delimiter": ";"})
    urllib.request.urlretrieve(url, dest)
    return dest
