"""Aggregate cleaned sales lines into daily units per product."""

import pandas as pd


def daily_sales(sales: pd.DataFrame) -> pd.DataFrame:
    """Return one row per (date, StockCode) with the total units sold that day.

    Output columns:
      date       - the calendar day (time of day removed)
      stock_code - the product code (the Day 11 target grain)
      units      - total Quantity sold that day
    """
    # Keep only the calendar date. Two sales at 08:26 and 14:03 on the
    # same day must land in the same bucket.
    df = sales.assign(date=sales["InvoiceDate"].dt.normalize())

    # Sum quantity per product per day. Days with no sales produce no row here;
    # filling those gaps with zeros happens later, when we build the forecast series.
    out = (
        df.groupby(["date", "StockCode"], as_index=False)["Quantity"]
        .sum()
        .rename(columns={"StockCode": "stock_code", "Quantity": "units"})
    )
    return out.sort_values(["stock_code", "date"]).reset_index(drop=True)