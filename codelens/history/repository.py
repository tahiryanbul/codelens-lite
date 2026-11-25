import json
from contextlib import closing
from datetime import datetime
from pathlib import Path

from codelens.history.database import DEFAULT_DB_PATH, get_connection, init_db
from codelens.models import (
    AnalysisResult,
    FunctionMetric,
    ScoreBreakdown,
    SecurityFinding,
)


def save_analysis(
    result: AnalysisResult,
    db_path: str | Path = DEFAULT_DB_PATH,
) -> int:
    """Save an analysis and return its database ID."""
    init_db(db_path)

    with closing(get_connection(db_path)) as conn, conn:
        cursor = conn.execute(
            """
            INSERT INTO analyses (
                project_name, fingerprint, label, created_at,
                file_paths, warnings, score, complex_ratio,
                cc_penalty, security_penalty, high, medium, low
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                result.project_name,
                result.fingerprint,
                result.label,
                result.created_at.isoformat(),
                json.dumps(result.file_paths),
                json.dumps(result.warnings),
                result.score.score,
                result.score.complex_ratio,
                result.score.cc_penalty,
                result.score.security_penalty,
                result.score.high,
                result.score.medium,
                result.score.low,
            ),
        )

        analysis_id = cursor.lastrowid

        conn.executemany(
            """
            INSERT INTO function_metrics (
                analysis_id, file_path, name, lineno,
                endline, complexity, rank
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            [
                (
                    analysis_id,
                    metric.file_path,
                    metric.name,
                    metric.lineno,
                    metric.endline,
                    metric.complexity,
                    metric.rank,
                )
                for metric in result.functions
            ],
        )

        conn.executemany(
            """
            INSERT INTO findings (
                analysis_id, file_path, line, test_id,
                description, severity, confidence
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            [
                (
                    analysis_id,
                    finding.file_path,
                    finding.line,
                    finding.test_id,
                    finding.description,
                    finding.severity,
                    finding.confidence,
                )
                for finding in result.findings
            ],
        )

        return analysis_id


def list_analyses(
    db_path: str | Path = DEFAULT_DB_PATH,
) -> list[dict]:
    """List saved analyses, newest first."""
    init_db(db_path)

    with closing(get_connection(db_path)) as conn:
        rows = conn.execute(
            """
            SELECT id, project_name, fingerprint,
                   label, created_at, score
            FROM analyses
            ORDER BY created_at DESC, id DESC
            """
        ).fetchall()

        return [dict(row) for row in rows]


def find_duplicate(
    fingerprint: str,
    db_path: str | Path = DEFAULT_DB_PATH,
) -> bool:
    """Check whether the same source fingerprint exists."""
    init_db(db_path)

    with closing(get_connection(db_path)) as conn:
        row = conn.execute(
            """
            SELECT id FROM analyses
            WHERE fingerprint = ?
            LIMIT 1
            """,
            (fingerprint,),
        ).fetchone()

        return row is not None


def get_analysis(
    analysis_id: int,
    db_path: str | Path = DEFAULT_DB_PATH,
) -> AnalysisResult | None:
    """Retrieve a complete saved analysis."""
    init_db(db_path)

    with closing(get_connection(db_path)) as conn:
        row = conn.execute(
            "SELECT * FROM analyses WHERE id = ?",
            (analysis_id,),
        ).fetchone()

        if row is None:
            return None

        functions = conn.execute(
            """
            SELECT file_path, name, lineno,
                   endline, complexity, rank
            FROM function_metrics
            WHERE analysis_id = ?
            ORDER BY id
            """,
            (analysis_id,),
        ).fetchall()

        findings = conn.execute(
            """
            SELECT file_path, line, test_id,
                   description, severity, confidence
            FROM findings
            WHERE analysis_id = ?
            ORDER BY id
            """,
            (analysis_id,),
        ).fetchall()

        return AnalysisResult(
            project_name=row["project_name"],
            fingerprint=row["fingerprint"],
            label=row["label"],
            created_at=datetime.fromisoformat(row["created_at"]),
            file_paths=json.loads(row["file_paths"]),
            warnings=json.loads(row["warnings"]),
            functions=[FunctionMetric(**dict(item)) for item in functions],
            findings=[SecurityFinding(**dict(item)) for item in findings],
            score=ScoreBreakdown(
                score=row["score"],
                complex_ratio=row["complex_ratio"],
                cc_penalty=row["cc_penalty"],
                security_penalty=row["security_penalty"],
                high=row["high"],
                medium=row["medium"],
                low=row["low"],
            ),
        )
