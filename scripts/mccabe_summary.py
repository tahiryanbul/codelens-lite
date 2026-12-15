"""Projenin McCabe (cyclomatic complexity) özet tablosunu üretir (Phase 4, K2).

Kullanım:
    python scripts/mccabe_summary.py            # Markdown tablo
    python scripts/mccabe_summary.py --csv      # CSV

Radon'un `cc_visit` sonucundan yalnızca fonksiyon ve metotlar alınır (sınıf blokları
hariç); bu, `radon cc` komutunun fonksiyon satırlarıyla aynı değerleri verir.
"""

from __future__ import annotations

import argparse
import sys
from dataclasses import dataclass
from pathlib import Path

from radon.complexity import cc_rank, cc_visit
from radon.visitors import Class, Function

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "codelens"
THRESHOLD = 10

# modül adı -> (sahibi, klasör ya da dosya listesi)
MODULES: dict[str, tuple[str, list[str]]] = {
    "ingest/": ("K1 Ayşenur", ["ingest"]),
    "analysis/": ("K2 Buğra", ["analysis"]),
    "report/": ("K2 Buğra", ["report"]),
    "ai/": ("K3 Tuana", ["ai"]),
    "history/": ("K4 Tahir", ["history"]),
    "app.py + models.py": ("Ortak", ["app.py", "models.py"]),
}


@dataclass
class ModuleSummary:
    module: str
    owner: str
    functions: list[tuple[str, int]]

    @property
    def count(self) -> int:
        return len(self.functions)

    @property
    def average(self) -> float:
        return sum(cc for _, cc in self.functions) / self.count if self.count else 0.0

    @property
    def highest(self) -> tuple[str, int]:
        return max(self.functions, key=lambda f: f[1]) if self.functions else ("-", 0)

    @property
    def over_threshold(self) -> int:
        return sum(1 for _, cc in self.functions if cc > THRESHOLD)


def _functions_in(blocks: list) -> list[Function]:
    """Radon bloklarından fonksiyon ve metotlar (iç sınıf metotları dahil)."""
    result = [b for b in blocks if isinstance(b, Function)]
    for cls in (b for b in blocks if isinstance(b, Class)):
        for inner in cls.inner_classes:
            result.extend(inner.methods)
    return result


def _files(targets: list[str]) -> list[Path]:
    files: list[Path] = []
    for target in targets:
        path = PACKAGE / target
        files.extend(sorted(path.rglob("*.py")) if path.is_dir() else [path])
    return [f for f in files if f.exists()]


def summarize() -> list[ModuleSummary]:
    summaries = []
    for module, (owner, targets) in MODULES.items():
        functions = []
        for file in _files(targets):
            for block in _functions_in(cc_visit(file.read_text(encoding="utf-8"))):
                functions.append((block.fullname, block.complexity))
        summaries.append(ModuleSummary(module, owner, functions))
    return summaries


def _total(summaries: list[ModuleSummary]) -> ModuleSummary:
    every = [f for s in summaries for f in s.functions]
    return ModuleSummary("Toplam", "", every)


def to_markdown(summaries: list[ModuleSummary]) -> str:
    lines = [
        "| Modül | Sahibi | Fonksiyon | Ortalama CC | En yüksek CC | CC > 10 |",
        "|---|---|---|---|---|---|",
    ]
    for s in [*summaries, _total(summaries)]:
        name, cc = s.highest
        highest = f"{cc} ({cc_rank(cc)}) `{name}`" if s.count else "-"
        average = f"{s.average:.2f} ({cc_rank(round(s.average))})" if s.count else "-"
        row = f"| {s.module} | {s.owner} | {s.count} | {average} | {highest} | {s.over_threshold} |"
        lines.append(row.replace("| Toplam |", "| **Toplam** |"))
    return "\n".join(lines)


def to_csv(summaries: list[ModuleSummary]) -> str:
    rows = ["module,owner,functions,average_cc,max_cc,max_function,over_threshold"]
    for s in summaries:
        name, cc = s.highest
        rows.append(
            f"{s.module},{s.owner},{s.count},{s.average:.2f},{cc},{name},{s.over_threshold}"
        )
    return "\n".join(rows)


def rank_distribution(summaries: list[ModuleSummary]) -> dict[str, int]:
    counts = {r: 0 for r in "ABCDEF"}
    for s in summaries:
        for _, cc in s.functions:
            counts[cc_rank(cc)] += 1
    return counts


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--csv", action="store_true", help="CSV çıktısı")
    args = parser.parse_args(argv)
    summaries = summarize()
    print(to_csv(summaries) if args.csv else to_markdown(summaries))
    print(f"\nRank dağılımı: {rank_distribution(summaries)}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
