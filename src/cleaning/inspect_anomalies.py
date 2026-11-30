
from openpyxl import load_workbook

FILE_PATH = "data/raw/online_retail_II.xlsx"

workbook = load_workbook(
    FILE_PATH,
    read_only=True,
    data_only=True
)

for sheet in workbook.worksheets:

    print(f"\n========== {sheet.title} ==========")

    examples = {
        "cancellations": [],
        "negative_quantity": [],
        "zero_price": [],
        "missing_customer": []
    }

    for row in sheet.iter_rows(min_row=2, values_only=True):

        invoice, stock, description, quantity, date, price, customer, country = row

        if str(invoice).strip().upper().startswith("C"):
            if len(examples["cancellations"]) < 3:
                examples["cancellations"].append(row)

        if isinstance(quantity, (int, float)) and quantity < 0:
            if len(examples["negative_quantity"]) < 3:
                examples["negative_quantity"].append(row)

        if price == 0:
            if len(examples["zero_price"]) < 3:
                examples["zero_price"].append(row)

        if customer is None:
            if len(examples["missing_customer"]) < 3:
                examples["missing_customer"].append(row)

    for category, rows in examples.items():
        print(f"\n--- {category} ---")
        for item in rows:
            print(item)

workbook.close()
