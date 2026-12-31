"""Tests for src/cleaning.py. Run with: python -m pytest"""

import pandas as pd
import pytest

from src.cleaning import clean_sales, NON_PRODUCT_CODES


def make_raw(rows: list[dict]) -> pd.DataFrame:
    """Build a small raw table in the same shape as the real data."""
    base = {
        "Invoice": "536365",
        "StockCode": "85123A",
        "Description": "WHITE HANGING HEART",
        "Quantity": 6,
        "InvoiceDate": pd.Timestamp("2010-12-01 08:26"),
        "Price": 2.55,
        "Customer ID": 17850.0,
        "Country": "United Kingdom",
    }
    return pd.DataFrame([{**base, **r} for r in rows])


def test_duplicates_are_removed():
    # Two identical lines should become one sale
    raw = make_raw([{}, {}])
    sales, returns, report = clean_sales(raw)
    assert len(sales) == 1
    assert report["duplicates_removed"] == 1


def test_missing_description_is_removed():
    raw = make_raw([{"Description": None}])
    sales, _, report = clean_sales(raw)
    assert len(sales) == 0
    assert report["missing_description_removed"] == 1


def test_cancellation_goes_to_returns_not_sales():
    raw = make_raw([{"Invoice": "C536379", "Quantity": -1}])
    sales, returns, _ = clean_sales(raw)
    assert len(sales) == 0
    assert len(returns) == 1


def test_non_product_code_is_removed():
    raw = make_raw([{"StockCode": "POST", "Description": "POSTAGE"}])
    sales, _, report = clean_sales(raw)
    assert len(sales) == 0
    assert report["non_product_removed"] == 1


def test_gift_voucher_is_removed():
    raw = make_raw([{"StockCode": "gift_0001_10", "Description": "Gift Voucher"}])
    sales, _, _ = clean_sales(raw)
    assert len(sales) == 0


def test_zero_price_is_removed():
    raw = make_raw([{"Price": 0.0}])
    sales, _, report = clean_sales(raw)
    assert len(sales) == 0
    assert report["zero_price_removed"] == 1


def test_valid_sale_is_kept():
    # A normal line should survive every rule untouched
    raw = make_raw([{}])
    sales, returns, _ = clean_sales(raw)
    assert len(sales) == 1
    assert len(returns) == 0


def test_no_returns_leak_into_sales():
    # Mixed table: only the normal line may appear in sales
    raw = make_raw([{}, {"Invoice": "C536379", "Quantity": -1}, {"Quantity": -3}])
    sales, returns, _ = clean_sales(raw)
    assert (sales["Quantity"] > 0).all()
    assert not sales["Invoice"].astype(str).str.startswith("C").any()
    assert len(sales) + len(returns) == 3


def test_row_accounting_on_real_data():
    # The real dataset must balance: every raw row lands in exactly one bucket
    from src.data_loader import load_raw
    raw = load_raw()
    sales, returns, report = clean_sales(raw)
    dropped = sum(v for k, v in report.items() if k.endswith("_removed"))
    assert len(sales) + len(returns) + dropped == len(raw)