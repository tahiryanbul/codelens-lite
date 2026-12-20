import sqlite3
from dataclasses import asdict

import streamlit as st

from codelens.history.comparison import compare_analyses
from codelens.history.repository import (
    find_duplicate,
    get_analysis,
    list_analyses,
    save_analysis,
)
from codelens.models import AnalysisResult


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

    st.metric("Quality Score", result.score.score)
    st.caption(f"Label: {result.label or '-'}")

    st.subheader("Function Metrics")

    if result.functions:
        st.dataframe(
            [asdict(metric) for metric in result.functions],
            width="stretch",
        )
    else:
        st.info("No functions found.")

    st.subheader("Security Findings")

    if result.findings:
        st.dataframe(
            [asdict(finding) for finding in result.findings],
            width="stretch",
        )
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

        st.dataframe(records, width="stretch")

        selected = st.selectbox(
            "Select an analysis",
            records,
            format_func=analysis_label,
            key="history_select",
        )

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


def render_comparison(old: AnalysisResult, new: AnalysisResult) -> None:
    """Display quality and complexity comparison results."""
    comparison = compare_analyses(old, new)

    if comparison.different_projects:
        st.warning("You are comparing analyses from different projects.")

    col1, col2, col3 = st.columns(3)

    col1.metric("Old Score", comparison.old_score)
    col2.metric("New Score", comparison.new_score)
    col3.metric("Score Change", comparison.score_delta)

    st.bar_chart(
        {
            "Analysis": ["Old", "New"],
            "Quality Score": [comparison.old_score, comparison.new_score],
        },
        x="Analysis",
        y="Quality Score",
        sort=False,
    )

    st.subheader("Function Complexity Comparison")

    if comparison.functions:
        import pandas as pd

        frame = pd.DataFrame([asdict(item) for item in comparison.functions])
        # Görünüm: CC değerleri tam sayı ("1.000000" değil), eksik değer "–".
        frame["old_cc"] = frame["old_cc"].map(format_cc)
        frame["new_cc"] = frame["new_cc"].map(format_cc)
        frame["delta"] = frame["delta"].map(lambda value: format_cc(value, signed=True))

        styled = frame.style.map(status_color, subset=["status"])

        st.dataframe(styled, width="stretch", hide_index=True)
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
