# Customer Segmentation & Customer Lifetime Value (CLV) Analysis

**Python · Oracle SQL · Scikit-learn**

An end-to-end analytics pipeline that segments customers using RFM
(Recency, Frequency, Monetary) analysis and K-Means clustering, then
quantifies the business impact of each segment via Customer Lifetime
Value (CLV) — turning a relational transactions table into an
actionable retention strategy.

![segments](outputs/plots/rfm_scatter.png)

## What this project does

1. **Feature engineering (Oracle SQL):** engineers recency, frequency,
   and monetary features per customer directly from a multi-table
   relational schema (`customers`, `products`, `transactions`) using
   CTEs and analytic/window functions (`ROW_NUMBER`, running `SUM() OVER`,
   `NTILE`) — see [`sql/03_rfm_features.sql`](sql/03_rfm_features.sql).
2. **Segmentation:** standardizes RFM features and applies K-Means
   clustering (with an elbow-method sweep for `k`) to group customers
   into behavioral segments — High-Value, Loyal/Regular, At-Risk, Dormant.
3. **CLV quantification:** computes a simple predictive CLV
   (`avg order value × annualized purchase frequency × expected
   lifespan`) per customer and rolls it up by segment to show where
   revenue is concentrated.
4. **Reporting:** generates cluster/CLV visualizations (Seaborn/Matplotlib)
   and a structured markdown report with retention recommendations.

## Why this matters

Raw transaction logs don't tell you *who* to retain. This pipeline
turns ~15K transaction rows into a handful of segments a business team
can act on — e.g. "At-Risk customers are 59% of the base and hold 40%
of projected CLV; a targeted reactivation campaign here has more
leverage than a blanket discount."

## Project structure

```
customer-segmentation-clv/
├── data/
│   └── generate_synthetic_data.py   # synthetic multi-table dataset generator
├── sql/
│   ├── 01_schema.sql                # Oracle DDL (customers, products, transactions)
│   ├── 02_load_data.sql             # external-table load pattern for the CSVs
│   └── 03_rfm_features.sql          # RFM feature engineering: CTEs + window functions
├── src/
│   ├── db_connection.py             # Oracle connection, with CSV demo fallback
│   ├── feature_engineering.py       # pandas mirror of the SQL RFM logic
│   ├── clustering.py                # K-Means, elbow method, segment labeling
│   ├── clv.py                       # CLV computation per customer / per segment
│   └── visualize.py                 # plots
├── outputs/                         # generated: CSVs, plots, report.md
├── main.py                          # orchestrates the full pipeline
└── requirements.txt
```

## Running it

The pipeline runs out of the box against bundled synthetic demo data —
no database required:

```bash
pip install -r requirements.txt
python data/generate_synthetic_data.py   # regenerate the demo dataset (optional, already included)
python main.py
```

Outputs land in `outputs/`: `rfm_features.csv`, `customer_segments_clv.csv`,
`clv_by_segment.csv`, `report.md`, and PNG plots in `outputs/plots/`.

### Running against a real Oracle database

1. Run `sql/01_schema.sql` and `sql/02_load_data.sql` against your Oracle
   instance (19c+).
2. Copy `.env.example` to `.env` and fill in `ORACLE_USER`, `ORACLE_PASSWORD`,
   `ORACLE_DSN`.
3. Run `python main.py` — `src/db_connection.py` detects the credentials
   and pulls live data instead of the CSV fallback.

## Sample results

On the bundled synthetic dataset (3,000 customers, ~15K transactions
over a 2-year window):

| Segment | % of Customers | % of Total CLV |
|---|---|---|
| At-Risk | 58.7% | 39.6% |
| Loyal / Regular | 13.5% | 34.1% |
| High-Value | 2.9% | 19.5% |
| Dormant | 24.9% | 6.8% |

See [`outputs/report.md`](outputs/report.md) for the full write-up and
`outputs/plots/` for the elbow curve, segment scatter plot, segment
size distribution, and CLV-by-segment chart.

## Tech stack

- **SQL:** Oracle Database (CTEs, `ROW_NUMBER`, `NTILE`, windowed `SUM`)
- **Python:** pandas, NumPy
- **ML:** scikit-learn (K-Means, StandardScaler)
- **Visualization:** Matplotlib, Seaborn

## Notes on the demo data

Since a live Oracle instance isn't available in this repo's CI/portfolio
context, `data/generate_synthetic_data.py` produces a realistic
synthetic dataset with a Pareto-distributed customer value skew (a
small share of customers driving disproportionate frequency/spend),
which is what makes the RFM segmentation and CLV concentration
meaningful rather than uniform. The Oracle SQL in `sql/` is written
against the same schema and is what the pipeline uses when real
credentials are supplied.

## License

MIT — see [LICENSE](LICENSE).
