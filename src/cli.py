"""CLI for heart disease exploratory data analysis."""
import argparse
import sys

from .config import DEFAULT_DATA_PATH, DEFAULT_OUTPUT_DIR
from .data import load_dataset, clean_dataset
from .analysis import generate_summary, create_plots, generate_html_report


def build_parser():
    parser = argparse.ArgumentParser(
        description="Generate descriptive EDA outputs for a heart-disease CSV dataset."
    )
    parser.add_argument("--data", default=str(DEFAULT_DATA_PATH), help="Path to heart.csv.")
    parser.add_argument("--output-dir", default=str(DEFAULT_OUTPUT_DIR),
                        help="Directory for report, CSV summaries and plots.")
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        raw = load_dataset(args.data)
        frame, audit = clean_dataset(raw)
        print(f"Loaded dataset: {raw.shape[0]} rows x {raw.shape[1]} columns")
        print(f"Removed exact duplicate rows: {audit['duplicate_rows_removed']}")
        print(f"Remaining rows: {frame.shape[0]}")
        print("\nMissing values by column:")
        print(frame.isna().sum().to_string())
        summary = generate_summary(frame, audit, args.output_dir)
        plots = create_plots(frame, args.output_dir)
        report = generate_html_report(frame, summary, plots, args.output_dir)
        print("\nEDA completed.")
        print(f"HTML report: {report}")
        print(f"Summary JSON: {args.output_dir}/eda_summary.json")
        print(f"Plots generated: {len(plots)}")
        print("Note: descriptive analysis only; not a medical diagnostic tool.")
        return 0
    except (FileNotFoundError, ValueError, OSError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
