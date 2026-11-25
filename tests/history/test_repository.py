from codelens.history.repository import (
    find_duplicate,
    get_analysis,
    list_analyses,
    save_analysis,
)
from codelens.models import (
    AnalysisResult,
    FunctionMetric,
    ScoreBreakdown,
    SecurityFinding,
)


def sample_analysis():
    return AnalysisResult(
        project_name="demo-project",
        fingerprint="a" * 64,
        file_paths=["main.py"],
        functions=[
            FunctionMetric(
                file_path="main.py",
                name="calculate",
                lineno=1,
                endline=10,
                complexity=5,
                rank="A",
            )
        ],
        findings=[
            SecurityFinding(
                file_path="main.py",
                line=3,
                test_id="B101",
                description="Example finding",
                severity="LOW",
                confidence="HIGH",
            )
        ],
        score=ScoreBreakdown(
            score=98,
            complex_ratio=0.0,
            cc_penalty=0.0,
            security_penalty=2.0,
            high=0,
            medium=0,
            low=1,
        ),
        label="v1",
    )


def test_empty_history(tmp_path):
    db = tmp_path / "test.db"
    assert list_analyses(db) == []


def test_save_analysis(tmp_path):
    db = tmp_path / "test.db"
    analysis_id = save_analysis(sample_analysis(), db)

    assert analysis_id > 0
    assert len(list_analyses(db)) == 1


def test_get_analysis(tmp_path):
    db = tmp_path / "test.db"
    original = sample_analysis()
    analysis_id = save_analysis(original, db)

    assert get_analysis(analysis_id, db) == original


def test_find_duplicate(tmp_path):
    db = tmp_path / "test.db"
    result = sample_analysis()

    assert not find_duplicate(result.fingerprint, db)

    save_analysis(result, db)

    assert find_duplicate(result.fingerprint, db)


def test_missing_analysis(tmp_path):
    db = tmp_path / "test.db"
    assert get_analysis(999, db) is None
