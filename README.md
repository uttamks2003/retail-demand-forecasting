## Data decisions

**Target:** daily net units sold per `StockCode`, from sales lines only.

**Excluded (non-product codes):** POST, DOT, M, m, C2, D, S, B, BANK CHARGES, ADJUST, ADJUST2, AMAZONFEE, CRUK, TEST001, TEST002, and gift_0001_* vouchers. Verified against the description column (5,911 rows, 0.55%).

**Kept:** all other codes, including PADS, SP1002, and DCGS* products, since their descriptions are real products.

**Known limitations:** intermittent daily demand, about two years of history, UK-heavy wholesale-like customers.

**Returns:** netted against sales by product and date (net units). Returns on non-product codes (9,081 units) are excluded, matching the target definition.

**Negative net days:** 7,551 product-days (1.4%) have more returns than sales, mostly returns of stock bought before the data begins or returns with no matching sale on that day. For the forecast target these are clipped at zero (Day 14). The net table is kept for reporting.

**Large lines:** bulk orders (>= 5,000 units) were checked against cancellations. Sale-and-cancel pairs net to zero; unpaired bulk orders are kept as real demand and flagged for review.
