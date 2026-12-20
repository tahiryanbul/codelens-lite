"""Rapor ve geçmiş ekranları için HTML parçaları (yalnızca görünüm).

Streamlit'ten bağımsızdır; birim testle doğrulanır. Kullanıcıdan gelen her metin
(dosya adı, fonksiyon adı, Bandit açıklaması, proje adı, etiket) `html.escape` ile
kaçışlanır; böylece adında HTML olan bir dosya sayfayı bozamaz.
"""

from __future__ import annotations

from datetime import datetime
from html import escape

import pandas as pd

from codelens.models import CC_THRESHOLD, ScoreBreakdown, SecurityFinding

NAVY = "#14213D"
INK = "#1B2A47"
MUTED = "#5A6780"
ORANGE = "#D9580D"
RED = "#B42318"
BLUE = "#3B5A92"

# Skor bandı: (alt sınır, etiket, renk, açık zemin, koyu yazı). Skoru değiştirmez.
SCORE_BANDS = [
    (80, "İyi", "#1E3A6E", "#E3E9F4", "#1E3A6E"),
    (50, "Orta", ORANGE, "#FDEBDD", "#9A3B08"),
    (0, "Zayıf", RED, "#FDE3E1", "#8E1B12"),
]

SEVERITY_STYLE = {
    "HIGH": ("YÜKSEK", "#FDE3E1", "#8E1B12"),
    "MEDIUM": ("ORTA", "#FDEBDD", "#9A3B08"),
    "LOW": ("DÜŞÜK", "#E3E9F4", "#2C4470"),
}
SEVERITY_ORDER = {"HIGH": 0, "MEDIUM": 1, "LOW": 2}

_CC_BAR_MAX = 20  # CC 20 ve üstü dolu çubuk


def score_band(score: int) -> tuple[str, str]:
    """Skorun bandı ve rengi (ör. 68 → ("Orta", turuncu))."""
    label, color, _, _ = _band(score)
    return label, color


def _band(score: int) -> tuple[str, str, str, str]:
    for lower, label, color, tint, ink in SCORE_BANDS:
        if score >= lower:
            return label, color, tint, ink
    _, label, color, tint, ink = SCORE_BANDS[-1]
    return label, color, tint, ink


def pill(text: str, tint: str, ink: str) -> str:
    """Küçük yuvarlak etiket. `text` kaçışlanır."""
    return f'<span class="cl-pill" style="background:{tint};color:{ink}">{escape(str(text))}</span>'


def format_penalty(value: float) -> str:
    """Ceza puanı: 25.0 → "25", 16.67 → "16.7"."""
    text = f"{value:.1f}"
    return text[:-2] if text.endswith(".0") else text


def score_card(breakdown: ScoreBreakdown) -> str:
    """Halka göstergeli skor kartı ve skorun nereden düştüğü."""
    label, color, tint, ink = _band(breakdown.score)
    percent = max(0, min(100, breakdown.score))
    ring = (
        f'<div class="cl-ring" role="img" aria-label="Kalite skoru {breakdown.score} / 100" '
        f'style="background:conic-gradient({color} 0 {percent}%, #EEF1F6 {percent}% 100%)">'
        f'<div class="cl-ring-hole"><span class="cl-ring-value">{breakdown.score}</span>'
        '<span class="cl-ring-max">/ 100</span></div></div>'
    )
    return (
        '<div class="cl-score">'
        f"{ring}"
        '<div class="cl-score-text">'
        '<div class="cl-eyebrow">KALİTE SKORU</div>'
        f"<div>{pill(label, tint, ink)}</div>"
        '<div class="cl-breakdown">100'
        f'<br><b class="cl-neg">−{format_penalty(breakdown.cc_penalty)}</b> karmaşıklık'
        f'<br><b class="cl-neg">−{format_penalty(breakdown.security_penalty)}</b> güvenlik'
        "</div></div></div>"
    )


def _cc_cell(cc: int) -> str:
    over = cc > CC_THRESHOLD
    badge_bg, badge_ink, bar = (RED, "#FFFFFF", RED) if over else ("#E3E9F4", INK, BLUE)
    width = min(cc, _CC_BAR_MAX) / _CC_BAR_MAX * 100
    return (
        '<div class="cl-cc">'
        f'<span class="cl-cc-badge" style="background:{badge_bg};color:{badge_ink}">{cc}</span>'
        f'<div class="cl-track"><div style="width:{width:.0f}%;background:{bar}"></div></div>'
        "</div>"
    )


