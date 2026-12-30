## Data decisions

**Target:** daily net units sold per `StockCode`, from sales lines only.

**Excluded (non-product codes):** POST, DOT, M, m, C2, D, S, B, BANK CHARGES, ADJUST, ADJUST2, AMAZONFEE, CRUK, TEST001, TEST002, and gift_0001_* vouchers. Verified against the description column (5,911 rows, 0.55%).

**Kept:** all other codes, including PADS, SP1002, and DCGS* products, since their descriptions are real products.

**Known limitations:** intermittent daily demand, about two years of history, UK-heavy wholesale-like customers.
