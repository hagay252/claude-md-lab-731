# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

Small pandas analytics project over a fake orders dataset. There are no tests, linter or build step yet.

## Commands

```bash
pip install -r requirements.txt   # pandas, matplotlib, jupyter
python pipelines/load.py          # load + clean data, print a summary (row count, completed revenue, date range)
jupyter notebook notebooks/explore.ipynb
```

To check the notebook end to end without opening Jupyter: `jupyter nbconvert --to notebook --execute notebooks/explore.ipynb --stdout > /dev/null`, run from `notebooks/`.

## Domain
- Warehouse / dialect: BigQuery Standard SQL.
- Active customer = ordered in the last 90 days.
- Revenue = price * quantity, net of refunds.
- Join orders → customers on `customer_id`, never on email.
- IMPORTANT: never query `prod.*` without a `LIMIT`; explore in `sandbox.*`.

## Architecture

- `pipelines/load.py` is the single source of truth for loading data. `load_orders()` validates the expected columns, deduplicates on `order_id`, converts the categorical columns, and adds the derived columns `revenue` (quantity × unit_price) and `month` (a Period). `completed_orders()` filters to `status == "completed"`, the only orders that count toward revenue (cancelled and returned orders are excluded). Put new cleaning or derived columns here, not in notebooks.
- `notebooks/explore.ipynb` imports the loader by appending `../pipelines` to `sys.path` relative to the **current working directory**, so it must be run from inside `notebooks/`.
- `data/orders.csv` columns: `order_id, order_date, customer_id, region, product, category, quantity, unit_price, status`. If the schema changes, update `EXPECTED_COLUMNS` in `load.py`.

## Data is not committed

`.gitignore` excludes `data/` and `*.csv`, so a fresh clone has no `orders.csv` and the loader will fail until the file is provided. The CSV is synthetic (500 orders, 2026 dates, seeded random generation); the generator script is not in the repo.
