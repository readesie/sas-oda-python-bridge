"""
05_powerbi_ready/reshape_for_powerbi.py

PURPOSE : Take SAS exports (from prepare_export.sas) and
          apply final reshaping, validation, and quality
          checks in Python before loading into Power BI.

          Also shows how to generate the same star-schema
          tables entirely in Python if you don't have a live
          SAS session.

REQUIRES: pip install pandas openpyxl
"""

import pandas as pd
from pathlib import Path

DATA_DIR = Path(__file__).parent / "sample_data"
OUT_DIR  = Path(__file__).parent / "powerbi_output"
OUT_DIR.mkdir(exist_ok=True)


# ─────────────────────────────────────────────────────────────
# 1. Load SAS exports (or generate synthetic data for demo)
# ─────────────────────────────────────────────────────────────
def load_or_generate_fact() -> pd.DataFrame:
    """Load the SAS-exported fact table, or generate a demo version."""
    sas_file = DATA_DIR / "fact_orders_powerbi.csv"
    if sas_file.exists():
        print(f"Loading from SAS export: {sas_file}")
        df = pd.read_csv(sas_file, parse_dates=["OrderDate"])
    else:
        print("[INFO] SAS export not found — generating synthetic data")
        df = _generate_synthetic_fact()
    return df


def _generate_synthetic_fact() -> pd.DataFrame:
    import numpy as np
    rng = np.random.default_rng(42)

    customers = {
        "C01": ("AcmeCorp",    "East",  "Enterprise"),
        "C02": ("BlueSky",     "West",  "SMB"),
        "C03": ("Cornerstone", "South", "Enterprise"),
        "C04": ("DigiFlow",    "North", "Startup"),
        "C05": ("EdgeTech",    "West",  "SMB"),
    }
    products = {
        "P01": ("WidgetAlpha",  "Hardware", 29.99),
        "P02": ("WidgetBeta",   "Hardware", 49.99),
        "P03": ("ServiceBasic", "Software", 12.50),
        "P04": ("ServicePro",   "Software",  8.75),
    }

    rows = []
    customer_ids = list(customers.keys())
    product_ids  = list(products.keys())
    date_range   = pd.date_range("2024-01-01", "2024-12-31", freq="W")

    for i, order_date in enumerate(date_range[:40], start=1001):
        cid = rng.choice(customer_ids)
        pid = rng.choice(product_ids)
        qty = int(rng.integers(1, 30))
        disc = rng.choice([0.0, 5.0, 10.0])
        price = products[pid][2]
        gross = round(qty * price, 2)
        net   = round(gross * (1 - disc / 100), 2)
        rows.append({
            "OrderID"        : i,
            "CustomerID"     : cid,
            "CustomerName"   : customers[cid][0],
            "Region"         : customers[cid][1],
            "Segment"        : customers[cid][2],
            "ProductID"      : pid,
            "ProductName"    : products[pid][0],
            "ProductCategory": products[pid][1],
            "OrderDate"      : order_date,
            "OrderYear"      : order_date.year,
            "OrderMonth"     : order_date.month,
            "OrderQuarter"   : order_date.quarter,
            "Quantity"       : qty,
            "UnitPrice"      : price,
            "DiscountPct"    : disc,
            "GrossRevenue"   : gross,
            "NetRevenue"     : net,
            "DiscountAmount" : round(gross - net, 2),
        })
    return pd.DataFrame(rows)


# ─────────────────────────────────────────────────────────────
# 2. Validate & clean the fact table
# ─────────────────────────────────────────────────────────────
def validate_fact(df: pd.DataFrame) -> pd.DataFrame:
    """
    Apply data quality rules Power BI requires:
    - No nulls in key columns
    - Revenue consistency check
    - Date column is datetime type
    - Numeric precision capped at 2dp
    """
    issues = []

    # Required columns
    required = ["OrderID","CustomerID","ProductID","OrderDate",
                "GrossRevenue","NetRevenue"]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    # Null checks on keys
    for col in ["OrderID","CustomerID","ProductID","OrderDate"]:
        nulls = df[col].isna().sum()
        if nulls:
            issues.append(f"  {col}: {nulls} null(s)")

    # Revenue sanity: NetRevenue should not exceed GrossRevenue
    bad_revenue = (df["NetRevenue"] > df["GrossRevenue"] + 0.01).sum()
    if bad_revenue:
        issues.append(f"  {bad_revenue} rows where NetRevenue > GrossRevenue")

    if issues:
        print("⚠  Validation issues found:")
        for issue in issues:
            print(issue)
    else:
        print(f"✓  Validation passed — {len(df)} rows, no issues")

    # Ensure date is datetime
    df["OrderDate"] = pd.to_datetime(df["OrderDate"])

    # Round money columns to 2dp
    money_cols = ["UnitPrice","GrossRevenue","NetRevenue","DiscountAmount"]
    for col in money_cols:
        if col in df.columns:
            df[col] = df[col].round(2)

    return df


