"""Reusable descriptive statistics and plot generation."""
from __future__ import annotations

from pathlib import Path
import json
import math
from numbers import Real

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

from .data import infer_column_types


def _safe_filename(name: str) -> str:
    safe = "".join(ch.lower() if ch.isalnum() else "_" for ch in str(name)).strip("_")
    return safe or "column"


def _json_safe(value):
    """Convert pandas/numpy values and non-finite floats to strict JSON values."""
    if isinstance(value, dict):
        return {str(key): _json_safe(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_json_safe(item) for item in value]
    if pd.isna(value):
        return None
    if isinstance(value, Real):
        number = float(value)
        return number if math.isfinite(number) else None
    if hasattr(value, "item"):
        return _json_safe(value.item())
    return value


def generate_summary(frame: pd.DataFrame, audit: dict, output_dir: str | Path):
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    numeric, categorical = infer_column_types(frame)

    summary = {
        "dataset": {
            "rows": int(frame.shape[0]),
            "columns": int(frame.shape[1]),
            "column_names": frame.columns.tolist(),
            "numeric_columns": numeric,
            "categorical_columns": categorical,
        },
        "data_quality": audit,
        "missing_values_by_column": {
            str(k): int(v) for k, v in frame.isna().sum().items()
        },
        "numeric_describe": (
            frame[numeric].describe().round(4).to_dict()
            if numeric else {}
        ),
        "categorical_cardinality": {
            str(c): int(frame[c].nunique(dropna=True)) for c in categorical
        },
    }
    safe_summary = _json_safe(summary)
    with (output_dir / "eda_summary.json").open("w", encoding="utf-8") as file:
        json.dump(safe_summary, file, ensure_ascii=False, indent=2, allow_nan=False)
    if numeric:
        frame[numeric].describe().T.to_csv(output_dir / "numeric_summary.csv")
    frame.isna().sum().rename("missing_count").to_csv(output_dir / "missing_values.csv")
    return safe_summary


def create_plots(frame: pd.DataFrame, output_dir: str | Path, max_categories: int = 20):
    if isinstance(max_categories, bool) or not isinstance(max_categories, int) or max_categories < 1:
        raise ValueError("max_categories must be a positive integer.")
    if frame.empty:
        raise ValueError("Cannot create plots from an empty dataset.")

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    numeric, categorical = infer_column_types(frame)
    generated = []

    if numeric:
        count = len(numeric)
        cols = 2
        rows = (count + cols - 1) // cols
        fig, axes = plt.subplots(rows, cols, figsize=(13, max(4, rows * 3.5)))
        axes_list = list(axes.flat) if hasattr(axes, "flat") else [axes]
        for ax, column in zip(axes_list, numeric):
            values = pd.to_numeric(frame[column], errors="coerce").dropna()
            if values.empty:
                ax.set_visible(False)
                continue
            ax.hist(values, bins="auto", edgecolor="black", alpha=0.8)
            ax.set_title(f"Distribution: {column}")
            ax.set_xlabel(str(column))
            ax.set_ylabel("Count")
        for ax in axes_list[len(numeric):]:
            ax.set_visible(False)
        fig.tight_layout()
        path = output_dir / "numeric_distributions.png"
        fig.savefig(path, dpi=150, bbox_inches="tight")
        plt.close(fig)
        generated.append(str(path))

        if len(numeric) >= 2:
            corr = frame[numeric].corr(numeric_only=True)
            fig, ax = plt.subplots(figsize=(max(7, len(numeric) * 0.8), max(5, len(numeric) * 0.65)))
            image = ax.imshow(corr.to_numpy(), cmap="coolwarm", vmin=-1, vmax=1, aspect="auto")
            ax.set_xticks(range(len(corr.columns)), labels=corr.columns, rotation=45, ha="right")
            ax.set_yticks(range(len(corr.index)), labels=corr.index)
            if len(numeric) <= 12:
                for row in range(len(corr.index)):
                    for col in range(len(corr.columns)):
                        value = corr.iloc[row, col]
                        if pd.notna(value):
                            ax.text(col, row, f"{value:.2f}", ha="center", va="center", fontsize=8)
            fig.colorbar(image, ax=ax, label="Correlation")
            ax.set_title("Numeric Feature Correlation")
            fig.tight_layout()
            path = output_dir / "correlation_heatmap.png"
            fig.savefig(path, dpi=150, bbox_inches="tight")
            plt.close(fig)
            generated.append(str(path))

    for column in categorical:
        counts = frame[column].fillna("Missing").astype(str).value_counts().head(max_categories)
        if counts.empty:
            continue
        fig, ax = plt.subplots(figsize=(10, max(4, len(counts) * 0.35)))
        ax.barh(counts.index.astype(str), counts.values, edgecolor="black", alpha=0.8)
        ax.invert_yaxis()
        ax.set_title(f"Top categories: {column}")
        ax.set_xlabel("Count")
        ax.set_ylabel(column)
        fig.tight_layout()
        path = output_dir / f"category_{_safe_filename(column)}.png"
        fig.savefig(path, dpi=150, bbox_inches="tight")
        plt.close(fig)
        generated.append(str(path))

    return generated


def generate_html_report(frame: pd.DataFrame, summary: dict, plots: list[str], output_dir: str | Path):
    output_dir = Path(output_dir)
    sections = [
        "<h1>Heart Disease Dataset — Exploratory Data Analysis</h1>",
        "<p><strong>Scope:</strong> Descriptive data analysis only. This report is not a diagnostic or clinical prediction tool.</p>",
        f"<h2>Dataset overview</h2><p>{summary['dataset']['rows']} rows, {summary['dataset']['columns']} columns.</p>",
        f"<h2>Data quality</h2><pre>{json.dumps(summary['data_quality'], indent=2)}</pre>",
        "<h2>Missing values</h2>",
        frame.isna().sum().to_frame("Missing values").to_html(),
        "<h2>Numeric summary</h2>",
        (frame.describe(include="all").to_html() if not frame.empty else "<p>No rows</p>"),
        "<h2>Visualizations</h2>",
    ]
    for plot in plots:
        name = Path(plot).name
        sections.append(f'<h3>{name}</h3><img src="{name}" style="max-width:100%;height:auto">')
    html = """<!doctype html><html><head><meta charset="utf-8"><title>Heart Disease EDA</title>
    <style>body{font-family:Arial,sans-serif;max-width:1100px;margin:2rem auto;padding:0 1rem}
    table{border-collapse:collapse}th,td{padding:.4rem;border:1px solid #ddd;text-align:left}
    pre{background:#f5f5f5;padding:1rem}</style></head><body>""" + "\n".join(sections) + "</body></html>"
    (output_dir / "eda_report.html").write_text(html, encoding="utf-8")
    return output_dir / "eda_report.html"
