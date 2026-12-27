PRAGMA foreign_keys = ON;

CREATE TABLE matches (
    match_id        INTEGER PRIMARY KEY,
    season          INTEGER NOT NULL,
    match_date      TEXT NOT NULL,
    venue           TEXT NOT NULL,
    city            TEXT,
    team1           TEXT NOT NULL,
    team2           TEXT NOT NULL,
    toss_winner     TEXT NOT NULL,
    toss_decision   TEXT NOT NULL CHECK (toss_decision IN ('bat', 'field')),
    batting_first   TEXT,
    result          TEXT NOT NULL CHECK (result IN ('normal', 'tie', 'no result')),
    winner          TEXT,
    win_by_runs     INTEGER,
    win_by_wickets  INTEGER,
    reduced         INTEGER NOT NULL CHECK (reduced IN (0, 1)),
    is_playoff      INTEGER NOT NULL CHECK (is_playoff IN (0, 1)),
    is_final        INTEGER NOT NULL CHECK (is_final IN (0, 1)),
    CHECK (winner IS NOT NULL OR result = 'no result')
);

CREATE TABLE deliveries (
    match_id          INTEGER NOT NULL REFERENCES matches (match_id),
    innings           INTEGER NOT NULL CHECK (innings IN (1, 2)),
    over_no           INTEGER NOT NULL CHECK (over_no BETWEEN 1 AND 20),
    batting_team      TEXT NOT NULL,
    bowling_team      TEXT NOT NULL,
    batter            TEXT NOT NULL,
    bowler            TEXT NOT NULL,
    runs_off_bat      INTEGER NOT NULL,
    extras            INTEGER NOT NULL,
    wides             INTEGER NOT NULL,
    noballs           INTEGER NOT NULL,
    non_boundary      INTEGER NOT NULL,
    wicket_type       TEXT,
    player_dismissed  TEXT
);

CREATE INDEX idx_deliveries_match ON deliveries (match_id, innings);
