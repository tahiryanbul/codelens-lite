import sqlite3
from pathlib import Path

DEFAULT_DB_PATH = Path("data/history.db")

SCHEMA = """
CREATE TABLE IF NOT EXISTS analyses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    project_name TEXT NOT NULL,
    fingerprint TEXT NOT NULL,
    label TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    file_paths TEXT NOT NULL,
    warnings TEXT NOT NULL,
    score INTEGER NOT NULL CHECK(score BETWEEN 0 AND 100),
    complex_ratio REAL NOT NULL,
    cc_penalty REAL NOT NULL,
    security_penalty REAL NOT NULL,
    high INTEGER NOT NULL,
    medium INTEGER NOT NULL,
    low INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS function_metrics (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    analysis_id INTEGER NOT NULL,
    file_path TEXT NOT NULL,
    name TEXT NOT NULL,
    lineno INTEGER NOT NULL,
    endline INTEGER NOT NULL,
    complexity INTEGER NOT NULL,
    rank TEXT NOT NULL,
    FOREIGN KEY (analysis_id)
        REFERENCES analyses(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS findings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    analysis_id INTEGER NOT NULL,
    file_path TEXT NOT NULL,
    line INTEGER NOT NULL,
    test_id TEXT NOT NULL,
    description TEXT NOT NULL,
    severity TEXT NOT NULL,
    confidence TEXT NOT NULL,
    FOREIGN KEY (analysis_id)
        REFERENCES analyses(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_analyses_fingerprint
    ON analyses(fingerprint);

CREATE INDEX IF NOT EXISTS idx_function_metrics_analysis
    ON function_metrics(analysis_id);

CREATE INDEX IF NOT EXISTS idx_findings_analysis
    ON findings(analysis_id);
"""


def get_connection(
    db_path: str | Path = DEFAULT_DB_PATH,
) -> sqlite3.Connection:
    """Create a SQLite connection with foreign keys enabled."""
    path = Path(db_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(path)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")

    return connection


def init_db(db_path: str | Path = DEFAULT_DB_PATH) -> None:
    """Initialize the analysis history database."""
    connection = get_connection(db_path)

    try:
        connection.executescript(SCHEMA)
        connection.commit()
    finally:
        connection.close()
