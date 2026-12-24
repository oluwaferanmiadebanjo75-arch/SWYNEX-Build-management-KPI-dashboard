# Management KPI Dashboard

**SWYNEX Technologies | Data Analyst Internship | Task 3 of the Retail Profitability project (simulated)**

An interactive management dashboard for a simulated retail business. It has month and region filters, four KPI cards (net sales, gross profit, gross margin and return rate), a monthly trend chart, a category profitability comparison and a regional comparison. Every filtered result is reconciled on the page to the Task 2 analysis, and all 30 filter combinations were tested against Task 2 in a real browser.

> All data is **synthetic practice data** supplied by SWYNEX. It contains no real customer or student records, passwords or API keys.

(dashboard-screenshot.png)

## What it shows

| Element | Detail |
|---|---|
| Date range | Shown at the top for the whole data set and for the current selection (data covers 2026-01-01 to 2026-05-30) |
| Units and currency | Amounts are in plain currency units. The source data has no currency symbol, so none is shown. Margin and return rate are percentages |
| Filters | **Month** (All, 2026-01 to 2026-05) and **Region** (All, East, North, South, West), plus **Reset filters** |
| KPI cards | Net sales, gross profit, gross margin %, return rate (with transaction counts) |
| Monthly trend | Net sales and gross profit by month, following the region filter. The selected month is highlighted |
| Category profitability | Gross margin and net sales for each category, following both filters |
| Regional comparison | Net sales and margin for each region, following the month filter. The selected region is highlighted |
| Reconciliation | Dashboard value, Task 2 value, difference and status (OK or CHECK) for net sales, gross profit, margin and return rate |
| No-data state | A clear message replaces the cards and charts when a selection has no rows |
| Load a CSV | Loads another file with the same columns. Invalid rows are excluded and counted, missing or empty files show an error, and **Use built-in data** restores the original |

## How to use it

1. Download `dashboard.html` and open it in any modern browser (phone or computer). No install is needed and it works offline.
2. Tap a month and a region to filter. The cards, charts and reconciliation table update together.
3. Tap **Reset filters** to return to the full data.

**Optional live link:** in the repository go to **Settings, Pages**, set the source to the `main` branch and root folder, and save. The dashboard then opens at `https://oluwaferanmiadebanjo75-arch.github.io/SWYNEX-Build-management-KPI-dashboard/dashboard.html`.

## Deliverables

| Deliverable | File |
|---|---|
| Dashboard (self-contained page) | `dashboard.html` |
| Dashboard reconciliation workbook (SWYNEX template) | `dashboard-validation.xlsx` |
| Validation cases (expected, observed, evidence) | `validation-log.csv` |
| Result of every filter test | `filter_results.csv` |
| Test console log | `test_output.txt` |
| Page template and build script | `dashboard.template.html`, `build_dashboard.py` |
| Test runner (drives the real page in Chromium) | `run_validation.py` |
| Workbook builder | `build_validation_workbook.py`, `dashboard-validation-template.xlsx` |
| Original input (supplied practice data, 525 rows) | `retail-sales-raw.csv` |
| Cleaned rows from Task 1 (483 rows) | `retail-sales-clean.csv` |
| Task 2 reference tables used for reconciliation | `analysis_by_month_region_category.csv`, `kpi_by_dimension.csv`, `kpi_summary.csv` |
| Data dictionary | `data-dictionary.csv` |
| Synthetic test inputs | `synthetic_*.csv` |

## Original-to-output workflow

```
retail-sales-raw.csv (525 rows, supplied input, never modified)
   |  Task 1: remove 25 duplicates, quarantine 17 invalid rows, tidy labels
   v
retail-sales-clean.csv (483 rows)
   |  Task 2: KPI tables by month, region and category
   v
analysis_by_month_region_category.csv, kpi_by_dimension.csv, kpi_summary.csv
   |  build_dashboard.py: embeds the clean rows and the Task 2 tables in the page template
   v
dashboard.html  -->  run_validation.py (real browser tests)  -->  dashboard-validation.xlsx, validation-log.csv
```

