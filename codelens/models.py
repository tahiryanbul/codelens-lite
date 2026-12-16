"""CodeLens Lite ortak veri modeli (modüller arası sözleşme).

Sahibi: Buğra. Phase 2 sonunda dondurulur; değişiklik PR ve 4 kişinin onayıyla yapılır.
Yüklenen kod burada yalnızca metin olarak tutulur, hiçbir yerde çalıştırılmaz.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Literal

Severity = Literal["LOW", "MEDIUM", "HIGH"]
Confidence = Literal["LOW", "MEDIUM", "HIGH"]
Rank = Literal["A", "B", "C", "D", "E", "F"]

CC_THRESHOLD = 10  # CC bu değeri GEÇERSE fonksiyon karmaşık sayılır (UC-03, FR04)


@dataclass(frozen=True)
class SourceFile:
    """K1 üretir (ingest.load_sources), Buğra ve K3 tüketir."""

    path: str  # tek dosyada dosya adı, ZIP'te göreli yol: "pkg/utils.py"
    content: str
    line_count: int
    syntax_error: str | None = None
    syntax_error_line: int | None = None

    @property
    def is_valid(self) -> bool:
        return self.syntax_error is None


@dataclass(frozen=True)
class FunctionMetric:
    """Buğra üretir (UC-03). Metotlarda name = "Sinif.metot"."""

    file_path: str
    name: str
    lineno: int
    endline: int
    complexity: int
    rank: Rank

    @property
    def key(self) -> str:
        """UC-08 eşleştirme anahtarı: dosya yolu + fonksiyon adı."""
        return f"{self.file_path}::{self.name}"

    @property
    def is_complex(self) -> bool:
        return self.complexity > CC_THRESHOLD


@dataclass(frozen=True)
class SecurityFinding:
    """Buğra üretir (UC-04). Bandit'in UNDEFINED severity değeri LOW sayılır."""

    file_path: str
    line: int
    test_id: str  # Bandit kuralı, ör. "B602"
    description: str
    severity: Severity
    confidence: Confidence


@dataclass(frozen=True)
class ScoreBreakdown:
    """Score = 100 - min(50, 50*R_cc) - min(50, 20H + 8M + 2L), 0–100'e kırpılır."""

    score: int
    complex_ratio: float  # R_cc, 0–1
    cc_penalty: float  # 0–50
    security_penalty: float  # 0–50
    high: int
    medium: int
    low: int


@dataclass
class AnalysisResult:
    """UC-03/04 çıktısı; K4 bunu SQLite'a kaydeder (UC-07)."""

    project_name: str
    fingerprint: str  # yüklenen kodun SHA-256'sı
    file_paths: list[str]
    functions: list[FunctionMetric]
    findings: list[SecurityFinding]
    score: ScoreBreakdown
    warnings: list[str] = field(default_factory=list)  # atlanan dosyalar vb.
    label: str = ""
    created_at: datetime = field(default_factory=datetime.now)


@dataclass(frozen=True)
class Suggestion:
    """K3 üretir (UC-05/06). Öneri hiçbir zaman otomatik uygulanmaz."""

    function_key: str  # FunctionMetric.key
    original_code: str
    suggested_code: str
    explanation: str
    masked_count: int
    original_cc: int
    # suggested_cc: int | None  # öneri geçersiz Python ise None
