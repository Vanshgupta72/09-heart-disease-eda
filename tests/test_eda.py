import json
import pandas as pd
import pytest

from src.data import load_dataset, clean_dataset, infer_column_types
from src.analysis import generate_summary, create_plots, generate_html_report


def test_load_dataset_and_clean_duplicates(tmp_path):
    path = tmp_path / "heart.csv"
    pd.DataFrame({"age": [50, 50, 60], "sex": [1, 1, 0]}).to_csv(path, index=False)
    frame = load_dataset(path)
    cleaned, audit = clean_dataset(frame)
    assert len(cleaned) == 2
    assert audit["duplicate_rows_removed"] == 1
    assert audit["rows_before"] == 3


def test_missing_dataset_has_actionable_error(tmp_path):
    with pytest.raises(FileNotFoundError, match="Place heart.csv"):
        load_dataset(tmp_path / "missing.csv")


def test_empty_csv_rejected(tmp_path):
    path = tmp_path / "empty.csv"
    path.write_text("age,sex\n", encoding="utf-8")
    with pytest.raises(ValueError, match="empty"):
        load_dataset(path)


def test_duplicate_column_names_rejected(tmp_path):
    path = tmp_path / "duplicate_columns.csv"
    path.write_text("age,age\n1,2\n", encoding="utf-8")
    with pytest.raises(ValueError, match="Duplicate column"):
        load_dataset(path)


def test_infer_numeric_and_categorical_columns():
    frame = pd.DataFrame({"age": [20, 30], "sex": ["M", "F"]})
    assert infer_column_types(frame) == (["age"], ["sex"])


def test_report_and_plots_generated(tmp_path):
    frame = pd.DataFrame({
        "age": [45, 55, 65, 50],
        "chol": [180, 220, 240, 200],
        "sex": ["M", "F", "M", "F"],
        "target": [0, 1, 1, 0],
    })
    cleaned, audit = clean_dataset(frame)
    summary = generate_summary(cleaned, audit, tmp_path)
    plots = create_plots(cleaned, tmp_path)
    report = generate_html_report(cleaned, summary, plots, tmp_path)
    assert (tmp_path / "eda_summary.json").is_file()
    assert (tmp_path / "numeric_summary.csv").is_file()
    assert plots
    assert report.is_file()
    loaded = json.loads((tmp_path / "eda_summary.json").read_text(encoding="utf-8"))
    assert loaded["dataset"]["rows"] == 4


def test_summary_writes_strict_json_for_single_row_statistics(tmp_path):
    frame = pd.DataFrame({"age": [52], "chol": [210]})
    cleaned, audit = clean_dataset(frame)
    summary = generate_summary(cleaned, audit, tmp_path)
    raw_json = (tmp_path / "eda_summary.json").read_text(encoding="utf-8")
    assert "NaN" not in raw_json
    assert "Infinity" not in raw_json
    loaded = json.loads(raw_json, parse_constant=lambda value: (_ for _ in ()).throw(ValueError(value)))
    assert loaded["numeric_describe"]["age"]["std"] is None
    assert summary["numeric_describe"]["chol"]["std"] is None



@pytest.mark.parametrize("limit", [0, -1, True, 1.5])
def test_plot_category_limit_must_be_positive_integer(tmp_path, limit):
    frame = pd.DataFrame({"category": ["a", "b"]})
    with pytest.raises(ValueError, match="positive integer"):
        create_plots(frame, tmp_path, max_categories=limit)


def test_plot_generation_rejects_empty_frame(tmp_path):
    with pytest.raises(ValueError, match="empty dataset"):
        create_plots(pd.DataFrame(), tmp_path)


def test_duplicate_column_names_after_whitespace_normalization_rejected(tmp_path):
    path = tmp_path / "normalized_duplicate_columns.csv"
    path.write_text("age, age\n1,2\n", encoding="utf-8")
    with pytest.raises(ValueError, match="after trimming whitespace"):
        load_dataset(path)
