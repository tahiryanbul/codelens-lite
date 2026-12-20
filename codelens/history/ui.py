import sqlite3
from dataclasses import asdict

import pandas as pd
import streamlit as st

from codelens.history.comparison import compare_analyses
from codelens.history.repository import (
    find_duplicate,
    get_analysis,
    list_analyses,
    save_analysis,
)
from codelens.models import AnalysisResult
from codelens.report import html
from codelens.report.charts import compare_chart
from codelens.report.tables import complexity_table, findings_table

RECENT_CARDS = 6


def render_save_analysis(result: AnalysisResult) -> None:
    """Display analysis saving controls."""
    st.subheader("Save Analysis")

    label = st.text_input("Analysis label (optional)", key="history_label")

    try:
        duplicate = find_duplicate(result.fingerprint)

        confirmed = True

        if duplicate:
            st.warning("This analysis has already been saved.")
            confirmed = st.checkbox("Save anyway", key="history_confirm")

        if st.button("Save Analysis", disabled=not confirmed):
            result.label = label
            analysis_id = save_analysis(result)
            st.success(f"Analysis saved successfully. ID: {analysis_id}")

    except (sqlite3.Error, OSError):
        st.error("Unable to save the analysis. Your current results are preserved.")


def render_saved_report(result: AnalysisResult) -> None:
    """Display a previously saved analysis."""
    st.subheader(result.project_name)

    complex_count = sum(1 for metric in result.functions if metric.is_complex)
    cards = (
        ("saved-score", "Quality Score", result.score.score),
        ("saved-functions", "Functions", len(result.functions)),
        ("saved-complex", "CC > 10", complex_count),
        ("saved-findings", "Security Findings", len(result.findings)),
    )
    for column, (key, label, value) in zip(st.columns(4), cards, strict=True):
        with column, st.container(key=f"cl-card-{key}"):
            st.metric(label, value)
    st.caption(f"Label: {result.label or '-'}")

    st.subheader("Function Metrics")

    if result.functions:
        table = complexity_table(result.functions)
        st.html(html.function_table(table, show_file=table["Dosya"].nunique() > 1))
        with st.expander("Raw function data"):
            st.dataframe(
                [asdict(metric) for metric in result.functions],
                width="stretch",
                hide_index=True,
            )
    else:
        st.info("No functions found.")

    st.subheader("Security Findings")

    if result.findings:
        st.html(html.severity_pills(result.findings))
        st.html(html.finding_cards(result.findings))
        with st.expander("Raw findings data"):
            st.dataframe(findings_table(result.findings), width="stretch", hide_index=True)
    else:
        st.success("No security findings.")

    for warning in result.warnings:
        st.warning(warning)


def analysis_label(record: dict) -> str:
    """Create a readable label for saved analyses."""
    return (
        f"#{record['id']} | {record['project_name']} | "
        f"{record['label'] or '-'} | {record['created_at']}"
    )


def render_history() -> None:
    """Display saved analyses and retrieve selected reports."""
    st.header("Analysis History")

    try:
        records = list_analyses()

        if not records:
            st.info("No saved analyses yet.")
            return

        cards = st.empty()

        selected = st.selectbox(
            "Select an analysis",
            records,
            format_func=analysis_label,
            key="history_select",
        )

        # Son kayıtlar kart olarak; seçili kayıt turuncu çerçeveli.
        cards.html(html.record_cards(records[:RECENT_CARDS], selected["id"]))

        with st.expander(f"All saved analyses ({len(records)})"):
            st.dataframe(records, width="stretch", hide_index=True)

        result = get_analysis(selected["id"])

        if result is not None:
            render_saved_report(result)
        else:
            st.warning("Selected analysis could not be loaded.")

    except (sqlite3.Error, OSError):
        st.error("Unable to load analysis history.")


def status_color(value: str) -> str:
    """Return a display color for comparison status."""
    colors = {
        "improved": "color: green",
        "worsened": "color: red",
        "added": "color: blue",
    }

    return colors.get(value, "")


def format_cc(value: object, signed: bool = False) -> str:
    """CC değerini tablo için biçimlendirir: 3 -> "3", eksik -> "–", signed=True -> "+2"."""
    if value is None or value != value:  # None ya da NaN
        return "–"
    number = int(value)
    return f"{number:+d}" if signed and number else str(number)


COMPARISON_COLUMNS = {
    "key": st.column_config.TextColumn("Function", width="medium"),
    "old_cc": st.column_config.TextColumn("Old CC", width="small"),
    "new_cc": st.column_config.TextColumn("New CC", width="small"),
    "delta": st.column_config.TextColumn("Delta", width="small"),
    "status": st.column_config.TextColumn("Status", width="small"),
}


