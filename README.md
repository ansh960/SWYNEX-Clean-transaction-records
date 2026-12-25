# SWYNEX Task 01 — Clean Transaction Records

## Project context
This is a simulated retail profitability practice project using fictional/synthetic data. It is not a real client engagement.

## Deliverables
- `output/clean-transactions.csv` — accepted, cleaned transactions.
- `output/quarantined-rows.csv` — deduplicated rows excluded because of invalid dates and/or missing unit prices, with a reason.
- `output/quality-log.csv` — row counts and data-quality metrics.
- `evidence/validation-template-completed.csv` — the supplied validation template, completed.
- `evidence/validation-results.txt` — expected/observed outcomes and evidence.
- `evidence/duplicate-order-id-audit.csv` — rows belonging to repeated order IDs.
- `src/clean_transactions.py` — reproducible cleaning script.
- `input/` — unchanged source CSV and supplied data dictionary.

## Tools
Python 3, pandas, and NumPy.

## Cleaning workflow
1. Read the source CSV without modifying it.
2. Check required columns and reject a missing/empty input.
3. Remove exact duplicate rows, keeping the first occurrence.
4. Inspect repeated `order_id` values. In this supplied dataset, repeated IDs correspond to exact duplicate rows; no distinct transaction sharing an ID was observed.
5. Parse dates strictly using `YYYY-MM-DD`.
6. Trim category whitespace and standardize category labels to title case.
7. Quarantine rows with an invalid date and/or missing `unit_price`; preserve the reason in `quarantined-rows.csv`.
8. For accepted rows, calculate `sales_amount = quantity × unit_price` for non-returned transactions. Returned transactions are retained and assigned `sales_amount = 0`.
9. Write the clean CSV and quality log.

## Reconciliation
- Source rows: 525
- Exact duplicate rows removed: 25
- Rows remaining after exact deduplication: 500
- Quarantined rows: 17
- Accepted clean rows: 483

Check: 525 = 25 + 17 + 483.

## Assumptions and limitations
- Exact duplicate means every source field matches; only later exact copies are removed.
- Matching `order_id` alone is not used to delete a row. Distinct records must not be discarded just because their amounts match.
- A date is valid only if it parses using the stated ISO-like `YYYY-MM-DD` format.
- Missing `unit_price` is not imputed; affected rows are quarantined.
- `sales_amount` is a derived field, not a verified accounting revenue figure. Returned rows are assigned zero for this exercise.
- The brief asks for transaction cleaning; it does not specify currency, tax, discount, or return-refund treatment.
- The supplied data dictionary is an XLSX workbook, although the guide mentions `data-dictionary.csv`.

## Reproduce
From this project folder, run:

```bash
python -m pip install pandas numpy
python src/clean_transactions.py input/retail-sales-raw.csv output
```

The script writes `clean-transactions.csv`, `quarantined-rows.csv`, and `quality-log.csv` into the output folder.

## Validation
See `evidence/validation-results.txt` and `evidence/validation-template-completed.csv` for three executed validation cases. The constraint-violation test uses a clearly labeled synthetic row and does not alter the supplied raw file.
