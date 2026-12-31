"""Tests for src/aggregation.py. Run with: python -m pytest"""

import pandas as pd

from src.aggregation import daily_sales


def make_sales(rows: list[dict]) -> pd.DataFrame:
    """Build a small cleaned-sales table with the columns daily_sales needs."""
    base = {
        "StockCode": "85123A",
        "Quantity": 1,
        "InvoiceDate": pd.Timestamp("2010-12-01 08:26"),
    }
    return pd.DataFrame([{**base, **r} for r in rows])


def test_same_day_sales_are_summed():
    # Two lines for the same product on the same day should become one row
    sales = make_sales([{"Quantity": 3}, {"Quantity": 4}])
    out = daily_sales(sales)
    assert len(out) == 1
    assert out.loc[0, "units"] == 7


def test_different_times_same_day_are_one_bucket():
    # 08:26 and 17:45 on the same date must not create two rows
    sales = make_sales([
        {"InvoiceDate": pd.Timestamp("2010-12-01 08:26")},
        {"InvoiceDate": pd.Timestamp("2010-12-01 17:45")},
    ])
    out = daily_sales(sales)
    assert len(out) == 1


def test_different_products_stay_separate():
    # The same day for two products gives two rows, one per product
    sales = make_sales([{"StockCode": "A"}, {"StockCode": "B"}])
    out = daily_sales(sales)
    assert set(out["stock_code"]) == {"A", "B"}
    assert len(out) == 2


def test_missing_days_are_not_filled():
    # Days with no sales produce no row here; zero-filling happens later
    sales = make_sales([
        {"InvoiceDate": pd.Timestamp("2010-12-01 10:00")},
        {"InvoiceDate": pd.Timestamp("2010-12-05 10:00")},
    ])
    out = daily_sales(sales)
    assert len(out) == 2


def test_total_units_are_preserved():
    # Aggregation must not create or lose units
    sales = make_sales([{"Quantity": 2}, {"Quantity": 5, "StockCode": "B"}])
    out = daily_sales(sales)
    assert out["units"].sum() == sales["Quantity"].sum()