def delta_style(value: str) -> str:
    """Delta hücresi: düşüş lacivert, artış kırmızı (biçimlenmiş metin, ör. "-8")."""
    if value.startswith("-"):
        return "color: #2C4470; font-weight: 700"
    if value.startswith("+"):
        return "color: #B42318; font-weight: 700"
    return ""


def chart_labels(keys: list[str]) -> dict[str, str]:
    """Grafik etiketi: kısa ad ("calculate"); aynı ad başka dosyada da varsa tam anahtar.

    Etiket grafikte kategori olduğu için iki farklı fonksiyon aynı etiketi alamaz
    (a.py::calculate ve b.py::calculate ayrı çubuk olmalı).
    """
    names = [key.split("::", 1)[-1] for key in keys]
    return {
        key: name if names.count(name) == 1 else key for key, name in zip(keys, names, strict=True)
    }


def comparison_chart_rows(functions: list) -> pd.DataFrame:
    """Grafik için uzun tablo: her fonksiyonun Old/New CC değeri (eksik olan atlanır)."""
    labels = chart_labels(list(dict.fromkeys(item.key for item in functions)))
    rows = []
    for item in functions:
        for analysis, value in (("Old", item.old_cc), ("New", item.new_cc)):
            if value is not None:
                rows.append({"Function": labels[item.key], "Analysis": analysis, "CC": int(value)})
    return pd.DataFrame(rows, columns=["Function", "Analysis", "CC"])


def render_comparison(old: AnalysisResult, new: AnalysisResult) -> None:
    """Display quality and complexity comparison results."""
    comparison = compare_analyses(old, new)

    if comparison.different_projects:
        st.warning("You are comparing analyses from different projects.")

    col1, col2, col3 = st.columns(3)

    with col1, st.container(key="cl-card-old-score"):
        st.metric("Old Score", comparison.old_score)
    with col2, st.container(key="cl-card-new-score"):
        st.metric("New Score", comparison.new_score)
    with col3, st.container(key="cl-card-score-change"):
        st.metric("Score Change", comparison.score_delta)

    st.subheader("Function Complexity Comparison")

    if comparison.functions:
        frame = pd.DataFrame([asdict(item) for item in comparison.functions])
        # Görünüm: CC değerleri tam sayı ("1.000000" değil), eksik değer "–".
        frame["old_cc"] = frame["old_cc"].map(format_cc)
        frame["new_cc"] = frame["new_cc"].map(format_cc)
        frame["delta"] = frame["delta"].map(lambda value: format_cc(value, signed=True))

        styled = frame.style.map(status_color, subset=["status"]).map(delta_style, subset=["delta"])

        left, right = st.columns([3, 2], gap="large")
        with left:
            st.dataframe(styled, width="stretch", hide_index=True, column_config=COMPARISON_COLUMNS)
        chart_rows = comparison_chart_rows(comparison.functions)
        if not chart_rows.empty:
            with right:
                st.altair_chart(compare_chart(chart_rows), width="stretch")
    else:
        st.info("No functions to compare.")

    st.subheader("Security Findings Comparison")

    st.dataframe(
        [
            {
                "Severity": "HIGH",
                "Old": old.score.high,
                "New": new.score.high,
                "Change": comparison.security_delta["HIGH"],
            },
            {
                "Severity": "MEDIUM",
                "Old": old.score.medium,
                "New": new.score.medium,
                "Change": comparison.security_delta["MEDIUM"],
            },
            {
                "Severity": "LOW",
                "Old": old.score.low,
                "New": new.score.low,
                "Change": comparison.security_delta["LOW"],
            },
        ],
        width="stretch",
        hide_index=True,
    )


def render_compare() -> None:
    """Allow the user to compare two saved analyses."""
    st.header("Compare Analyses")

    try:
        records = list_analyses()

        if len(records) < 2:
            st.info("At least two saved analyses are required.")
            return

        old_record = st.selectbox(
            "Old analysis",
            records,
            index=1,
            format_func=analysis_label,
            key="compare_old",
        )

        new_record = st.selectbox(
            "New analysis",
            records,
            index=0,
            format_func=analysis_label,
            key="compare_new",
        )

        if old_record["id"] == new_record["id"]:
            st.warning("Please select two different analyses.")
            return

        if st.button("Compare Analyses"):
            old = get_analysis(old_record["id"])
            new = get_analysis(new_record["id"])

            if old is not None and new is not None:
                render_comparison(old, new)
            else:
                st.error("Selected analyses could not be loaded.")

    except (sqlite3.Error, OSError):
        st.error("Unable to compare saved analyses.")
