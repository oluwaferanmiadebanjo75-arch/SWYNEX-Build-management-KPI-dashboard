#!/usr/bin/env python3
"""Builds dashboard-validation.xlsx from SWYNEX's dashboard-validation-template.xlsx.
expected_* = sums of the Task 2 table (live formulas over the Task2_Reference tab); actual_* = values the dashboard displayed
for each filter (captured by run_validation.py into filter_results.csv); difference and status are formulas."""
import csv
from copy import copy
import openpyxl
from openpyxl.styles import Font, Alignment
wb = openpyxl.load_workbook("dashboard-validation-template.xlsx"); ws = wb["Template"]; ws.title = "Dashboard_Validation"
res = list(csv.DictReader(open("filter_results.csv", newline="")))
t2 = list(csv.DictReader(open("analysis_by_month_region_category.csv", newline="")))
body, blue = Font(name="Carlito"), Font(name="Carlito", color="0000FF")
for c in range(6, 12):
    h = ws.cell(row=3, column=c); h._style = copy(ws["E3"]._style)
for c, t in zip(range(6, 12), ["expected_gross_profit", "actual_gross_profit", "difference", "status", "criteria_month", "criteria_region"]): ws.cell(row=3, column=c, value=t)
ws.unmerge_cells("A1:E1"); ws.merge_cells("A1:K1")
for c in range(6, 12): ws.cell(row=1, column=c)._style = copy(ws["A1"]._style)
for r in range(4, 6):
    for c in range(1, 6): ws.cell(row=r, column=c).value = None
ref = wb.create_sheet("Task2_Reference")
ref.merge_cells("A1:E1"); ref["A1"] = "TASK 2 REFERENCE (analysis_by_month_region_category.csv)"; ref["A1"]._style = copy(ws["A1"]._style)
for j, h in enumerate(["month", "region", "category", "net_sales", "gross_profit"], 1):
    ref.cell(row=3, column=j, value=h)._style = copy(ws["B3"]._style)
for i, r in enumerate(t2, 4):
    for j, k in enumerate(["month", "region", "category"], 1): ref.cell(row=i, column=j, value=r[k]).font = blue
    ref.cell(row=i, column=4, value=float(r["net_sales"])).font = blue; ref.cell(row=i, column=5, value=float(r["gross_profit"])).font = blue
    ref.cell(row=i, column=4).number_format = ref.cell(row=i, column=5).number_format = "#,##0.00"
last = 3 + len(t2)
for col, w in zip("ABCDE", [12, 12, 14, 14, 14]): ref.column_dimensions[col].width = w
for i, r in enumerate(res, 4):
    f = r["filter"]; m, rg = ("*", "*")
    if " | " in f: m, rg = f.split(" | ")
    elif f != "All": m, rg = (f, "*") if f.startswith("2026") else ("*", f)
    ws.cell(row=i, column=1, value=f).font = body
    ws.cell(row=i, column=10, value=m).font = blue; ws.cell(row=i, column=11, value=rg).font = blue
    crit = f"Task2_Reference!$A$4:$A${last},$J{i},Task2_Reference!$B$4:$B${last},$K{i}"
    ws.cell(row=i, column=2, value=f"=SUMIFS(Task2_Reference!$D$4:$D${last},{crit})")
    ws.cell(row=i, column=3, value=float(r["actual_net_sales"])).font = blue
    ws.cell(row=i, column=4, value=f"=C{i}-B{i}"); ws.cell(row=i, column=5, value=f'=IF(ABS(D{i})<0.005,"PASS","FAIL")')
    ws.cell(row=i, column=6, value=f"=SUMIFS(Task2_Reference!$E$4:$E${last},{crit})")
    ws.cell(row=i, column=7, value=float(r["actual_gross_profit"])).font = blue
    ws.cell(row=i, column=8, value=f"=G{i}-F{i}"); ws.cell(row=i, column=9, value=f'=IF(ABS(H{i})<0.005,"PASS","FAIL")')
    for c in (2, 4, 5, 6, 8, 9): ws.cell(row=i, column=c).font = body
    for c in (2, 3, 4, 6, 7, 8): ws.cell(row=i, column=c).number_format = "#,##0.00"
    for c in (5, 9): ws.cell(row=i, column=c).alignment = Alignment(horizontal="center")
end = 3 + len(res)
ws.cell(row=end + 2, column=1, value="Filters passing").font = Font(name="Carlito", bold=True)
ws.cell(row=end + 2, column=2, value=f'=COUNTIF(E4:E{end},"PASS")&" of "&COUNTA(A4:A{end})&" (net sales); "&COUNTIF(I4:I{end},"PASS")&" of "&COUNTA(A4:A{end})&" (gross profit)"').font = Font(name="Carlito", bold=True)
ws.cell(row=end + 3, column=1, value="Blue = values typed in or captured from the running dashboard / Task 2. Black = formulas.").font = Font(name="Carlito", italic=True)
for col, w in zip("ABCDEFGHIJK", [20, 20, 18, 14, 12, 22, 20, 14, 12, 16, 16]): ws.column_dimensions[col].width = w
ws.freeze_panes = "A4"; wb.save("dashboard-validation.xlsx"); print("saved", len(res), "filters")
