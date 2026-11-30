
from openpyxl import load_workbook
from pathlib import Path
import csv
from datetime import datetime

# Paths
INPUT_FILE = Path("data/raw/online_retail_II.xlsx")
PROCESSED_DIR = Path("data/processed")
REJECTED_DIR = Path("data/rejected")

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
REJECTED_DIR.mkdir(parents=True, exist_ok=True)

workbook = load_workbook(
    INPUT_FILE,
    read_only=True,
    data_only=True
)


def clean_sheet(sheet):

    sheet_name = sheet.title.replace(" ", "_").lower()

    clean_file = PROCESSED_DIR / f"{sheet_name}.csv"
    rejected_file = REJECTED_DIR / f"{sheet_name}.csv"

    rows = sheet.iter_rows(values_only=True)
    headers = next(rows)

    stats = {
        "total": 0,
        "valid": 0,
        "rejected": 0,
        "sales": 0,
        "returns": 0,
        "cancellations": 0
    }

    with open(clean_file, "w", newline="", encoding="utf-8-sig") as clean_out, \
         open(rejected_file, "w", newline="", encoding="utf-8-sig") as rejected_out:

        clean_writer = csv.writer(clean_out)
        rejected_writer = csv.writer(rejected_out)

        clean_writer.writerow(
            list(headers) + ["transaction_type", "is_return"]
        )

        rejected_writer.writerow(
            list(headers) + ["rejection_reason"]
        )

        for row in rows:

            stats["total"] += 1

            record = dict(zip(headers, row))
            reasons = []

            invoice = record["Invoice"]
            quantity = record["Quantity"]
            price = record["Price"]
            invoice_date = record["InvoiceDate"]

            # Validate invoice
            if invoice is None:
                reasons.append("missing_invoice")

            # Validate date
            if not isinstance(invoice_date, datetime):
                reasons.append("invalid_invoice_date")

            # Validate quantity
            if not isinstance(quantity, (int, float)):
                reasons.append("invalid_quantity")
            elif quantity == 0:
                reasons.append("zero_quantity")

            # Validate price
            if not isinstance(price, (int, float)):
                reasons.append("invalid_price")
            elif price <= 0:
                reasons.append("zero_or_negative_price")

            # Reject invalid rows
            if reasons:
                rejected_writer.writerow(
                    list(row) + [";".join(reasons)]
                )
                stats["rejected"] += 1
                continue

            # Identify transaction type
            is_cancellation = str(invoice).strip().upper().startswith("C")
            is_return = quantity < 0

            # Count independently
            if is_return:
                stats["returns"] += 1

            if is_cancellation:
                stats["cancellations"] += 1

            if is_cancellation:
                transaction_type = "CANCELLATION"
            elif is_return:
                transaction_type = "RETURN"
            else:
                transaction_type = "SALE"
                stats["sales"] += 1

            clean_writer.writerow(
                list(row) + [transaction_type, is_return]
            )

            stats["valid"] += 1

    print(f"\n===== {sheet.title} =====")

    for key, value in stats.items():
        print(f"{key}: {value}")

    print(
        "Check:",
        stats["valid"] + stats["rejected"] == stats["total"]
    )

    print("Processed:", clean_file)
    print("Rejected:", rejected_file)


# Process both worksheets
for sheet in workbook.worksheets:
    clean_sheet(sheet)

workbook.close()

print("\n===== ALL WORKSHEETS PROCESSED =====")
