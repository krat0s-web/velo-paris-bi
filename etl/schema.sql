CREATE TABLE counters (
    id   TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    lat  REAL,
    lon  REAL
);

-- une lecture = un compteur, une heure locale (Europe/Paris)
CREATE TABLE readings (
    counter_id TEXT NOT NULL REFERENCES counters(id),
    d          TEXT NOT NULL,      -- jour AAAA-MM-JJ
    hour       INTEGER NOT NULL CHECK (hour BETWEEN 0 AND 23),
    n          REAL NOT NULL CHECK (n >= 0),
    PRIMARY KEY (counter_id, d, hour)
) WITHOUT ROWID;

CREATE INDEX idx_readings_d ON readings(d);
