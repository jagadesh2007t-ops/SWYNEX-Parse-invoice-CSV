import csv
import logging
from datetime import datetime
from decimal import Decimal, InvalidOperation

# Configure logging to record malformed rows and processing summary
logging.basicConfig(
    filename="parser.log",
    filemode="w",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)

EXPECTED_FIELDS = [
    "invoice_id",
    "date",
    "customer_code",
    "quantity",
    "unit_price",
    "tax_rate",
]


def parse_date(date_str):
    """Supports DD-MM-YYYY (from data-dictionary) and YYYY-MM-DD ISO formats."""
    for fmt in ("%d-%m-%Y", "%Y-%m-%d"):
        try:
            return datetime.strptime(date_str, fmt).date()
        except ValueError:
            continue
    raise ValueError(
        f"Invalid date format '{date_str}' (expected DD-MM-YYYY or YYYY-MM-DD)"
    )


def parse_invoice_csv(input_file, output_file):
    valid_rows = []
    total_rows = 0
    malformed_count = 0

    try:
        with open(input_file, mode="r", newline="", encoding="utf-8-sig") as infile:
            reader = csv.DictReader(infile)

            # Check for empty file or missing header row
            if not reader.fieldnames:
                logging.error(
                    f"Input file '{input_file}' is empty or missing headers."
                )
                print("Error: Input file is empty.")
                return

            # Verify all required columns exist
            missing_cols = [
                col for col in EXPECTED_FIELDS if col not in reader.fieldnames
            ]
            if missing_cols:
                logging.error(f"Missing required columns: {missing_cols}")
                print(f"Error: Missing columns {missing_cols}")
                return

            for row_num, row in enumerate(reader, start=2):
                total_rows += 1
                try:
                    # 1. Check for missing/blank fields (never silently replace)
                    for field in EXPECTED_FIELDS:
                        if row.get(field) is None or row[field].strip() == "":
                            raise ValueError(f"Missing value in field '{field}'")

                    # 2. Explicit type conversions matching data-dictionary.csv
                    invoice_id = str(row["invoice_id"].strip())
                    parsed_date = parse_date(row["date"].strip())
                    customer_code = str(row["customer_code"].strip())
                    quantity = int(row["quantity"].strip())
                    unit_price = Decimal(row["unit_price"].strip())
                    tax_rate = Decimal(row["tax_rate"].strip())

                    # 3. Domain & constraint checks
                    if quantity <= 0:
                        raise ValueError(f"Quantity must be > 0, got {quantity}")
                    if unit_price < 0:
                        raise ValueError(f"Unit price cannot be negative, got {unit_price}")
                    if not (Decimal("0") <= tax_rate <= Decimal("100")):
                        raise ValueError(f"Tax rate out of range (0-100), got {tax_rate}")

                    # 4. Calculate totals (tax_rate is percentage e.g., 15 -> 15%)
                    subtotal = quantity * unit_price
                    tax_amount = (subtotal * tax_rate) / Decimal("100")
                    total_amount = round(subtotal + tax_amount, 2)

                    valid_rows.append({
                        "invoice_id": invoice_id,
                        "date": parsed_date.isoformat(),
                        "customer_code": customer_code,
                        "quantity": quantity,
                        "unit_price": f"{unit_price:.2f}",
                        "tax_rate": f"{tax_rate:.2f}",
                        "subtotal": f"{subtotal:.2f}",
                        "tax_amount": f"{tax_amount:.2f}",
                        "total_amount": f"{total_amount:.2f}",
                    })

                except (ValueError, InvalidOperation) as err:
                    malformed_count += 1
                    logging.warning(f"Row {row_num} skipped | Error: {err} | Data: {row}")

        # Write valid, typed records to working output CSV
        output_fields = EXPECTED_FIELDS + ["subtotal", "tax_amount", "total_amount"]
        with open(output_file, mode="w", newline="", encoding="utf-8") as outfile:
            writer = csv.DictWriter(outfile, fieldnames=output_fields)
            writer.writeheader()
            writer.writerows(valid_rows)

        summary = (
            f"Completed '{input_file}': Total rows={total_rows}, "
            f"Valid={len(valid_rows)}, Malformed={malformed_count}"
        )
        logging.info(summary)
        print(summary)

    except FileNotFoundError:
        logging.error(f"Input file not found: '{input_file}'")
        print(f"Error: File '{input_file}' not found.")


if __name__ == "__main__":
    parse_invoice_csv("practice-data.csv", "parsed_output.csv")
