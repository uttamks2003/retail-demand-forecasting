"""Aggregate cleaned sales and returns into net daily units per product."""

import pandas as pd

from src.cleaning import NON_PRODUCT_CODES


def _product_rows(df: pd.DataFrame) -> pd.DataFrame:
    """Keep only rows whose StockCode is a real product, using the same rules as cleaning."""
    codes = df["StockCode"].astype(str)
    is_non_product = codes.isin(NON_PRODUCT_CODES) | codes.str.startswith("gift_")
    return df[~is_non_product]


def daily_sales(sales: pd.DataFrame, returns: pd.DataFrame | None = None) -> pd.DataFrame:
    """Return one row per (date, StockCode) with net units sold that day.

    Output columns:
      date       - the calendar day (time of day removed)
      stock_code - the product code (the Day 11 target grain)
      units      - sales units minus returned units for that day

    Passing returns=None gives gross sales only, which keeps older callers working.
    """
    frames = []

    # Sales add demand. Quantity is already positive after clean_sales.
    s = _product_rows(sales)
    frames.append(pd.DataFrame({
        "date": s["InvoiceDate"].dt.normalize(),
        "stock_code": s["StockCode"].astype(str),
        "units": s["Quantity"],
    }))

    # Returns reduce demand. Count them as negative even when the export
    # stored the quantity as positive, so a return can never add units.
    if returns is not None and len(returns) > 0:
        r = _product_rows(returns)
        frames.append(pd.DataFrame({
            "date": r["InvoiceDate"].dt.normalize(),
            "stock_code": r["StockCode"].astype(str),
            "units": -r["Quantity"].abs(),
        }))

    # Stack sales and returns, then sum per product per day
    lines = pd.concat(frames, ignore_index=True)
    out = lines.groupby(["date", "stock_code"], as_index=False)["units"].sum()
    return out.sort_values(["stock_code", "date"]).reset_index(drop=True)