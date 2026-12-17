#!/usr/bin/env python3
"""Audit a Tableau workbook for performance, data-model, calculation, design,
usability and maintainability issues (static analysis of the .twb XML).

Examples
  python3 audit_performance.py workbooks/Sales.twbx
  python3 audit_performance.py workbooks/Sales.twbx --format json
  python3 audit_performance.py workbooks/Sales.twbx --out reports/Sales/audit.md

Note: static analysis cannot see row counts or query times. Pair it with
profile_data.py and Tableau's Performance Recorder (Help > Settings and
Performance > Start Performance Recording) for runtime evidence.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parents[2] / "tableau-workbook-inspector" / "scripts"))
sys.path.insert(0, str(HERE.parents[2] / "tableau-calculations" / "scripts"))
import twb_utils as tu  # noqa: E402
from lint_calc import lint  # noqa: E402

CATEGORIES = ["Performance", "Data model", "Calculations", "Design", "Usability", "Maintainability"]
PENALTY = {"High": 3.0, "Medium": 1.5, "Low": 0.5, "Info": 0.0}
FILE_CLASSES = {"textscan", "excel-direct", "excel", "hyper", "dataengine", "stat-direct", "pdf"}
DEFAULT_NAME = re.compile(r"^(Sheet|Dashboard|Story|Calculation|Parameter)\s*\d*$|\(copy\)|\bcopy\b", re.I)


def audit(m: dict) -> list[dict]:
    F: list[dict] = []

    def add(cat, sev, where, finding, fix):
        F.append({"category": cat, "severity": sev, "where": where, "finding": finding, "fix": fix})

    # ---------------- data sources
    for ds in m["datasources"]:
        name = ds["caption"]
        classes = {c["class"] for c in ds["connections"]}
        ex = ds["extract"]
        r = ds["relations"]
        if not ex["enabled"] and not ds["published"]:
            if classes & FILE_CLASSES:
                add("Performance", "Low", name, "Live connection to a file source.",
                    "Create an extract (Data > Extract Data) for faster queries, especially for CSV/Excel above ~100k rows.")
            elif classes:
                add("Performance", "Medium", name, f"Live connection to {', '.join(sorted(classes))}.",
                    "If the database is slow or the data doesn't need real-time freshness, use an extract with scheduled refresh; otherwise make sure the DB has indexes on join/filter columns.")
        if r["custom_sql"]:
            add("Data model", "Medium", name, f"{len(r['custom_sql'])} Custom SQL relation(s).",
                "Custom SQL is wrapped as a subquery and blocks join culling. Prefer tables + relationships, a database view, or materialize the SQL into an extract.")
        if len(r["joins"]) >= 3:
            add("Data model", "Medium", name, f"{len(r['joins'])} physical joins.",
                "Use relationships (logical layer, 2020.2+) so Tableau only queries tables needed per sheet and avoids duplicated measures.")
        if any(j in ("full", "right") for j in r["joins"]):
            add("Data model", "Low", name, "Full/right outer join present.", "Verify it is intended; outer joins can inflate row counts and NULLs.")
        if r["unions"]:
            add("Data model", "Info", name, f"{r['unions']} union(s).", "Unions of many files are slow live; extract them.")
        unused = [f for f in ds["fields"] if f["formula"] is None and not f.get("used_in_sheets") and not f.get("used_by_calcs") and not f["hidden"]]
        if ex["enabled"] and len(unused) >= 10:
            add("Performance", "Medium", name, f"Extract includes {len(unused)} unused, visible fields.",
                "Before refreshing the extract use Data > <source> > Hide All Unused Fields, then Extract > 'Hide unused fields' to shrink it.")
        elif len(unused) >= 25:
            add("Maintainability", "Low", name, f"{len(unused)} unused visible fields.", "Hide unused fields to declutter the Data pane.")
        if ex["enabled"] and not ex.get("incremental") and not ex.get("has_filters"):
            add("Performance", "Info", name, "Full extract refresh, no extract filters.",
                "For large, append-only data consider incremental refresh and extract filters (e.g. last N years) or aggregate to visible dimensions.")

    # ---------------- calculations
    nested_lod = countd = strings = table_scoped = 0
    no_desc = []
    for ds, f in tu.iter_calcs(m):
        res = lint(f["formula"], {x["name"]: x["caption"] for x in ds["fields"]},
                   {p["caption"] for p in m["parameters"]} | {p["name"] for p in m["parameters"]})
        for lvl, msg in res:
            if lvl == "ERROR":
                add("Calculations", "High", f"{ds['caption']} › {f['caption']}", msg, "Fix the formula (see lint_calc.py).")
            if "Nested LOD" in msg:
                nested_lod += 1
            if "COUNTD" in msg:
                countd += 1
            if "string functions" in msg:
                strings += 1
            if "Table-scoped" in msg:
                table_scoped += 1
        if not f.get("used_in_sheets") and not f.get("used_by_calcs"):
            add("Maintainability", "Low", f"{ds['caption']} › {f['caption']}", "Unused calculated field.", "Delete it or move it to an 'Archive' folder.")
        if DEFAULT_NAME.search(f["caption"]):
            add("Maintainability", "Low", f"{ds['caption']} › {f['caption']}", "Default/copy-style calc name.", "Rename it to a business-friendly name.")
        if not f["description"] and "//" not in f["formula"]:
            no_desc.append(f["caption"])
    if nested_lod:
        add("Performance", "Medium", "Calculations", f"{nested_lod} calc(s) with nested LODs.", "Pre-aggregate in the data source or reduce nesting.")
    if countd:
        add("Performance", "Low", "Calculations", f"{countd} calc(s) use COUNTD.", "COUNTD is costly on big live data; extract or pre-aggregate.")
    if strings:
        add("Performance", "Medium", "Calculations", f"{strings} string-heavy calc(s).", "Move string parsing to ETL/Prep or use boolean/integer flags.")
    if table_scoped:
        add("Calculations", "Info", "Calculations", f"{table_scoped} table-scoped FIXED LOD(s).", "Remember dimension filters do not affect FIXED unless added to context.")
    if len(no_desc) >= 3:
        add("Maintainability", "Low", "Calculations", f"{len(no_desc)} calcs have no comment/description (e.g. {', '.join(no_desc[:4])}).",
            "Add // comments in the formula or a Default Properties > Comment so others understand intent.")

    for p in m["parameters"]:
        if not p.get("used"):
            add("Maintainability", "Low", f"Parameter › {p['caption']}", "Unused parameter.", "Delete it or wire it into a calc/control.")

    # ---------------- worksheets
    sheet_by_name = {w["name"]: w for w in m["worksheets"]}
    for ws in m["worksheets"]:
        dss = [d for d in ws["datasources"] if d != tu.PARAMS_DS and d != "Parameters"]
        if len(dss) > 1:
            add("Data model", "Medium", f"Sheet › {ws['name']}", f"Data blending across {len(dss)} sources ({', '.join(dss)}).",
                "Blends are computed at aggregate level and can be slow; use relationships/joins in one data source where possible.")
        if len(ws["filters"]) > 6:
            add("Performance", "Medium", f"Sheet › {ws['name']}", f"{len(ws['filters'])} filters on the sheet.", "Consolidate filters; use context filters for the most selective one.")
        if DEFAULT_NAME.search(ws["name"]):
            add("Maintainability", "Low", f"Sheet › {ws['name']}", "Default sheet name.", "Rename sheets descriptively (they appear in tooltips, actions and Server URLs).")
        if ws["on_dashboard"] and not ws["custom_tooltip"]:
            add("Usability", "Low", f"Sheet › {ws['name']}", "Default (unedited) tooltip.", "Edit the tooltip: plain-language sentence, key numbers bold, remove clutter, consider viz-in-tooltip.")
        if len(set(ws["marks"])) and "Pie" in ws["marks"]:
            add("Design", "Low", f"Sheet › {ws['name']}", "Pie chart.", "Pies are hard to compare beyond 2-3 slices; prefer a sorted bar chart.")
        if ws["table_calcs"] > 3:
            add("Performance", "Low", f"Sheet › {ws['name']}", f"{ws['table_calcs']} table calcs on one sheet.", "Table calcs run locally on the result set; keep the mark count modest.")

    # ---------------- dashboards
    for db in m["dashboards"]:
        where = f"Dashboard › {db['name']}"
        n_sheets, n_filters = len(db["sheets"]), len(db["filters"])
        if n_sheets > 10:
            add("Performance", "High", where, f"{n_sheets} worksheets (each is ≥1 query).", "Split into multiple dashboards with navigation, or use show/hide containers / dynamic zone visibility.")
        elif n_sheets > 6:
            add("Performance", "Medium", where, f"{n_sheets} worksheets.", "Aim for ≤ 6 views per dashboard for speed and focus.")
        if n_filters > 8:
            add("Performance", "High", where, f"{n_filters} quick filters.", "Each quick filter queries the domain. Replace some with action filters, parameters or a collapsible filter panel.")
        elif n_filters > 5:
            add("Usability", "Medium", where, f"{n_filters} quick filters.", "Group them in a collapsible (show/hide) filter panel; keep the 2-3 most used visible.")
        relevant = [f["field"] for f in db["filters"] if f["values"] == "relevant"]
        if len(relevant) >= 2:
            add("Performance", "Medium", where, f"{len(relevant)} filters use 'Only relevant values' ({', '.join(relevant[:5])}).",
                "Cascading filters trigger extra queries; use 'All values in database' or 'All values in context' where possible.")
        if db["sizing"] == "automatic":
            add("Design", "Medium", where, "Automatic dashboard size.", "Use Fixed (e.g. 1366x768 or 1200x800) or Range so layout is predictable and cached renders are reused.")
        if db["floating_zones"] > 6:
            add("Maintainability", "Low", where, f"{db['floating_zones']} floating objects.", "Prefer tiled layout containers; heavy floating layouts break on resize and are hard to maintain.")
        if not db["device_layouts"]:
            add("Usability", "Low", where, "No device-specific layouts.", "If viewed on phones, add a Phone layout (Dashboard pane > Device Preview > Add Phone Layout).")
        if "title" not in db["zone_counts"] and not db["text_objects"]:
            add("Design", "Low", where, "No dashboard title or text.", "Add a title and a one-line subtitle stating the purpose / how to use it.")
        if n_sheets >= 2 and not any(a["source_dashboard"] == db["name"] for a in m["actions"]):
            add("Usability", "Medium", where, "Multiple views but no dashboard actions.", "Add filter/highlight actions (Dashboard > Actions) so clicking one view focuses the others.")
        color_sheets = [s for s in db["sheets"] if any(e["channel"] == "color" for e in sheet_by_name.get(s, {}).get("encodings", []))]
        if color_sheets and "color" not in db["zone_counts"] and "legend" not in db["zone_counts"]:
            add("Design", "Low", where, f"Color is encoded ({', '.join(color_sheets[:3])}) but no color legend is shown.", "Show a legend or label colors directly in the title/text (color-coded title words).")
        if DEFAULT_NAME.search(db["name"]):
            add("Maintainability", "Low", where, "Default dashboard name.", "Rename it; the name becomes the tab label and Server URL.")
    return F


def scorecard(findings: list[dict]) -> dict:
    sc = {c: 10.0 for c in CATEGORIES}
    for f in findings:
        sc[f["category"]] = max(0.0, sc[f["category"]] - PENALTY[f["severity"]])
    return sc


def render_md(m: dict, findings: list[dict]) -> str:
    sc = scorecard(findings)
    order = {"High": 0, "Medium": 1, "Low": 2, "Info": 3}
    out = [f"# Audit: {Path(m['file']).name}\n", "## Scorecard\n", "| Category | Score /10 |", "|---|---|"]
    out += [f"| {c} | {sc[c]:.1f} |" for c in CATEGORIES]
    out.append(f"\n**Overall:** {sum(sc.values()) / len(sc):.1f}/10  ·  {len(findings)} findings\n")
    for c in CATEGORIES:
        items = sorted((f for f in findings if f["category"] == c), key=lambda f: order[f["severity"]])
        if not items:
            continue
        out.append(f"## {c}\n")
        out += [f"- **{f['severity']}** · _{f['where']}_ – {f['finding']}  \n  ↳ {f['fix']}" for f in items]
        out.append("")
    out.append("_Static XML analysis; confirm runtime impact with the Performance Recorder._")
    return "\n".join(out)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("workbook")
    ap.add_argument("--format", choices=["md", "json"], default="md")
    ap.add_argument("--out")
    a = ap.parse_args()
    m = tu.Workbook.load(a.workbook).model()
    findings = audit(m)
    text = (json.dumps({"scorecard": scorecard(findings), "findings": findings}, indent=2)
            if a.format == "json" else render_md(m, findings))
    if a.out:
        Path(a.out).write_text(text)
        print(f"Wrote {a.out}")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
