#!/usr/bin/env python3
"""Clean SWYNEX Task 01 retail transaction records.

Usage:
    python src/clean_transactions.py input/retail-sales-raw.csv output

The original input is read only and is never modified.
"""
from pathlib import Path
import argparse
import pandas as pd
import numpy as np

REQUIRED_COLUMNS = {
    "order_id", "date", "region", "category",
    "quantity", "unit_price", "unit_cost", "returned"
}

def validate_input(path: Path) -> pd.DataFrame:
    if not path.exists():
        raise FileNotFoundError(f"Input file not found: {path}")
    if path.stat().st_size == 0:
        raise ValueError(f"Input file is empty: {path}")
    frame = pd.read_csv(path)
    missing = REQUIRED_COLUMNS - set(frame.columns)
    if missing:
        raise ValueError(f"Input is missing required columns: {sorted(missing)}")
    if (pd.to_numeric(frame["quantity"], errors="coerce") < 0).any():
        raise ValueError("Constraint violation: quantity cannot be negative.")
    return frame

def process(input_path: Path, output_dir: Path) -> None:
    df = validate_input(input_path)
    output_dir.mkdir(parents=True, exist_ok=True)
    duplicate_mask = df.duplicated(keep="first")
    dedup = df.loc[~duplicate_mask].copy()
    dedup["parsed_date"] = pd.to_datetime(
        dedup["date"], format="%Y-%m-%d", errors="coerce"
    )
    dedup["category"] = dedup["category"].astype("string").str.strip().str.title()

    reasons = []
    for _, row in dedup.iterrows():
        flags = []
        if pd.isna(row["parsed_date"]):
            flags.append("invalid_date")
        if pd.isna(row["unit_price"]):
            flags.append("missing_unit_price")
        reasons.append(";".join(flags))
    dedup["quarantine_reason"] = reasons

    quarantined = dedup[dedup["quarantine_reason"].ne("")].copy()
    clean = dedup[dedup["quarantine_reason"].eq("")].copy()
    clean["date"] = clean["parsed_date"].dt.strftime("%Y-%m-%d")
    clean["sales_amount"] = np.where(
        clean["returned"].eq(0),
        clean["quantity"] * clean["unit_price"],
        0.0
    )
    clean = clean.drop(columns=["parsed_date", "quarantine_reason"])
    quarantined["date_parsed"] = quarantined["parsed_date"].dt.strftime("%Y-%m-%d")
    quarantined = quarantined.drop(columns=["parsed_date"])

    clean.to_csv(output_dir / "clean-transactions.csv", index=False)
    quarantined.to_csv(output_dir / "quarantined-rows.csv", index=False)

    metrics = [
        ("input_rows", len(df), "Rows read from source"),
        ("exact_duplicate_rows_removed", int(duplicate_mask.sum()), "First copy retained"),
        ("rows_after_exact_deduplication", len(dedup), "After exact duplicate removal"),
        ("invalid_date_rows", int(dedup["parsed_date"].isna().sum()), "Strict YYYY-MM-DD parsing"),
        ("missing_unit_price_rows", int(dedup["unit_price"].isna().sum()), "Null unit_price"),
        ("quarantined_rows", len(quarantined), "Invalid date and/or missing price"),
        ("accepted_clean_rows", len(clean), "Rows in clean CSV"),
    ]
    pd.DataFrame(metrics, columns=["metric", "value", "details"]).to_csv(
        output_dir / "quality-log.csv", index=False
    )

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("input_csv", type=Path)
    parser.add_argument("output_dir", type=Path)
    args = parser.parse_args()
    process(args.input_csv, args.output_dir)
