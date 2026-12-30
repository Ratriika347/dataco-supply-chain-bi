# DataCo Supply Chain BI: ETL, Data Warehouse & Tableau Dashboard

Capstone project (group 23, CAMP Batch 4, Celerates, June 2026). It builds a business intelligence platform on 180,519 order lines from the DataCo Smart Supply Chain dataset: a Pentaho ETL pipeline into a PostgreSQL star schema, and a four-page Tableau dashboard.

**Live dashboard (revised):** [Tableau Public](https://public.tableau.com/app/profile/ratri.ika/viz/Dashboard_DataCo_Kelompok23-Revisi/Dashboard1)

![Business overview](docs/images/01_business_overview.jpg)

## My role

This was a group project. My part was **checking that the pipeline produced correct data**: comparing the warehouse tables and the dashboard against the source file.

After the capstone I audited the published dashboard and found that its numbers were wrong. I traced the causes and fixed them in a separate, revised version. The group's original version is left unchanged.

## What was wrong and how I fixed it

| # | Problem | Effect | Fix |
|---|---|---|---|
| 1 | The ETL step *Replace in string* removed the decimal point from money, rate and coordinate fields (e.g. 327.75 → 32775) | Revenue shown as 271,716 B, profit margin 105.64 %, discount rate 8,221,901,203 % | [`scripts/rebuild_fact_csv.py`](scripts/rebuild_fact_csv.py) rebuilds the fact table with the same 30 columns, keys and labels, taking the numbers from the source file |
| 2 | The global filter kept the selected year **and** the previous year (needed for growth) | Every KPI and chart summed two years (2016 revenue shown as 24.64 M instead of 12.30 M) | Filter limited to the selected year; a separate *Filter Growth* (current + previous year) applied only to the 14 growth sheets |
| 3 | Seven calculated fields had logic errors | Wrong KPIs and growth arrows | Orders growth used `SUM(order_id)` → `COUNTD`; AOV growth was not divided by last year; three growth fields compared last year with last year; *Avg Item Bought* used profit per customer → quantity per order; *Late Delivery Rate* matched "Late delivery" while the data says "Late Delivery" |
| 4 | Number formats set to billions (B) to fit the inflated values | Correct values displayed as "0B" | Formats changed to millions (M) or thousands (K) |

Every KPI was checked against the source data with pandas. For 2016: revenue $12.30M, profit $1.31M, margin 10.65 %, 20,859 orders, average order value $589.86, 137,352 items sold.

<details>
<summary>Before the fix</summary>

![Before the fix](docs/images/00_before_fix.jpg)

</details>

## Dashboard

| | |
|---|---|
| ![Sales and product](docs/images/02_sales_product.jpg) | ![Customer and market](docs/images/03_customer_market.jpg) |
| ![Delivery](docs/images/04_delivery.jpg) | |

Four pages with global filters for year, segment and market: **Business Overview**, **Sales & Product Performance**, **Customer & Market Insights** and **Delivery Analysis**.

## Key findings (2015–2018 data)

- **Late delivery is the main operational problem:** 54.8 % of orders arrive late. First Class is late 95.3 % of the time and Second Class 76.7 %, against 38.1 % for Standard Class, so the premium shipping options miss their promise most often.
- **Revenue is flat:** about $12.3M a year in 2015 and 2016 and $11.8M in 2017; 2018 only covers January.
- **Concentration:** Fan Shop brings 46.5 % of revenue; Europe (29.6 %) and LATAM (27.9 %) are the largest markets.

## Pipeline

```
DataCo CSV ─► PostgreSQL (OLTP) ─► staging (metadata-driven load + load log) ─► data warehouse (star schema) ─► Tableau
```

- **Jobs:** `main_job_dataco.kjb` lists the source tables not yet in staging and calls `job_execute_data_dataco.kjb` for each one, which copies the table and writes a load log.
- **Dimensions:** `dim_customer`, `dim_date` (generated calendar), `dim_market`, `dim_orders`, `dim_product`, `dim_shipping`, built with *Dimension lookup/update*.
- **Facts:** `fact_order.ktr` looks up the surrogate keys; `Fact_Transaction_DataCo.ktr` joins the facts and dimensions into the flat table used by Tableau.

Database passwords were removed from the `.ktr`, `.kjb` and `.kdb` files; set your own connection in Spoon.

## Repository structure

```
dataco-supply-chain-bi/
├── pentaho/                                   # ETL transformations (.ktr), jobs (.kjb), connections (.kdb)
├── scripts/rebuild_fact_csv.py                # rebuilds the fact table with correct numbers
├── Dashboard_DataCo.twbx                      # revised Tableau workbook
├── docs/
│   ├── Capstone_DataCo_SupplyChain_Planning.docx   # business questions, KPIs, schema design
│   └── images/
└── README.md
```

## How to reproduce the fixed data

1. Download `DataCoSupplyChainDataset.csv` from [Kaggle](https://www.kaggle.com/datasets/shashwatwork/dataco-smart-supply-chain-for-big-data-analysis).
2. Run the script with the source file, the fact table exported by the ETL, and an output path:
   ```bash
   python scripts/rebuild_fact_csv.py DataCoSupplyChainDataset.csv Fact_Transaction_Dataco.csv Fact_Transaction_Dataco_fixed.csv
   ```
   It checks the columns and row count and prints revenue, profit, orders and margin per year for validation.
3. Open the workbook in Tableau and point the data source to the new file.

## Tools

Pentaho Data Integration, PostgreSQL, Tableau, Python (pandas).

---

Ratri Ika Sulfiani · [Portfolio](https://ratriika347.github.io) · [LinkedIn](https://linkedin.com/in/ratriika)
