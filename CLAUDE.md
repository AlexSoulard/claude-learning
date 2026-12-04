# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Context

A learning repository. The user is a beginner in Python: keep code simple and use the standard library only, with step-by-step comments.

- **Explain every change in beginner terms:** say what changed, why, and what it means for the output. Avoid jargon, or define it briefly when it's needed.
- **Use only fictitious data.** Never use real projects, companies, people, addresses or prices in sample files, examples or tests.

The environment is Windows with PowerShell. Give run instructions as PowerShell commands.

## Commands

```powershell
python bid_summary.py bid_schedule.csv summary.md   # both args optional; these are the defaults
```

```powershell
python -m unittest -v                                                         # all tests
python -m unittest test_bid_summary.TestBidSummary.test_grand_total -v        # one test
```

There are no dependencies, build step or linter. `bid_summary.py` is a top-level script with no functions. So `test_bid_summary.py` runs it as a subprocess on a small fictitious CSV in a temp folder and checks for exact lines in the Markdown. If you change the Markdown format, update those expected lines too. The test numbers are chosen to be easy to check by hand. Keep them that way, and keep the hand calculation in the comment.

## bid_summary.py

This script reads a CSV bid schedule and writes a Markdown summary.

- **Input:** `bid_schedule.csv` (fictitious sample data). The header must be exactly `item,section,description,unit,quantity,unit_price`. Numbers are plain, with no `$` and no thousands separators.
- **Output:** `summary.md`, a generated file. It has a "Generated on YYYY-MM-DD" line under the title, then a "Totals by Section" table (with item count, % of bid and grand total), then a "Line Items" table.
- **Validation:** rows with a blank required column, or a non-numeric `quantity`/`unit_price` (including `nan`/`inf`), are skipped. They are listed with their file line number and reason under "Rejected Rows" at the end of `summary.md`, and printed on screen. The summary is still written from the valid rows.
- **Money:** amounts use `float`, rounded to 2 decimals at each step. Each line amount is `round(qty * price, 2)`, and section totals and the grand total are re-rounded after each addition. Keep this rounding behavior if you change the calculation code.
- Sections appear in the order they first occur in the CSV, because dict insertion order is preserved.