## KPI definitions (SWYNEX reference sheet)

- **Net sales** = sum(quantity x unit_price) for valid, non-returned rows
- **Gross profit** = net sales minus sum(quantity x unit_cost) for the same rows
- **Gross margin %** = gross profit / net sales, shown as N/A when net sales is zero
- **Return rate** = returned valid transactions / all valid transactions

## Reconciliation with Task 2

On the full data the dashboard shows net sales of 699,180.00, gross profit of 244,662.88, a gross margin of 35.0% and a return rate of 8.1% (39 of 483 transactions). These equal the Task 2 headline figures.

For any filter, the page sums the Task 2 month x region x category table and compares it with the dashboard, so the status column is a live check. Task 2 published return rates for All, each month and each region only. For month and region combinations the table says "see tests", and those values are checked in the validation tests instead.

## Validation (8 cases, all passed; see `validation-log.csv`)

| ID | Case | Result |
|---|---|---|
| T01 | Normal input: all 30 filters (All, 4 regions, 5 months, 20 month x region) compared with Task 2 and a pandas calculation | PASS |
| T02 | Missing or empty input: missing columns and zero-byte file show an error and keep the data; a header-only file shows the no-data state | PASS |
| T03 | Constraint violation: 7 invalid rows excluded and counted, 1 valid row used | PASS |
| T04 | Manually calculated subset (worked below) | PASS |
| T05 | No-data state caused by a filter, then Reset filters restores the data | PASS |
| T06 | Reset filters on the built-in data | PASS |
| T07 | Reconciliation panel never shows CHECK across all 30 filters | PASS |
| T08 | Chart labels are correct and the selected region is highlighted | PASS |

The tests open the real `dashboard.html` in headless Chromium, click the filters and read the values the page displays, so they test what a user sees. `dashboard-validation.xlsx` follows SWYNEX's template (filter, expected_net_sales, actual_net_sales, difference, status). Expected values are live formulas over the Task 2 table, actual values are captured from the dashboard, and 30 of 30 filters pass for both net sales and gross profit.

**Hand-calculated example (T04).** A four-row synthetic file has North/Home orders of 2 x 100 (cost 60), 1 x 100 returned and 3 x 50 (cost 30), and one returned South/Office order. For North: net sales = 200 + 150 = 350, cost = 120 + 90 = 210, gross profit = 140, margin = 40.0%, return rate = 1/3 = 33.3%. For South: net sales = 0, margin = N/A and return rate = 100.0%. For All: 350, 140, 40.0% and 2/4 = 50.0%. The dashboard shows exactly these values.

**A bug found during review.** A screenshot check showed the category and region bars labelled with counts instead of names. It was fixed and test T08 was added so it cannot return unnoticed.

## Assumptions

- Returned orders are excluded from net sales and gross profit and counted in the return rate, following the Task 2 learning guide.
- The filters are single-choice (one month and one region at a time, or All), which covers every combination the brief asks for.
- The built-in data is fixed when `dashboard.html` is built. To refresh it, re-run `build_dashboard.py`.

## Limitations

- Month and region combinations hold few transactions, so their margins and return rates move a lot from one order.
- Return-rate reconciliation to Task 2 is limited to the figures Task 2 published (see above).
- The filters are not multi-select and the page is not a native Excel or Power BI slicer.
- Margins sit in a narrow band (33.6% to 36.2% by region), so small differences should be treated as leads to investigate.

## How to reproduce

```bash
python build_dashboard.py            # builds dashboard.html from the template and the CSV inputs (standard library only)
pip install playwright pandas openpyxl && playwright install chromium
python run_validation.py             # runs the 8 browser tests, writes validation-log.csv and filter_results.csv
python build_validation_workbook.py  # builds dashboard-validation.xlsx from the template and the test captures
```
**Live dashboard:** https://swynex-kpi-dashboard.netlify.app/

## Author

Oluwaferanmi Adebanjo, Data Analyst Intern, SWYNEX Technologies
