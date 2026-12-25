# DecodeLabs — Data Analytics Project 1
## Data Cleaning & Preparation

**Intern:** Banothu Abhilash  
**Domain:** Data Analytics  
**Tooling:** Python, pandas, NumPy, Matplotlib

### Objective
Transform a deliberately messy retail-orders dataset into a consistent, analysis-ready dataset. The source PDF requires missing-value handling, duplicate removal, standardization of dates/numbers/text, a documented change log, and proof of zero duplicate IDs and zero incorrectly formatted dates.

### Dataset note
The included `data/raw_orders.csv` is a **synthetic practice dataset created for this project**, because the task PDF specifies cleaning requirements but does not provide a downloadable source dataset. It contains mixed date formats, city aliases, whitespace/case inconsistencies, numeric values stored as text, missing values, exact duplicate rows, and repeated order IDs. No real customer data is used.

### Run
```bash
pip install -r requirements.txt
python src/clean_data.py
```

### Cleaning decisions
1. Trim whitespace and standardize text casing.
2. Normalize city aliases: Bangalore/BLR → Bengaluru; BOM → Mumbai; Pondicherry/PY → Puducherry.
3. Parse mixed dates and output ISO `YYYY-MM-DD`.
4. Convert quantity, age and price to numeric types; price rounded to 2 decimals.
5. Impute missing numeric values with the median and categorical City/Status with the mode.
6. Drop records missing critical fields (Order_ID, Customer, Order_Date, Product, Unit_Price), because inventing transaction identity or purchase facts would be unsafe.
7. Enforce one row per Order_ID, retaining the first occurrence deterministically.
8. Validate final missing cells, duplicate IDs and dates.

### Outputs
- `outputs/cleaned_orders.csv` — cleaned dataset
- `outputs/change_log.csv` — change register with impact and status
- `outputs/quality_audit.json` — machine-readable quality gate
- `outputs/row_reconciliation.png` — before/after row counts
- `outputs/city_distribution.png` — cleaned city distribution
- `report.pdf` — project report and validation evidence

### Quality gate
The final audit must show `duplicate_order_ids_final = 0`, `incorrect_or_unparseable_dates_final = 0`, and `validation_passed = true`. Results are recorded in `outputs/quality_audit.json`.
