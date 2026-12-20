# Customer Data Analysis

[Explore the dashboard](https://kamaljit69.github.io/customer-data-analysis/) · Use **Download project** on the dashboard for raw and cleaned CSVs, SQL, Python, a review queue and Matplotlib charts.

Which acquisition channels bring customers back? This portfolio study uses simulated 2025 retail purchases in India. All 1,200 customers made at least one purchase.

| Full sample | Result |
|---|---:|
| Orders | 2,730 |
| Revenue | ₹5,081,962 |
| Median annual customer spend | ₹2,748 |
| Customers ordering twice or more | 47.1% |
| High-value orders flagged | 158 |

Referral customers had a 61.6% repeat rate versus 37.5% for paid search. Channel differences were built into the simulation. Before changing a real marketing budget, compare acquisition costs and equal follow-up windows, such as 90 days from first purchase. Late-year customers have less time to return.

## Reproduce the analysis

Use Python 3.11 or newer. From the repository folder run

```sh
python -m pip install pandas numpy matplotlib
python analysis.py
```

The script uses a fixed random seed and generates all inputs locally. SQLite removes 16 duplicate customer records before joining orders. Pandas normalises city labels, preserves missing cities as Unknown and aggregates spend, order count and recency. Assertions check order uniqueness and revenue reconciliation. NumPy sets a global upper fence at Q3 + 1.5 × IQR. Review flagged orders against invoices before taking action. All remain in revenue.

The dashboard filters entire customer histories by city and acquisition channel. Its charts use the cleaned customer table. The downloadable Matplotlib figure covers the full sample. Open index.html locally to explore the web report offline.
