
from pathlib import Path
import argparse
import pandas as pd

# Directory containing the FD001 text files
DATA_DIR = Path("src/data/raw")
OUTPUT_DIR = Path("src/data/processed")

# CMAPSS FD00X contains 26 columns
COLUMNS = [
    "engine_id",
    "cycle",
    "setting_1",
    "setting_2",
    "setting_3",
    *[f"sensor_{i}" for i in range(1, 22)],
]


def convert_txt_to_csv(filename: str) -> None:
    """Convert a whitespace-separated CMAPSS text file to CSV."""
    input_path = DATA_DIR / filename
    output_path = OUTPUT_DIR / filename.replace(".txt", ".csv")

    if not input_path.exists():
        raise FileNotFoundError(f"File not found: {input_path}")

    # Read whitespace-separated values
    df = pd.read_csv(
        input_path,
        sep=r"\s+",
        header=None,
        names=COLUMNS,
    )

    if df.shape[1] != len(COLUMNS):
        raise ValueError(f"Expected {len(COLUMNS)} columns, got {df.shape[1]} for {input_path}")

    # Save as a standard CSV file
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, index=False)

    print(f"Converted: {input_path} -> {output_path}")
    print(f"Shape: {df.shape}")
    print(f"Columns: {len(df.columns)}")


parser = argparse.ArgumentParser(description="Convert NASA C-MAPSS dataset files into CSV.")
parser.add_argument(
    "--dataname",
    required=True,
    choices=["FD001", "FD002", "FD003", "FD004"],
    help="Dataset to convert (FD001, FD002, FD003, or FD004).",
)
args = parser.parse_args()
FDXXX = args.dataname
files = [
    f"train_{FDXXX}.txt",
    f"test_{FDXXX}.txt",
    f"RUL_{FDXXX}.txt",
]

for filename in files:
    if filename == f"RUL_{FDXXX}.txt":
        # Official RUL file has one value per row, without a header
        input_path = DATA_DIR / filename
        if not input_path.exists():
            raise FileNotFoundError(f"File not found: {input_path}")

        df = pd.read_csv(
            input_path,
            sep=r"\s+",
            header=None,
            names=["RUL"],
        )

        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        output_path = OUTPUT_DIR / f"RUL_{FDXXX}.csv"
        df.to_csv(output_path, index=False)

        print(f"Converted: {input_path} -> {output_path}")
        print(f"Shape: {df.shape}")
    else:
        convert_txt_to_csv(filename)

