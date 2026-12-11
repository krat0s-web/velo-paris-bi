# Le vélo à Paris, heure par heure

Tableau de bord de décisionnel construit sur les **comptages vélo des compteurs permanents de la Ville de Paris** (Open Data, licence ODbL) : plus d'un million de relevés horaires, 113 compteurs.

```
CSV open data  ->  extract  ->  load (nettoyage, SQLite)  ->  vues SQL (marts)  ->  data.json  ->  tableau de bord web
```

## Ce que montre le projet

- **ETL** en Python (bibliothèque standard seulement) : téléchargement, nettoyage, chargement par lots.
- **Qualité des données** : rapport de rejets à chaque chargement (comptages manquants ou négatifs, dates invalides, doublons), contraintes SQL (`PRIMARY KEY`, `CHECK`).
- **Fuseau horaire** : les dates sources sont en UTC, converties en heure de Paris (heure d'été comprise) avant d'agréger. Sans ça, le profil horaire est décalé d'une ou deux heures.
- **SQL analytique** (`etl/marts.sql`) : fonctions de fenêtre (moyenne mobile sur 7 jours, `RANK`), CTE, une vue par graphique.
- **Tableau de bord statique** (Chart.js, Leaflet) : KPI, tendance, profil semaine/week-end, carte de chaleur jour × heure, classement des compteurs, carte. Il n'a pas besoin de serveur.
- **Tests** (pytest) de la conversion de fuseau, des règles de nettoyage et des agrégats, plus une **CI** GitHub Actions.
- **Mise à jour automatique** : un workflow hebdomadaire relance l'ETL et republie `web/data.json`.

## Lancer

```bash
python -m etl                  # télécharge (~100 Mo), charge dans data/velo.db, écrit web/data.json
python -m etl --skip-download  # réutilise le CSV déjà téléchargé
cd web && python -m http.server 8000
```

Puis ouvrir http://localhost:8000

Tests : `pip install pytest && pytest`

## À savoir pour lire les graphiques

Le total par jour additionne les compteurs actifs ce jour-là. Des compteurs sont installés ou tombent en panne au fil du temps, donc une variation du total ne veut pas toujours dire plus ou moins de cyclistes. Le tableau de bord le rappelle sous le graphique.

## Déploiement

Le dossier `web/` est un site statique. Le fichier `vercel.json` à la racine indique à Vercel de servir ce dossier, donc il suffit d'importer le dépôt sans rien régler. GitHub Pages marche aussi.