def _rank_cell(rank: str) -> str:
    color = BLUE if rank in ("A", "B") else RED
    return f'<b style="color:{color}">{escape(str(rank))}</b>'


def function_table(table: pd.DataFrame, show_file: bool) -> str:
    """CC rozetli ve çubuklu fonksiyon tablosu. `table`: tables.complexity_table çıktısı."""
    rows = []
    for row in table.itertuples(index=False):
        where = f"satır {int(row.Satır)}"
        if show_file:
            where = f"{escape(str(row.Dosya))} · {where}"
        rows.append(
            "<tr>"
            f'<th scope="row"><div class="cl-mono">{escape(str(row.Fonksiyon))}</div>'
            f'<div class="cl-sub">{where}</div></th>'
            f"<td>{_cc_cell(int(row.CC))}</td>"
            f"<td>{_rank_cell(row.Rank)}</td>"
            "</tr>"
        )
    return (
        '<div class="cl-table-wrap"><table class="cl-table">'
        '<thead><tr><th scope="col" style="width:46%">Fonksiyon</th>'
        '<th scope="col" style="width:40%">Karmaşıklık (CC)</th>'
        '<th scope="col" style="width:14%">Rank</th></tr></thead>'
        f"<tbody>{''.join(rows)}</tbody></table></div>"
    )


def severity_pills(findings: list[SecurityFinding]) -> str:
    """Yüksek / Orta / Düşük bulgu sayıları."""
    parts = []
    for severity, (label, tint, ink) in SEVERITY_STYLE.items():
        count = sum(1 for f in findings if f.severity == severity)
        parts.append(pill(f"{label.capitalize()} {count}", tint, ink))
    return f'<div class="cl-pills">{"".join(parts)}</div>'


def finding_cards(findings: list[SecurityFinding]) -> str:
    """Güvenlik bulguları, önem sırasına göre kartlar halinde."""
    ordered = sorted(findings, key=lambda f: (SEVERITY_ORDER.get(f.severity, 3), f.file_path))
    cards = []
    for f in ordered:
        label, tint, ink = SEVERITY_STYLE.get(f.severity, (f.severity, "#F1F3F7", INK))
        cards.append(
            '<article class="cl-finding">'
            f'<div class="cl-finding-top">{pill(label, tint, ink)}'
            f'<span class="cl-mono cl-sub">{escape(f.test_id)} · '
            f"{escape(f.file_path)}:{int(f.line)}</span></div>"
            f'<div class="cl-finding-text">{escape(f.description)}</div>'
            f'<div class="cl-sub">Güven: {escape(f.confidence)}</div>'
            "</article>"
        )
    return f'<div class="cl-findings">{"".join(cards)}</div>'


def format_timestamp(value: object) -> str:
    """'2026-12-20T13:38:49.614919' → '20.12.2026 13:38'; çözülemezse metnin kendisi."""
    try:
        return datetime.fromisoformat(str(value)).strftime("%d.%m.%Y %H:%M")
    except ValueError:
        return str(value)


def record_cards(records: list[dict], selected_id: object = None) -> str:
    """Kayıtlı analiz kartları (proje, skor bandı, etiket, tarih)."""
    cards = []
    for record in records:
        score = int(record.get("score") or 0)
        label, _, tint, ink = _band(score)
        chosen = " cl-record-on" if record.get("id") == selected_id else ""
        cards.append(
            f'<article class="cl-record{chosen}">'
            f'<div class="cl-record-top"><span class="cl-mono">'
            f"{escape(str(record.get('project_name', '')))}</span>"
            f"{pill(f'{score} · {label}', tint, ink)}</div>"
            f'<div class="cl-sub">#{escape(str(record.get("id", "")))} · '
            f"{escape(format_timestamp(record.get('created_at', '')))}</div>"
            f'<div class="cl-record-label">{escape(str(record.get("label") or "–"))}</div>'
            "</article>"
        )
    return f'<div class="cl-records">{"".join(cards)}</div>'
