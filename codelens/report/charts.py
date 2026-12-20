"""UC-03/04 grafikleri (Altair; Streamlit ile birlikte gelir, ek bağımlılık yok).

Grafikler `tables.py`'deki sayım tablolarından üretilir; böylece grafikteki
sayılar tablodakilerle birebir aynıdır (FR04.4, FR05.2). Çubuklar yataydır ve
değer her çubuğun yanında yazılıdır; eksen ve ızgara sade tutulur.
"""

from __future__ import annotations

import altair as alt
import pandas as pd

from codelens.report.tables import RANKS, SEVERITIES

# A–B lacivert (CC ≤ 10), C ve sonrası kırmızı (tablodaki rozetlerle aynı)
RANK_COLORS = ["#1E3A6E", "#3B5A92", "#B42318", "#8E1B12", "#6E150E", "#5C1009"]
SEVERITY_COLORS = ["#B42318", "#D9580D", "#3B5A92"]
OLD_COLOR = "#8FA3C4"
NEW_COLOR = "#D9580D"
_LABEL_COLOR = "#1B2A47"
_MUTED = "#5A6780"


def _bar_with_values(data: pd.DataFrame, category: str, value: str, order, colors) -> alt.Chart:
    """Kategoriler solda, değerler çubuğun sağında yazılı yatay çubuk grafik."""
    base = alt.Chart(data).encode(
        y=alt.Y(
            f"{category}:N",
            sort=order,
            title=None,
            axis=alt.Axis(labelColor=_LABEL_COLOR, labelFontSize=13, ticks=False, domain=False),
        ),
        x=alt.X(f"{value}:Q", title=None, axis=None),
        tooltip=[category, value],
    )
    bars = base.mark_bar(cornerRadiusEnd=5, height=20).encode(
        color=alt.Color(f"{category}:N", scale=alt.Scale(domain=order, range=colors), legend=None)
    )
    labels = base.mark_text(align="left", dx=6, fontSize=13, fontWeight="bold").encode(
        text=alt.Text(f"{value}:Q", format="d"), color=alt.value(_LABEL_COLOR)
    )
    return (
        (bars + labels)
        .properties(height=34 * len(order))
        .configure_view(strokeWidth=0)
        .configure_axis(grid=False)
    )


def rank_chart(counts: pd.DataFrame) -> alt.LayerChart:
    """Rank (A–F) başına fonksiyon sayısı."""
    return _bar_with_values(counts, "Rank", "Fonksiyon sayısı", RANKS, RANK_COLORS)


def severity_chart(counts: pd.DataFrame) -> alt.LayerChart:
    """Severity başına bulgu sayısı."""
    return _bar_with_values(counts, "Severity", "Bulgu sayısı", SEVERITIES, SEVERITY_COLORS)


def compare_chart(rows: pd.DataFrame) -> alt.Chart:
    """Fonksiyon başına eski/yeni CC, gruplu sütun grafik. `rows`: Function, Analysis, CC."""
    order = ["Old", "New"]
    return (
        alt.Chart(rows)
        .mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4)
        .encode(
            x=alt.X(
                "Function:N",
                sort=None,
                title=None,
                axis=alt.Axis(labelAngle=0, labelLimit=120, labelColor=_LABEL_COLOR),
            ),
            xOffset=alt.XOffset("Analysis:N", sort=order),
            y=alt.Y(
                "CC:Q", title="CC", axis=alt.Axis(tickMinStep=1, format="d", labelColor=_MUTED)
            ),
            color=alt.Color(
                "Analysis:N",
                sort=order,
                scale=alt.Scale(domain=order, range=[OLD_COLOR, NEW_COLOR]),
                legend=alt.Legend(orient="top", title=None, labelColor=_LABEL_COLOR),
            ),
            tooltip=["Function", "Analysis", "CC"],
        )
        .properties(height=300)
        .configure_view(strokeWidth=0)
    )
