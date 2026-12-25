"""
DecodeLabs Data Analytics Project 1
Data Cleaning & Preparation | Reproducible pandas workflow
Run from the project root: python src/clean_data.py
"""
from pathlib import Path
import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
RAW_PATH = ROOT / "data" / "raw_orders.csv"
CLEAN_PATH = ROOT / "outputs" / "cleaned_orders.csv"
LOG_PATH = ROOT / "outputs" / "change_log.csv"
AUDIT_PATH = ROOT / "outputs" / "quality_audit.json"

def clean_orders(raw: pd.DataFrame):
    df = raw.copy()
    log = []
    def record(change_id, description, impact, status="Resolved"):
        log.append({"Change_ID": change_id, "Description": description,
                    "Impact": impact, "Status": status})

    initial_rows = len(df)
    # Standardize whitespace and text casing without changing meaningful labels.
    for col in ["Order_ID", "Customer", "City", "Product", "Status"]:
        df[col] = df[col].astype("string").str.strip()
    df["Customer"] = df["Customer"].str.title()
    df["Product"] = df["Product"].str.replace(r"\s+", " ", regex=True).str.title()
    df["Status"] = df["Status"].str.title()
    record("CR001", "Trimmed whitespace and standardized text casing.",
           "Consistent, comparable text values.")

    # Normalize city aliases to one canonical vocabulary.
    city_map = {
        "Bangalore": "Bengaluru", "Blr": "Bengaluru",
        "Bom": "Mumbai", "Pondicherry": "Puducherry", "Py": "Puducherry"
    }
    df["City"] = df["City"].replace(city_map)
    record("CR002", "Mapped known city aliases to canonical city names.",
           "Reduced category fragmentation.")

    # Parse mixed date representations and serialize as ISO 8601 YYYY-MM-DD.
    parsed_dates = pd.to_datetime(df["Order_Date"], errors="coerce", dayfirst=True, format="mixed")
    invalid_date_count = int(parsed_dates.isna().sum())
    df["Order_Date"] = parsed_dates.dt.strftime("%Y-%m-%d")
    record("CR003", "Parsed mixed date formats and standardized to YYYY-MM-DD.",
           f"{invalid_date_count} unparseable dates identified; invalid dates retained as blank for review.")

    # Convert numeric columns after stripping currency symbols and separators.
    df["Quantity"] = pd.to_numeric(df["Quantity"].astype("string").str.strip(), errors="coerce")
    price_text = (df["Unit_Price"].astype("string").str.upper()
                  .str.replace("INR", "", regex=False)
                  .str.replace("$", "", regex=False)
                  .str.replace(",", "", regex=False).str.strip())
    df["Unit_Price"] = pd.to_numeric(price_text, errors="coerce").round(2)
    df["Customer_Age"] = pd.to_numeric(df["Customer_Age"], errors="coerce")
    record("CR004", "Converted quantity, unit price and age to numeric types; price rounded to 2 decimals.",
           "Numeric fields are analysis-ready.")

    # Impute missing values: median for numeric fields, mode for categorical fields.
    missing_before = int(df.isna().sum().sum())
    for col in ["Quantity", "Customer_Age"]:
        if df[col].isna().any():
            df[col] = df[col].fillna(df[col].median())
    for col in ["City", "Status"]:
        if df[col].isna().any():
            modes = df[col].mode(dropna=True)
            if len(modes):
                df[col] = df[col].fillna(modes.iloc[0])
    # Customer/Product/ID/date/price are critical fields; do not invent values.
    critical = ["Order_ID", "Customer", "Order_Date", "Product", "Unit_Price"]
    before_critical = len(df)
    df = df.dropna(subset=critical)
    removed_missing_critical = before_critical - len(df)
    record("CR005", "Imputed numeric gaps with median and categorical gaps with mode; removed rows missing critical fields.",
           f"{missing_before} missing cells examined; {removed_missing_critical} rows with missing critical values removed.")

    # Keep one row per unique transaction ID; preserve first occurrence deterministically.
    duplicate_id_count = int(df["Order_ID"].duplicated(keep="first").sum())
    df = df.drop_duplicates(subset=["Order_ID"], keep="first").copy()
    record("CR006", "Removed duplicate transaction IDs, keeping the first occurrence.",
           f"{duplicate_id_count} duplicate-ID rows removed.")

    # Enforce types and final validation.
    df["Order_Date"] = pd.to_datetime(df["Order_Date"], format="%Y-%m-%d", errors="coerce")
    df["Quantity"] = df["Quantity"].astype("int64")
    df["Customer_Age"] = df["Customer_Age"].round().astype("int64")
    df["Unit_Price"] = df["Unit_Price"].round(2)
    df = df.sort_values("Order_ID").reset_index(drop=True)
    invalid_dates_final = int(df["Order_Date"].isna().sum())
    duplicate_ids_final = int(df["Order_ID"].duplicated().sum())
    df["Order_Date"] = df["Order_Date"].dt.strftime("%Y-%m-%d")
    audit = {
        "raw_rows": int(initial_rows),
        "clean_rows": int(len(df)),
        "rows_removed": int(initial_rows-len(df)),
        "missing_cells_final": int(df.isna().sum().sum()),
        "duplicate_order_ids_final": duplicate_ids_final,
        "incorrect_or_unparseable_dates_final": invalid_dates_final,
        "date_format": "YYYY-MM-DD",
        "unit_price_decimal_places": 2,
        "unique_order_ids": int(df["Order_ID"].nunique()),
        "validation_passed": bool(df.isna().sum().sum()==0 and duplicate_ids_final==0 and invalid_dates_final==0)
    }
    return df, pd.DataFrame(log), audit

def main():
    raw = pd.read_csv(RAW_PATH, dtype={"Order_ID":"string"})
    cleaned, change_log, audit = clean_orders(raw)
    CLEAN_PATH.parent.mkdir(parents=True, exist_ok=True)
    cleaned.to_csv(CLEAN_PATH, index=False)
    change_log.to_csv(LOG_PATH, index=False)
    import json
    AUDIT_PATH.write_text(json.dumps(audit, indent=2), encoding="utf-8")
    print("Cleaning complete.")
    print(json.dumps(audit, indent=2))
    if not audit["validation_passed"]:
        raise SystemExit("Quality gate failed; inspect audit and source data.")

if __name__ == "__main__":
    main()
