"""Load the raw UCI Online Retail II data."""

from pathlib import Path  # Builds file paths that work on Windows and macOS

import pandas as pd  # Table library used for all data work

# The project root is two levels above this file: src/data_loader.py -> project root
DATA_DIR = Path(__file__).resolve().parent.parent / "data"
RAW_XLSX = DATA_DIR / "online_retail_II.xlsx"  # The original Excel download
RAW_PICKLE = DATA_DIR / "raw_combined.pkl"     # Fast cache of the combined table


def load_raw(use_cache: bool = True) -> pd.DataFrame:
    """Return both yearly sheets combined into one DataFrame."""
    # Reading the pickle takes seconds; reading the Excel file takes about a minute
    if use_cache and RAW_PICKLE.exists():
        return pd.read_pickle(RAW_PICKLE)

    # Open the Excel file once so both sheets can be read from it
    xl = pd.ExcelFile(RAW_XLSX)

    # Read each sheet into its own DataFrame, then stack them into one table.
    # ignore_index=True renumbers the rows 0..N so the index is continuous.
    df = pd.concat(
        [pd.read_excel(xl, sheet_name=s) for s in xl.sheet_names],
        ignore_index=True,
    )

    # Save the combined table so future runs skip the slow Excel read
    df.to_pickle(RAW_PICKLE)
    return df