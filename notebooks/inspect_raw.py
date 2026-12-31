"""Count data-quality problems in the raw table before cleaning anything."""

from src.data_loader import load_raw  # Our loader from Step 1

df = load_raw()  # Load the combined table (uses the cache after the first run)

# How many blanks each column has
print("Missing values per column:")
print(df.isna().sum())

# Rows with no product name: these can't be modeled as a product
print("\nMissing Description:", df["Description"].isna().sum())

# Rows with no customer ID: we keep them, since the target is units, not customers
print("Missing Customer ID:", df["Customer ID"].isna().sum())

# Invoices starting with 'C' are cancellations
print("Cancellation invoices (C*):", df["Invoice"].astype(str).str.startswith("C").sum())

# Zero or negative quantity: returns, cancellations, or corrections
print("Quantity <= 0:", (df["Quantity"] <= 0).sum())

# Zero or negative price: usually free items or errors
print("Price <= 0:", (df["Price"] <= 0).sum())

# Identical rows, usually duplicated entries from the export
print("Exact duplicate rows:", df.duplicated().sum())