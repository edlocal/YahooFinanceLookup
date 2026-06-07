#!/usr/bin/env python3
import sys
import csv
from pathlib import Path
from odf.opendocument import load
from odf.table import Table, TableRow, TableCell
from odf.text import P

# Configuration
ods_file = Path("stock_prices.ods")
csv_file = Path("stock_prices.csv")
sheet_name = "Prices"

EXPECTED_COLUMNS = ["TICKER", "PRICE", "CHANGE", "CHANGE_PERCENT"]


def find_sheet(doc, name):
    for sheet in doc.spreadsheet.getElementsByType(Table):
        if sheet.getAttribute("name") == name:
            return sheet
    return None


def make_cell(value):
    cell = TableCell()
    cell.setAttribute("valuetype", "string")

    p = P()
    p.addText(str(value))
    cell.addElement(p)

    return cell


def make_row(values):
    row = TableRow()
    for value in values:
        row.addElement(make_cell(value))
    return row


def read_csv_rows(csv_path):
    if not csv_path.exists():
        raise FileNotFoundError(f"{csv_path} not found")

    with csv_path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.reader(f)
        rows = list(reader)

    if not rows:
        return []

    # Skip CSV header row
    return rows[1:]


def csv_to_ods(csv_path, ods_path, sheet_name):
    if not ods_path.exists():
        print(f"ERROR: {ods_path} not found")
        return False

    try:
        doc = load(str(ods_path))
    except Exception as e:
        print(f"ERROR: Failed to open {ods_path}: {e}")
        return False

    sheet = find_sheet(doc, sheet_name)

    if sheet is None:
        print(f"ERROR: Sheet '{sheet_name}' not found in {ods_path}")
        return False

    try:
        csv_rows = read_csv_rows(csv_path)
    except Exception as e:
        print(f"ERROR: Failed to read {csv_path}: {e}")
        return False

    # Clear all existing rows in Prices tab
    existing_rows = sheet.getElementsByType(TableRow)
    for row in reversed(existing_rows):
        sheet.removeChild(row)

    # Write clean four-column header
    sheet.addElement(make_row(EXPECTED_COLUMNS))

    # Write all four CSV columns: ticker, price, change, change percent
    rows_written = 0

    for csv_row in csv_rows:
        if not csv_row:
            continue

        values = csv_row[:4]

        # Pad missing columns if needed so every row has four columns
        while len(values) < 4:
            values.append("")

        sheet.addElement(make_row(values))
        rows_written += 1

    try:
        doc.save(str(ods_path))
        print(f"Successfully updated {sheet_name} in {ods_path} ({rows_written} rows)")
        return True
    except Exception as e:
        print(f"ERROR: Failed to save {ods_path}: {e}")
        return False


def main():
    return csv_to_ods(csv_file, ods_file, sheet_name)


if __name__ == "__main__":
    if not main():
        sys.exit(1)"