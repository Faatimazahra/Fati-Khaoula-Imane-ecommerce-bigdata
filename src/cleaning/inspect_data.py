
from openpyxl import load_workbook
from collections import Counter
from datetime import datetime

FILE_PATH = "data/raw/online_retail_II.xlsx"

workbook = load_workbook(
    FILE_PATH,
    read_only=True,
    data_only=True
)

for sheet in workbook.worksheets:

    stats = Counter()
    total_rows = 0

    print(f"\n========== {sheet.title} ==========")

    for row in sheet.iter_rows(min_row=2, values_only=True):

        total_rows += 1

        invoice, stock_code, description, quantity, invoice_date, price, customer_id, country = row

        # Missing values
        if customer_id is None:
            stats["missing_customer_id"] += 1

        if description is None:
            stats["missing_description"] += 1

        if country is None:
            stats["missing_country"] += 1

        # Invalid dates
        if not isinstance(invoice_date, datetime):
            stats["invalid_date"] += 1

        # Invalid quantities
        if quantity is None:
            stats["missing_quantity"] += 1
        elif isinstance(quantity, (int, float)) and quantity <= 0:
            stats["quantity_zero_or_negative"] += 1

        # Invalid prices
        if price is None:
            stats["missing_price"] += 1
        elif isinstance(price, (int, float)) and price <= 0:
            stats["price_zero_or_negative"] += 1

        # Cancellation invoices
        if str(invoice).strip().upper().startswith("C"):
            stats["cancellation_invoice"] += 1

    print("Total rows:", total_rows)

    for key, value in stats.items():
        print(f"{key}: {value}")

workbook.close()
