#!/usr/bin/env python3
"""Validation for the SWYNEX Task 3 dashboard. Drives the REAL dashboard.html in headless Chromium (Playwright),
reads what the page displays, and compares it with independent expectations:
  * Task 2 published table (analysis_by_month_region_category.csv) for net sales, gross profit and margin
  * pandas on retail-sales-clean.csv for return rates
  * hand-calculated answers for the synthetic files (synthetic_*.csv, SYNTHETIC, created for these tests)
Writes validation-log.csv (SWYNEX template columns), filter_results.csv (one row per filter) and prints a log.
Run: python run_validation.py   (needs: pip install playwright pandas, and a Chromium install)"""
import csv, re, sys, tempfile
from pathlib import Path
import pandas as pd
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
URL = (ROOT / "dashboard.html").as_uri()
HDR = "order_id,date,region,category,quantity,unit_price,unit_cost,returned"
results = []

# ---------------- synthetic inputs
(ROOT / "synthetic_constraint_violations.csv").write_text("\n".join([HDR,
    "V1,2026-01-05,North,Home,2,80,50,0", "V2,2026-01-05,North,Home,2,80,50,2", "V3,2026-01-05,North,Home,-3,80,50,0",
    "V4,2026-02-30,North,Home,2,80,50,0", "V5,2026-01-05,North,Home,2,80,abc,0", "V6,2026-01-05,,Home,2,80,50,0",
    "V7,2026-01-05,North,Home,2.5,80,50,0", "V8,2026-01-05,North,Home,2,,50,0"]) + "\n")
(ROOT / "synthetic_handcalc.csv").write_text("\n".join([HDR,
    "H1,2026-01-05,North,Home,2,100,60,0", "H2,2026-01-06,North,Home,1,100,60,1",
    "H3,2026-01-07,North,Home,3,50,30,0", "H4,2026-01-08,South,Office,1,200,150,1"]) + "\n")
(ROOT / "synthetic_nodata_combo.csv").write_text("\n".join([HDR,
    "N1,2026-01-05,North,Home,2,80,50,0", "S1,2026-02-06,South,Office,1,200,150,0"]) + "\n")
(ROOT / "synthetic_empty_header_only.csv").write_text(HDR + "\n")
(ROOT / "synthetic_missing_columns.csv").write_text("order_id,date,region\nX1,2026-01-05,North\n")

# ---------------- independent expectations
t2 = pd.read_csv(ROOT / "analysis_by_month_region_category.csv")
cl = pd.read_csv(ROOT / "retail-sales-clean.csv"); cl["month"] = cl["date"].str[:7]
def mask(df, m, r):
    t = pd.Series(True, index=df.index)
    return (df.month == m if m != "All" else t) & (df.region == r if r != "All" else t)
def expect(m, r):
    g, s = t2[mask(t2, m, r)], cl[mask(cl, m, r)]
    ns, gp = round(float(g.net_sales.sum()), 2), round(float(g.gross_profit.sum()), 2)
    return dict(ns=ns, gp=gp, mg=(gp / ns if ns else None), rr=float(s.returned.mean()), n=len(s))
num = lambda s: None if s in ("-", "N/A") else float(s.replace(",", "").replace("%", ""))

