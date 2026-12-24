#!/usr/bin/env python3
"""Builds dashboard.html: injects the Task 1 clean rows and the Task 2 reference tables into dashboard.template.html."""
import csv, json
rows = [[r["date"], r["region"], r["category"], int(r["quantity"]), float(r["unit_price"]), float(r["unit_cost"]), int(r["returned"])]
        for r in csv.DictReader(open("retail-sales-clean.csv", newline=""))]
t2 = [[r["month"], r["region"], r["category"], float(r["net_sales"]), float(r["gross_profit"])]
      for r in csv.DictReader(open("analysis_by_month_region_category.csv", newline=""))]
dim = list(csv.DictReader(open("kpi_by_dimension.csv", newline="")))
kp = {r["metric"]: r["value"] for r in csv.DictReader(open("kpi_summary.csv", newline=""))}
rr = {"all": float(kp["return_rate"]), "m": {r["value"]: float(r["return_rate"]) for r in dim if r["dimension"] == "month"},
      "r": {r["value"]: float(r["return_rate"]) for r in dim if r["dimension"] == "region"}}
data = json.dumps({"rows": rows, "t2": t2, "rr": rr}, separators=(",", ":"))
open("dashboard.html", "w").write(open("dashboard.template.html").read().replace("/*DATA*/", data))
print("dashboard.html written:", len(rows), "rows,", len(t2), "Task 2 groups")
