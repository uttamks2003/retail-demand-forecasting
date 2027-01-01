# %% [markdown]
# # Day 13: Exploratory data analysis
# Looks at daily product-level sales before any modeling.
# Each "# %%" line starts a new cell you can run on its own in VS Code.

# %%
# Imports and the cleaned daily table.
# Loading the cleaned table takes about 10 seconds, so we cache it in data/.
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

from src.aggregation import daily_sales
from src.cleaning import clean_sales
from src.data_loader import DATA_DIR, load_raw

DAILY_PICKLE = DATA_DIR / "daily_sales.pkl"

if DAILY_PICKLE.exists():
    daily = pd.read_pickle(DAILY_PICKLE)
else:
    sales, returns, _ = clean_sales(load_raw())
    daily = daily_sales(sales, returns)
    daily.to_pickle(DAILY_PICKLE)

print(daily.shape)
daily.head()

# %%
# Total units sold per day across all products: is overall demand growing,
# flat, or seasonal?
total_per_day = daily.groupby("date")["units"].sum()

fig, ax = plt.subplots(figsize=(12, 4))
total_per_day.plot(ax=ax)
ax.set_title("Total units sold per day (all products)")
ax.set_ylabel("Units")
plt.tight_layout()
fig.savefig("reports/daily_total_units.png", dpi=150)
plt.close(fig)

# %%
# Top 10 products by total units over the whole period.
top10 = daily.groupby("stock_code")["units"].sum().nlargest(10)
print(top10)

# %%
# Share of days each product had any sales.
# A low share means intermittent demand, which affects which models make sense.
days_in_range = daily["date"].nunique()
active_share = daily.groupby("stock_code")["date"].nunique() / days_in_range
print(active_share.describe())

# %%
# Sales by calendar month: is there a seasonal pattern?
monthly = total_per_day.groupby(total_per_day.index.month).mean()
print(monthly.round(0))

# %%
# Which products drive the biggest spike days?
spikes = total_per_day.nlargest(5)
print(spikes)
for d in spikes.index:
    top_lines = daily[daily["date"] == d].nlargest(3, "units")[["stock_code", "units"]]
    print("\n", d.date())
    print(top_lines.to_string(index=False))

# %%
# How many calendar days have no sales at all, and when?
all_days = pd.date_range(daily["date"].min(), daily["date"].max(), freq="D")
missing_days = all_days.difference(total_per_day.index)
print("Calendar days with no sales:", len(missing_days))
print(pd.Series(missing_days).dt.to_period("M").value_counts().sort_index())

# %%
# Check 1: are the repeated 2010 lines real separate invoices?
from src.cleaning import clean_sales
from src.data_loader import load_raw

sales, _, _ = clean_sales(load_raw())
for d in ["2010-08-09", "2010-09-27"]:
    day = sales[sales["InvoiceDate"].dt.normalize() == d]
    print(d, "invoices that day:", day["Invoice"].nunique())
    print(day[day["StockCode"].isin(["21088", "21096", "16047"])]
        [["Invoice", "StockCode", "Quantity", "Price", "InvoiceDate"]].to_string(index=False))

# %%
# Check 2: the two single-line bulk entries
for d, code in [("2011-12-09", "23843"), ("2011-01-18", "23166")]:
    big = sales[(sales["StockCode"] == code) & (sales["InvoiceDate"].dt.normalize() == d)]
    print(d, code)
    print(big[["Invoice", "Quantity", "Price", "Customer ID", "Country"]].to_string(index=False))

# %%
# Diagnostic: are StockCode values a mix of int and str?
from src.cleaning import clean_sales
from src.data_loader import load_raw

raw = load_raw()
print(raw["StockCode"].map(type).value_counts())

# Does the code 21088 exist as int, as str, or both?
print("int 21088:", (raw["StockCode"] == 21088).sum())
print("str '21088':", (raw["StockCode"] == "21088").sum())