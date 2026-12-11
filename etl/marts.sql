-- Couche « marts » : une vue par graphique du tableau de bord.

-- Passages par jour, nombre de compteurs actifs, et moyenne mobile 7 jours.
CREATE VIEW daily AS
WITH d AS (
    SELECT d, SUM(n) AS total, COUNT(DISTINCT counter_id) AS counters
    FROM readings GROUP BY d
)
SELECT d, total, counters,
       AVG(total) OVER (ORDER BY d ROWS BETWEEN 6 PRECEDING AND CURRENT ROW) AS avg7
FROM d;

-- Profil horaire moyen, semaine contre week-end (moyenne par jour, tous compteurs confondus).
CREATE VIEW hourly_profile AS
WITH per_day AS (
    SELECT d, hour, SUM(n) AS total,
           CASE WHEN strftime('%w', d) IN ('0','6') THEN 'weekend' ELSE 'semaine' END AS kind
    FROM readings GROUP BY d, hour
)
SELECT kind, hour, AVG(total) AS avg_total FROM per_day GROUP BY kind, hour;

-- Carte de chaleur jour de la semaine x heure (0 = lundi).
CREATE VIEW heatmap AS
WITH per_day AS (
    SELECT d, hour, SUM(n) AS total FROM readings GROUP BY d, hour
)
SELECT (CAST(strftime('%w', d) AS INTEGER) + 6) % 7 AS dow, hour, AVG(total) AS avg_total
FROM per_day GROUP BY dow, hour;

-- Mois complets uniquement : on écarte le mois en cours.
CREATE VIEW monthly AS
SELECT substr(d, 1, 7) AS month, SUM(n) AS total, COUNT(DISTINCT d) AS days
FROM readings
GROUP BY month
HAVING days >= 28;

-- Classement des compteurs sur les 12 derniers mois disponibles.
CREATE VIEW top_counters AS
SELECT c.name, c.lat, c.lon, SUM(r.n) AS total, RANK() OVER (ORDER BY SUM(r.n) DESC) AS rank
FROM readings r JOIN counters c ON c.id = r.counter_id
WHERE r.d > date((SELECT MAX(d) FROM readings), '-365 days')
GROUP BY c.id;

-- Indicateurs clés.
CREATE VIEW kpis AS
SELECT (SELECT SUM(n) FROM readings) AS total,
       (SELECT COUNT(*) FROM counters) AS counters,
       (SELECT MIN(d) FROM readings) AS first_day,
       (SELECT MAX(d) FROM readings) AS last_day,
       (SELECT d FROM daily ORDER BY total DESC LIMIT 1) AS record_day,
       (SELECT total FROM daily ORDER BY total DESC LIMIT 1) AS record_total;