# ─────────────────────────────────────────────────────────────
# 3. Build a date dimension table in Python
#    (if SAS dim_date.csv not available)
# ─────────────────────────────────────────────────────────────
def build_date_dim(start: str = "2024-01-01",
                   end:   str = "2024-12-31") -> pd.DataFrame:
    """
    Generate a date dimension table compatible with
    Power BI time intelligence functions.
    """
    dates = pd.date_range(start, end, freq="D")
    dim = pd.DataFrame({
        "DateKey"      : dates.strftime("%Y-%m-%d"),
        "Date"         : dates,
        "Year"         : dates.year,
        "Quarter"      : dates.quarter,
        "QuarterLabel" : "Q" + dates.quarter.astype(str),
        "Month"        : dates.month,
        "MonthName"    : dates.strftime("%b"),
        "MonthYear"    : dates.strftime("%b %Y"),
        "WeekNumber"   : dates.isocalendar().week.astype(int),
        "DayOfWeek"    : dates.dayofweek + 1,       # 1=Mon … 7=Sun
        "DayName"      : dates.strftime("%a"),
        "IsWeekend"    : dates.dayofweek >= 5,
        "IsMonthEnd"   : dates == dates.to_period("M").to_timestamp("M"),
    })
    return dim


# ─────────────────────────────────────────────────────────────
# 4. Export to Power BI-ready CSV files
# ─────────────────────────────────────────────────────────────
def export_for_powerbi(df_fact: pd.DataFrame,
                       df_date: pd.DataFrame) -> None:
    """Write fact and dimension tables as UTF-8 CSV files."""

    fact_path = OUT_DIR / "fact_orders.csv"
    date_path = OUT_DIR / "dim_date.csv"

    df_fact.to_csv(fact_path, index=False, encoding="utf-8-sig")
    df_date.to_csv(date_path, index=False, encoding="utf-8-sig")
    # utf-8-sig adds BOM so Excel / Power BI detects UTF-8 correctly

    print(f"\nExported:")
    print(f"  {fact_path}  ({len(df_fact)} rows)")
    print(f"  {date_path}  ({len(df_date)} rows)")
    print("\nPower BI import tip:")
    print("  Home → Get Data → Text/CSV")
    print("  Set OrderDate as Date type in Power Query")
    print("  Relate dim_date[DateKey] → fact_orders[OrderDate string]")


# ─────────────────────────────────────────────────────────────
# 5. Summary pivot — preview what Power BI will see
# ─────────────────────────────────────────────────────────────
def preview_pivots(df: pd.DataFrame) -> None:
    print("\n── Revenue by Region ──")
    region_summary = (
        df.groupby("Region")
        .agg(Orders=("OrderID","count"),
             GrossRevenue=("GrossRevenue","sum"),
             NetRevenue=("NetRevenue","sum"))
        .round(2)
        .sort_values("NetRevenue", ascending=False)
    )
    print(region_summary.to_string())

    print("\n── Revenue by Product Category + Quarter ──")
    cat_qtr = (
        df.groupby(["ProductCategory","OrderQuarter"])
        ["NetRevenue"]
        .sum()
        .round(2)
        .unstack("OrderQuarter")
        .fillna(0)
    )
    print(cat_qtr.to_string())


# ─────────────────────────────────────────────────────────────
# Main
# ─────────────────────────────────────────────────────────────
if __name__ == "__main__":
    df_fact = load_or_generate_fact()
    df_fact = validate_fact(df_fact)

    df_date = build_date_dim()

    export_for_powerbi(df_fact, df_date)
    preview_pivots(df_fact)
