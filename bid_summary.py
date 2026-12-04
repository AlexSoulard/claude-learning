"""Read a CSV bid schedule and write a Markdown summary with totals by section.

Rows with missing or non-numeric values are skipped and listed in a
"Rejected Rows" section at the end of the summary (and printed on screen).

Usage:
    python bid_summary.py bid_schedule.csv summary.md
"""

import csv
import math
import sys
from datetime import date

# Every row must have a value in each of these columns.
REQUIRED = ["item", "section", "description", "unit", "quantity", "unit_price"]
NUMERIC = ["quantity", "unit_price"]  # these must also be numbers

# 1. Get the input and output file names from the command line (or use defaults).
input_file = sys.argv[1] if len(sys.argv) > 1 else "bid_schedule.csv"
output_file = sys.argv[2] if len(sys.argv) > 2 else "summary.md"

# 2. Read the CSV, check each row, and add up the total for each section.
section_totals = {}  # e.g. {"Site Work": 45000.0, "Concrete": ...}
section_counts = {}  # e.g. {"Site Work": 3, "Concrete": 3, ...}
rows = []      # valid rows
rejected = []  # (line number, row, list of problems) for each bad row

with open(input_file, newline="", encoding="utf-8") as f:
    # start=2 because line 1 of the file is the header row
    for line_number, row in enumerate(csv.DictReader(f), start=2):
        problems = []

        # 2a. Check that no required value is missing.
        #     (row.get(col) or "") turns a missing value (None) into "" so .strip() works.
        for col in REQUIRED:
            row[col] = (row.get(col) or "").strip()
            if row[col] == "":
                problems.append(f"missing {col}")

        # 2b. Check that quantity and unit_price are real numbers.
        for col in NUMERIC:
            if row[col] == "":
                continue  # already reported as missing
            try:
                number = float(row[col])
            except ValueError:
                problems.append(f"{col} is not a number: '{row[col]}'")
                continue
            if not math.isfinite(number):  # float() accepts "nan" and "inf"
                problems.append(f"{col} is not a number: '{row[col]}'")
                continue
            row[col] = number  # keep the converted number

        # 2c. Skip bad rows, but remember them for the report.
        if problems:
            rejected.append((line_number, row, problems))
            continue

        # 2d. Good row: calculate its amount and add it to its section.
        amount = round(row["quantity"] * row["unit_price"], 2)  # round to cents
        row["amount"] = amount
        rows.append(row)

        section = row["section"]
        section_totals[section] = round(section_totals.get(section, 0) + amount, 2)
        section_counts[section] = section_counts.get(section, 0) + 1

grand_total = round(sum(section_totals.values()), 2)

# 3. Build the Markdown text, one line at a time.
lines = ["# Bid Summary", ""]
lines += [f"Generated on {date.today().isoformat()}", ""]  # e.g. 2026-12-03

lines += ["## Totals by Section", ""]
lines += ["| Section | Items | Total | % of Bid |", "|---|---:|---:|---:|"]
for section, total in section_totals.items():
    # avoid dividing by zero if there is no valid row at all
    percent = total / grand_total * 100 if grand_total > 0 else 0.0
    count = section_counts[section]
    lines.append(f"| {section} | {count} | ${total:,.2f} | {percent:.1f}% |")
lines.append(f"| **Grand Total** | **{len(rows)}** | **${grand_total:,.2f}** | **100.0%** |")
lines.append("")

lines += ["## Line Items", ""]
lines += [
    "| Item | Section | Description | Unit | Qty | Unit Price | Amount |",
    "|---|---|---|---|---:|---:|---:|",
]
for r in rows:
    lines.append(
        f"| {r['item']} | {r['section']} | {r['description']} | {r['unit']} "
        f"| {r['quantity']:,g} | ${r['unit_price']:,.2f} | ${r['amount']:,.2f} |"
    )

# 3b. List the rejected rows (only if there are any).
if rejected:
    lines += ["", f"## Rejected Rows ({len(rejected)})", ""]
    lines += ["| Line | Item | Reason |", "|---|---|---|"]
    for line_number, row, problems in rejected:
        item = row["item"] or "(blank)"
        lines.append(f"| {line_number} | {item} | {'; '.join(problems)} |")

# 4. Write the Markdown file.
with open(output_file, "w", encoding="utf-8") as f:
    f.write("\n".join(lines) + "\n")

print(
    f"Wrote {output_file} ({len(rows)} items, {len(rejected)} rejected, "
    f"grand total ${grand_total:,.2f})"
)
for line_number, row, problems in rejected:
    print(f"  Rejected line {line_number}: {'; '.join(problems)}")