with sync_playwright() as p:
    br = p.chromium.launch(); pg = br.new_page(viewport={"width": 1100, "height": 900})
    errors = []; pg.on("pageerror", lambda e: errors.append(str(e)))
    fresh = lambda: (pg.goto(URL), pg.wait_for_selector("#cards .card"))
    pick = lambda k, v: (pg.click(f'button.chip[data-k="{k}"][data-v="{v}"]'))
    cards = lambda: pg.eval_on_selector_all("#cards .card b", "e=>e.map(x=>x.textContent)")
    recs = lambda: pg.eval_on_selector_all("#rec td:last-child", "e=>e.map(x=>x.textContent)")
    def load(path):
        pg.set_input_files("#file", str(path)); pg.wait_for_function("document.querySelector('#note').textContent!==''")
        return pg.inner_text("#note")
    def rec(tid, case, exp, obs, ok, ev): results.append([tid, case, exp, obs, "PASS" if ok else "FAIL", ev]); print(f"{tid} [{'PASS' if ok else 'FAIL'}] {case}\n  expected: {exp}\n  observed: {obs}\n")

    # T01 normal input: every filter combination vs Task 2 / pandas
    fresh(); months = ["2026-0%d" % i for i in range(1, 6)]; regions = ["East", "North", "South", "West"]
    combos = [("All", "All")] + [("All", r) for r in regions] + [(m, "All") for m in months] + [(m, r) for m in months for r in regions]
    rows, bad, statuses = [], [], []
    for m, r in combos:
        pick("m", m); pick("r", r); c = cards(); e = expect(m, r)
        ons, ogp, omg, orr = num(c[0]), num(c[1]), num(c[2]), num(c[3])
        okk = (abs(ons - e["ns"]) < .005 and abs(ogp - e["gp"]) < .005 and abs(omg - round(e["mg"] * 100, 1)) < .051 and abs(orr - round(e["rr"] * 100, 1)) < .051)
        label = "All" if (m, r) == ("All", "All") else (r if m == "All" else (m if r == "All" else f"{m} | {r}"))
        rows.append([label, e["ns"], ons, e["gp"], ogp, f"{e['mg']*100:.1f}%", c[2], f"{e['rr']*100:.1f}%", c[3], "PASS" if okk else "FAIL"])
        if not okk: bad.append(label)
        statuses += recs()
    with open(ROOT / "filter_results.csv", "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(["filter", "expected_net_sales", "actual_net_sales", "expected_gross_profit", "actual_gross_profit", "expected_margin", "actual_margin", "expected_return_rate", "actual_return_rate", "status"]); w.writerows(rows)
    allr = rows[0]
    rec("T01", "Normal input: 30 filter combinations vs Task 2", "All 30 filters (All, 4 regions, 5 months, 20 month x region) show net sales, gross profit and margin equal to the Task 2 table and return rate equal to a pandas calculation; All = 699,180.00 net sales",
        f"{len(rows) - len(bad)} of {len(rows)} filters match; All shows net sales {allr[2]:,.2f}, gross profit {allr[4]:,.2f}, margin {allr[6]}, return rate {allr[8]}; mismatches: {bad or 'none'}; page errors: {errors or 'none'}",
        not bad and not errors and allr[2] == 699180.0, "filter_results.csv, dashboard-validation.xlsx, test_output.txt")

    # T02 missing or empty input
    fresh(); before = cards()[0]
    n1 = load(ROOT / "synthetic_missing_columns.csv"); kept = cards()[0]
    z = Path(tempfile.mkdtemp()) / "zero.csv"; z.write_text(""); n2 = load(z); kept2 = cards()[0]
    pg.goto(URL); pg.wait_for_selector("#cards .card"); n3 = load(ROOT / "synthetic_empty_header_only.csv")
    empty_vis = not pg.eval_on_selector("#empty", "e=>e.hidden"); c3 = cards()
    ok = ("missing column" in n1 and kept == before and "empty" in n2 and kept2 == before and empty_vis and c3[0] == "-" and "0 rows used" in n3)
    rec("T02", "Missing or empty input", "Missing-columns file and zero-byte file: clear error shown, previous data kept (net sales unchanged); header-only file: 0 rows used and the no-data state with '-' in the cards",
        f"Missing columns: '{n1}' (net sales still {kept}); zero-byte: '{n2}' (still {kept2}); header-only: '{n3}', no-data state visible={empty_vis}, net sales card '{c3[0]}'", ok,
        "synthetic_missing_columns.csv, synthetic_empty_header_only.csv (SYNTHETIC), test_output.txt")

    # T03 constraint violation
    pg.goto(URL); pg.wait_for_selector("#cards .card"); n = load(ROOT / "synthetic_constraint_violations.csv"); c = cards()
    rec("T03", "Constraint violation", "Only V1 used (net sales 160.00); 7 rows (returned=2, quantity -3, impossible date, non-numeric cost, blank region, quantity 2.5, blank price) excluded and reported",
        f"Note: '{n}'; net sales {c[0]}, gross profit {c[1]}", "1 rows used, 7 excluded" in n and c[0] == "160.00" and c[1] == "60.00", "synthetic_constraint_violations.csv (SYNTHETIC), test_output.txt")

    # T04 manually calculated subset
    pg.goto(URL); pg.wait_for_selector("#cards .card"); load(ROOT / "synthetic_handcalc.csv")
    got = {}
    for r in ["All", "North", "South"]:
        pick("r", r); got[r] = cards()
    want = {"All": ["350.00", "140.00", "40.0%", "50.0%"], "North": ["350.00", "140.00", "40.0%", "33.3%"], "South": ["0.00", "0.00", "N/A", "100.0%"]}
    rec("T04", "Manually calculated subset", "Hand-worked: North = 200 + 150 = 350 net sales, cost 210, profit 140, margin 40.0%, return rate 1/3 = 33.3%. South (one returned order) = 0 net sales, margin N/A, return rate 100.0%. All: 350, 140, 40.0%, 2/4 = 50.0%",
        "; ".join(f"{k}: {' / '.join(v)}" for k, v in got.items()), got == want, "synthetic_handcalc.csv (SYNTHETIC), working shown in README, test_output.txt")

    # T05 no-data state caused by filters
    pg.goto(URL); pg.wait_for_selector("#cards .card"); load(ROOT / "synthetic_nodata_combo.csv"); pick("m", "2026-01"); pick("r", "South")
    shown = not pg.eval_on_selector("#empty", "e=>e.hidden"); cc = cards()[0]; charts_hidden = pg.eval_on_selector_all(".viz", "e=>e.every(x=>x.hidden)")
    pg.click("#reset"); back = cards()[0]; hidden_again = pg.eval_on_selector("#empty", "e=>e.hidden")
    rec("T05", "No-data state", "January + South has no rows in this file: 'No data' message shown, cards show '-', charts hidden; Reset filters restores net sales 360.00",
        f"No-data message visible={shown}; net sales card '{cc}'; charts hidden={charts_hidden}; after Reset: net sales {back}, message hidden={hidden_again}", shown and cc == "-" and charts_hidden and back == "360.00" and hidden_again, "synthetic_nodata_combo.csv (SYNTHETIC), test_output.txt")

    # T06 reset filters on the built-in data
    pg.goto(URL); pg.wait_for_selector("#cards .card"); pick("m", "2026-03"); pick("r", "South"); mid = cards()[0]; pg.click("#reset")
    on = pg.eval_on_selector_all("button.chip.on", "e=>e.map(x=>x.dataset.k+':'+x.dataset.v)"); after = cards()[0]
    e = expect("2026-03", "South")
    rec("T06", "Reset filters", f"March + South shows {e['ns']:,.2f}; Reset returns both filters to All and net sales to 699,180.00",
        f"March + South: {mid}; after Reset the active chips are {sorted(on)} and net sales is {after}", mid == f"{e['ns']:,.2f}" and sorted(on) == ["m:All", "r:All"] and after == "699,180.00", "test_output.txt")

    # T07 reconciliation panel
    flat = [s for s in statuses]
    rec("T07", "Reconciliation panel", "Across all 30 filters the on-page Task 2 reconciliation never shows CHECK; net sales, gross profit and margin read OK every time; return rate reads OK where Task 2 publishes it (All, each month, each region)",
        f"{len(flat)} status cells read: OK={flat.count('OK')}, see tests={flat.count('see tests')}, CHECK={flat.count('CHECK')}", flat.count("CHECK") == 0 and flat.count("OK") == 30 * 3 + 10 and flat.count("see tests") == 20, "dashboard.html (Reconciliation section), test_output.txt")
    # T08 chart labels and highlight
    pg.goto(URL); pg.wait_for_selector("#cards .card"); pick("r", "South")
    cats = pg.eval_on_selector_all("#cat .br span", "e=>e.map(x=>x.textContent)"); regs = pg.eval_on_selector_all("#reg .br span", "e=>e.map(x=>x.textContent)")
    hi = pg.eval_on_selector_all("#reg .br.on span", "e=>e.map(x=>x.textContent)")
    rec("T08", "Chart labels and highlighting", "Category chart lists Accessories, Electronics, Home, Office; regional chart lists East, North, South, West and highlights the selected region (South)",
        f"Category labels {cats}; region labels {regs}; highlighted {hi}", cats == ["Accessories", "Electronics", "Home", "Office"] and regs == ["East", "North", "South", "West"] and hi == ["South"], "dashboard.html (charts), test_output.txt")
    br.close()

with open(ROOT / "validation-log.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh); w.writerow(["test_id", "test_case", "expected", "observed", "pass_fail", "evidence"]); w.writerows(results)
failed = [r[0] for r in results if r[4] != "PASS"]
print("SUMMARY:", f"{len(results) - len(failed)}/{len(results)} passed", f"FAILED: {failed}" if failed else "")
sys.exit(1 if failed else 0)
