"""
Rebuild Fact_Transaction_Dataco.csv with correct numbers.

The Pentaho step "Replace in string" removed every decimal point from the
money, rate and coordinate columns (e.g. 327.75 became 32775), so the
Tableau KPIs were inflated by up to a million times. Because the number of
decimals differs per value, the damage cannot be undone with one division.

This script rebuilds the same file, same 30 columns in the same order and
the same surrogate keys and labels, with the numeric columns taken from the
original Kaggle data.

Usage (from this folder):
    python rebuild_fact_csv.py RAW_CSV OLD_FACT_CSV OUTPUT_CSV
"""
import sys

import pandas as pd

raw_path, old_path, out_path = sys.argv[1:4]

old = pd.read_csv(old_path, sep=";", dtype=str, keep_default_na=False)
raw = pd.read_csv(raw_path, encoding="latin1", keep_default_na=False,
                  dtype={"Order Id": str}, low_memory=False)
raw["Product Name"] = raw["Product Name"].str.strip()

# Order-level keys and labels from the existing fact table
orders = old.drop_duplicates("order_id").set_index("order_id")
product_key = old.drop_duplicates("product_name").set_index("product_name")["sk_product"]
date = pd.to_datetime(raw["order date (DateOrders)"], format="%m/%d/%Y %H:%M")

fact = pd.DataFrame({
    "sk_orderdate": date.dt.strftime("%Y%m%d"),
    "sk_customer": raw["Order Id"].map(orders["sk_customer"]),
    "sk_product": raw["Product Name"].map(product_key),
    "sk_market": raw["Order Id"].map(orders["sk_market"]),
    "sk_order_shipping": raw["Order Id"].map(orders["sk_order_shipping"]),
    "order_id": raw["Order Id"],
    "order_status": raw["Order Status"],
    "order_item_total": raw["Order Item Total"].round(2),
    "sales": raw["Sales"].round(2),
    "order_profit_per_order": raw["Order Profit Per Order"].round(2),
    "order_item_discount_rate": raw["Order Item Discount Rate"].round(2),
    "order_item_quantity": raw["Order Item Quantity"],
    "days_for_shipping_real": raw["Days for shipping (real)"],
    "days_for_shipment_scheduled": raw["Days for shipment (scheduled)"],
    "late_delivery_risk": raw["Late_delivery_risk"],
    "tahun_angka": date.dt.year,
    "kuartal": "Q" + date.dt.quarter.astype(str),
    "bulan": date.dt.month_name(),
    "customer_segment": raw["Customer Segment"],
    "customer_state": raw["Order Id"].map(orders["customer_state"]),
    "product_name": raw["Product Name"],
    "product_price": raw["Product Price"].round(2),
    "product_category_name": raw["Category Name"].str.strip(),
    "product_department_name": raw["Department Name"].str.strip(),
    "market": raw["Market"],
    "market_order_region": raw["Order Region"].str.title().str.rstrip(),
    "market_latitude": raw["Latitude"].round(5),
    "market_longitude": raw["Longitude"].round(5),
    "shipping_mode": raw["Shipping Mode"],
    "delivery_status": raw["Delivery Status"].str.title(),
})

# Checks: same columns, same row count, no missing keys
assert list(fact.columns) == list(old.columns), "column mismatch"
assert len(fact) == len(old), "row count mismatch"
assert fact.isna().sum().sum() == 0, "missing values after mapping"

fact.to_csv(out_path, sep=";", index=False)

# Validation table: these are the numbers the dashboard should show
y = fact.groupby("tahun_angka").agg(
    revenue=("sales", "sum"),
    profit=("order_profit_per_order", "sum"),
    orders=("order_id", "nunique"),
    quantity=("order_item_quantity", "sum"),
    avg_discount=("order_item_discount_rate", "mean"),
)
y["margin_%"] = y["profit"] / y["revenue"] * 100
y["avg_order_value"] = y["revenue"] / y["orders"]
pd.set_option("display.float_format", "{:,.2f}".format)
pd.set_option("display.width", 200)
print(f"Saved {len(fact):,} rows to {out_path}\n")
print(y)
