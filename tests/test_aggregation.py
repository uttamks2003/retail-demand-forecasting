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
    sales = make_sales([{"StockCode": "22423"}, {"StockCode": "85123A"}])
    out = daily_sales(sales)
    assert set(out["stock_code"]) == {"22423", "85123A"}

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
    sales = make_sales([{"Quantity": 2}, {"Quantity": 5, "StockCode": "22423"}])
    out = daily_sales(sales)
    assert out["units"].sum() == sales["Quantity"].sum()

def make_returns(rows: list[dict]) -> pd.DataFrame:
    """Build a small returns table with the columns daily_sales needs."""
    base = {
        "StockCode": "85123A",
        "Quantity": -1,
        "InvoiceDate": pd.Timestamp("2010-12-01 09:00"),
    }
    return pd.DataFrame([{**base, **r} for r in rows])


def test_returns_reduce_same_day_units():
    # 10 sold, 4 returned on the same day: 6 net
    sales = make_sales([{"Quantity": 10}])
    returns = make_returns([{"Quantity": -4}])
    out = daily_sales(sales, returns)
    assert out.loc[0, "units"] == 6


def test_matched_sale_and_cancellation_net_to_zero():
    # A bulk sale fully reversed the same day should count as no demand
    sales = make_sales([{"Quantity": 80995, "StockCode": "23843"}])
    returns = make_returns([{"Quantity": -80995, "StockCode": "23843"}])
    out = daily_sales(sales, returns)
    assert out.loc[0, "units"] == 0


def test_positive_return_quantity_still_reduces_demand():
    # Some exports store returns as positive; they must still subtract
    sales = make_sales([{"Quantity": 5}])
    returns = make_returns([{"Quantity": 2}])
    out = daily_sales(sales, returns)
    assert out.loc[0, "units"] == 3


def test_total_net_units_equal_sales_minus_returns():
    sales = make_sales([{"Quantity": 3}, {"Quantity": 7, "StockCode": "22423"}])
    returns = make_returns([{"Quantity": -2}])
    out = daily_sales(sales, returns)
    assert out["units"].sum() == 3 + 7 - 2


def test_non_product_returns_are_ignored():
    # A POST (postage) return must not create a fake product row
    sales = make_sales([{"Quantity": 5}])
    returns = make_returns([{"StockCode": "POST", "Quantity": -1}])
    out = daily_sales(sales, returns)
    assert set(out["stock_code"]) == {"85123A"}
    assert out["units"].sum() == 5

def test_excluded_code_is_not_counted_as_product():
    # Code "B" (bad-debt adjustment) is on the exclusion list and must not appear
    sales = make_sales([{"StockCode": "B"}])
    out = daily_sales(sales)
    assert len(out) == 0
