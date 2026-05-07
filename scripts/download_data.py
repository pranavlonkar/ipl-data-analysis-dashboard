import os
import subprocess
import sys
from pathlib import Path


def _fail(message):
    """Print a clear download failure message and raise an exception."""
    print(message)
    raise RuntimeError(message)


def download_ipl_data():
    """Download the Kaggle IPL dataset and verify the expected CSV files."""
    data_dir = Path("data")
    data_dir.mkdir(exist_ok=True)

    kaggle_json_paths = [
        Path(os.path.expanduser("~/.kaggle/kaggle.json")),
        Path(os.environ.get("USERPROFILE", "")) / ".kaggle" / "kaggle.json",
    ]
    kaggle_env_configured = bool(os.environ.get("KAGGLE_USERNAME") and os.environ.get("KAGGLE_KEY"))
    kaggle_configured = kaggle_env_configured or any(path.exists() for path in kaggle_json_paths)

    if not kaggle_configured:
        print("ERROR: kaggle.json not found.")
        print("Setup instructions:")
        print("  1. Go to https://www.kaggle.com/settings")
        print("  2. Click 'Create New Token'")
        print("  3. Save kaggle.json to ~/.kaggle/kaggle.json")
        print("  4. Run: chmod 600 ~/.kaggle/kaggle.json")
        print("Streamlit Cloud: add KAGGLE_USERNAME and KAGGLE_KEY to app secrets.")
        raise RuntimeError("Kaggle credentials are not configured.")

    print("Downloading IPL dataset from Kaggle...")
    result = subprocess.run(
        [
            "kaggle",
            "datasets",
            "download",
            "-d",
            "nowke9/ipldata",
            "--unzip",
            "-p",
            str(data_dir),
        ],
        capture_output=True,
        text=True,
        check=False,
    )

    if result.returncode != 0:
        _fail(
            "ERROR: Kaggle download failed.\n"
            "Please ensure kaggle.json is configured at ~/.kaggle/kaggle.json\n"
            "Download manually from: https://www.kaggle.com/datasets/nowke9/ipldata\n"
            "Place matches.csv and deliveries.csv in the data/ folder.\n"
            f"Download failed: {result.stderr}"
        )

    required = [data_dir / "matches.csv", data_dir / "deliveries.csv"]
    for file_path in required:
        if not file_path.exists():
            _fail(f"ERROR: {file_path} not found after download.")

    print("Dataset downloaded successfully.")
    print("matches.csv and deliveries.csv are ready in data/ folder.")
    print(f"  matches.csv: {(data_dir / 'matches.csv').stat().st_size:,} bytes")
    print(f"  deliveries.csv: {(data_dir / 'deliveries.csv').stat().st_size:,} bytes")


if __name__ == "__main__":
    try:
        download_ipl_data()
    except RuntimeError:
        sys.exit(1)
