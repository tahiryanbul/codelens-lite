"""UC-03/04 grafikleri (Altair; Streamlit ile birlikte gelir, ek bağımlılık yok).

Grafikler `tables.py`'deki sayım tablolarından üretilir; böylece grafikteki
sayılar tablodakilerle birebir aynıdır (FR04.4, FR05.2).
"""

from __future__ import annotations

import altair as alt
import pandas as pd

from codelens.report.tables import RANKS, SEVERITIES

# A (iyi) lacivertten F (kötü) turuncuya: temanın iki rengi
RANK_COLORS = ["#1E3A6E", "#3F5F96", "#8FA3C4", "#F2A66B", "#E8731F", "#B5541C"]
SEVERITY_COLORS = ["#B42318", "#E8731F", "#8FA3C4"]


def rank_chart(counts: pd.DataFrame) -> alt.Chart:
    """Rank (A–F) başına fonksiyon sayısı çubuk grafiği."""
    return (
        alt.Chart(counts)
        .mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4)
        .encode(
            x=alt.X("Rank:N", sort=RANKS, title="Radon rank", axis=alt.Axis(labelAngle=0)),
            y=alt.Y(
                "Fonksiyon sayısı:Q",
                title="Fonksiyon sayısı",
                axis=alt.Axis(tickMinStep=1, format="d"),
            ),
            color=alt.Color(
                "Rank:N", scale=alt.Scale(domain=RANKS, range=RANK_COLORS), legend=None
            ),
            tooltip=["Rank", "Fonksiyon sayısı"],
        )
        .properties(height=280)
    )


def severity_chart(counts: pd.DataFrame) -> alt.Chart:
    """Severity başına bulgu sayısı çubuk grafiği."""
    return (
        alt.Chart(counts)
        .mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4)
        .encode(
            x=alt.X("Severity:N", sort=SEVERITIES, title="Severity", axis=alt.Axis(labelAngle=0)),
            y=alt.Y(
                "Bulgu sayısı:Q", title="Bulgu sayısı", axis=alt.Axis(tickMinStep=1, format="d")
            ),
            color=alt.Color(
                "Severity:N",
                scale=alt.Scale(domain=SEVERITIES, range=SEVERITY_COLORS),
                legend=None,
            ),
            tooltip=["Severity", "Bulgu sayısı"],
        )
        .properties(height=280)
    )
