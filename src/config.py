"""Project paths and default configuration."""
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DATA_PATH = PROJECT_ROOT / "data" / "heart.csv"
DEFAULT_OUTPUT_DIR = PROJECT_ROOT / "reports"
RANDOM_SEED = 42
