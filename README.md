# SWYNEX Task 1: Parse Invoice CSV

## 1. Overview
This project implements a Python invoice CSV parser (`parser.py`) that reads raw invoice records from `practice-data.csv`, enforces explicit data types and domain constraints defined in `data-dictionary.csv`, calculates line-item totals, exports valid records to `parsed_output.csv`, and logs any missing or malformed records to `parser.log` without crashing.

## 2. Tools & Libraries Used
- **Language:** Python 3.15
- **Standard Libraries:** `csv`, `logging`, `datetime`, `decimal`

## 3. Original-to-Output Workflow
```text
practice-data.csv (160 raw rows)
        │
        ▼
   parser.py (Explicit type casting & rule validation)
        ├──► Valid rows ──────► parsed_output.csv (160 validated rows + calculated totals)
        └──► Malformed rows ──► parser.log (Timestamped warnings, errors & summary)
```

## 4. Setup & How to Run
1. Place `parser.py` and `practice-data.csv` in the same project directory.
2. Open a terminal in that directory and run:
   ```bash
   py parser.py
   ```
3. Inspect the generated `parsed_output.csv` and `parser.log` files.

## 5. Input Assumptions & Rules (`data-dictionary.csv`)
- **Required Columns:** `invoice_id`, `date`, `customer_code`, `quantity`, `unit_price`, `tax_rate`.
- **No Silent Replacement:** Rows with empty or missing values in any required column are rejected and logged rather than filled with default values.
- **Explicit Data Types:**
  - `invoice_id` & `customer_code`: Non-empty `str`
  - `date`: `datetime.date` parsed from `DD-MM-YYYY` (primary) or `YYYY-MM-DD` (ISO)
  - `quantity`: `int` (must be `> 0`)
  - `unit_price`: `Decimal` (must be `>= 0`)
  - `tax_rate`: `Decimal` whole percentage (must be between `0` and `100`, e.g., `18` = `18%`)

## 6. Validation Summary (`validation-template.csv`)
- **T01 (Normal Input):** Parsed all 160 rows from `practice-data.csv` cleanly (`Valid=160, Malformed=0`).
- **T02 (Missing/Empty Input):** Handled missing/empty input file gracefully by logging an `ERROR` without unhandled exceptions.
- **T03 (Constraint Violation):** Rejected a synthetic invalid row (`quantity = -5`), preserved valid processing, and logged a `WARNING` with the exact row number and reason.

## 7. Limitations
- Supports single-table CSV inputs with fixed column headers (`practice-data.csv` schema) rather than multi-sheet Excel or PDF invoices.
- Assumes all monetary values share a single uniform currency without currency conversion.
