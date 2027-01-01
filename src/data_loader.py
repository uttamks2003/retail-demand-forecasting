"""Load the raw UCI Online Retail II data."""

from pathlib import Path  # Builds file paths that work on Windows and macOS

import pandas as pd  # Table library used for all data work

# The project root is two levels above this file: src/data_loader.py -> project root
DATA_DIR = Path(__file__).resolve().parent.parent / "data"
RAW_XLSX = DATA_DIR / "online_retail_II.xlsx"  # The original Excel download
RAW_PICKLE = DATA_DIR / "raw_combined.pkl"     # Fast cache of the combined table


def load_raw(use_cache: bool = True) -> pd.DataFrame:
    """Return both yearly sheets combined into one DataFrame.

    StockCode is forced to text in every row. Excel stores purely numeric
    codes (like 21088) as integers and mixed codes (like 85123A) as text,
    so without this, comparisons such as StockCode == "21088" miss rows.
    """
    if use_cache and RAW_PICKLE.exists():
        df = pd.read_pickle(RAW_PICKLE)
    else:
        xl = pd.ExcelFile(RAW_XLSX)
        df = pd.concat(
            [pd.read_excel(xl, sheet_name=s) for s in xl.sheet_names],
            ignore_index=True,
        )
        df.to_pickle(RAW_PICKLE)

    # Convert every code to text and remove stray spaces (e.g. " Bank Charges")
    df["StockCode"] = df["StockCode"].astype(str).str.strip()
    return df