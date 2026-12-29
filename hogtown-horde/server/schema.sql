-- one row a player: their best run. player is a hash of a random id the browser keeps, never sent back out
CREATE TABLE IF NOT EXISTS scores (player TEXT PRIMARY KEY, name TEXT NOT NULL, score INTEGER NOT NULL, dist INTEGER NOT NULL, place TEXT NOT NULL, at INTEGER NOT NULL, hidden INTEGER NOT NULL DEFAULT 0) WITHOUT ROWID;
CREATE INDEX IF NOT EXISTS scores_top ON scores (hidden, score DESC, at);
-- run tickets already handed in, so one ticket counts once; cleared after a day
CREATE TABLE IF NOT EXISTS used (run TEXT PRIMARY KEY, at INTEGER NOT NULL) WITHOUT ROWID;
-- requests per caller in a ten-minute window, under a hash that changes daily: no addresses are kept
CREATE TABLE IF NOT EXISTS hits (who TEXT PRIMARY KEY, n INTEGER NOT NULL, at INTEGER NOT NULL) WITHOUT ROWID;
