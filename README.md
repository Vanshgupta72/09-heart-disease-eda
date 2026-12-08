# Heart Disease Exploratory Data Analysis

[![CI](https://github.com/Vanshgupta72/09-heart-disease-eda/actions/workflows/ci.yml/badge.svg)](https://github.com/Vanshgupta72/09-heart-disease-eda/actions/workflows/ci.yml)

A reproducible, command-line EDA project for a heart-disease CSV dataset.
It produces descriptive statistics, data-quality summaries, visualizations,
and a standalone HTML report.

**This project is for educational data analysis only. It is not a medical
diagnostic system, clinical decision tool, or validated risk predictor.**

## Requirements

- Python 3.10+
- NumPy, pandas, Matplotlib, Seaborn

Create and activate a virtual environment:

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

macOS/Linux:

```bash
source .venv/bin/activate
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

## Analysis workflow

```mermaid
flowchart TD
    A[Heart disease CSV] --> B[Load and validate dataset]
    B --> C[Descriptive statistics]
    B --> D[Data quality summaries]
    B --> E[Exploratory visualizations]
    C --> F[HTML report]
    D --> F
    E --> F
```

This repository performs exploratory data analysis only. It is not a diagnostic system, clinical decision tool, or validated risk predictor.

## Dataset

Place the CSV file at `data/heart.csv`, or pass a different location using
`--data`.

The analysis is schema-flexible: it detects numeric and non-numeric columns
rather than assuming one fixed dataset variant. If your file contains a
target column (often named `target`), it is summarized like any other
categorical/numeric column; no medical meaning is inferred automatically.

## Run

From the repository root:

```bash
python main.py
```

Or specify paths:

```bash
python main.py --data "data/heart.csv" --output-dir "reports"
```

Original entry-point compatibility is retained:

```bash
python "src/Sample_project(heart_disease).py"
```

## Generated outputs

The default output directory is `reports/`:

- `eda_report.html` — readable report with dataset overview, quality notes,
  descriptive statistics, missing values and embedded visualizations.
- `eda_summary.json` — machine-readable dataset and quality summary.
- `numeric_summary.csv` — numeric descriptive statistics.
- `missing_values.csv` — missing-value counts by column.
- `numeric_distributions.png` — histograms for numeric features.
- `correlation_heatmap.png` — numeric correlation heatmap when at least
  two numeric columns are present.
- `category_*.png` — top category-count plots for non-numeric columns.

Exact duplicate rows are removed from the analysis copy and the number
removed is reported. Missing values are not silently imputed or discarded.

## Tests

```bash
python -m pip install pytest
python -m pytest -q
```

Tests generate temporary sample data and do not require the real dataset.

## Project structure

```text
.
├── src/
│   ├── config.py
│   ├── data.py
│   ├── analysis.py
│   └── cli.py
├── tests/
├── legacy/
├── data/
├── reports/
├── main.py
├── requirements.txt
└── QUALITY_REPORT.md
```

## Data provenance and responsible interpretation

Record the dataset source, license, and any preprocessing performed. Avoid
committing private or restricted health data. Dataset correlations and
group differences do not establish causation, diagnosis, or individual
health risk. Do not use this exploratory notebook-style analysis to make
clinical decisions.
