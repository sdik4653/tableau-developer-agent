#!/usr/bin/env python3
"""Inspect a Tableau workbook (.twb/.twbx) and report its current status.

Examples
  python3 inspect_workbook.py workbooks/Sales.twbx                  # markdown to stdout
  python3 inspect_workbook.py workbooks/Sales.twbx --format json    # full model as JSON
  python3 inspect_workbook.py workbooks/Sales.twbx --section calcs  # one section only
  python3 inspect_workbook.py workbooks/Sales.twbx --write-status   # update reports/<wb>/STATUS.md

Sections: overview, datasources, fields, calcs, parameters, worksheets, dashboards, actions, issues
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import twb_utils as tu  # noqa: E402

SECTIONS = ["overview", "datasources", "fields", "calcs", "parameters", "worksheets",
            "dashboards", "actions", "issues"]


def _md_table(headers, rows) -> str:
    if not rows:
        return "_none_\n"
    esc = lambda v: str(v if v is not None else "").replace("|", "\\|").replace("\n", " ")  # noqa: E731
    lines = ["| " + " | ".join(headers) + " |", "|" + "---|" * len(headers)]
    lines += ["| " + " | ".join(esc(c) for c in r) + " |" for r in rows]
    return "\n".join(lines) + "\n"


def collect_issues(m: dict) -> list[tuple[str, str]]:
    """(severity, message) – structural issues visible from the inventory."""
    issues = []
    for ds, f in tu.iter_calcs(m):
        if f.get("missing_refs"):
            issues.append(("High", f"Calc **{f['caption']}** ({ds['caption']}) references unknown field(s): {', '.join(f['missing_refs'])}"))
        if not f["used_in_sheets"] and not f["used_by_calcs"]:
            issues.append(("Low", f"Calc **{f['caption']}** ({ds['caption']}) is not used by any sheet or calc"))
    for p in m["parameters"]:
        if not p.get("used"):
            issues.append(("Low", f"Parameter **{p['caption']}** is not referenced by any calc, sheet or control"))
    for ws in m["worksheets"]:
        if not ws["on_dashboard"]:
            issues.append(("Info", f"Worksheet **{ws['name']}** is not placed on any dashboard"))
        if not ws["rows"] and not ws["cols"] and not ws["encodings"]:
            issues.append(("Medium", f"Worksheet **{ws['name']}** looks empty"))
    for db in m["dashboards"]:
        if not db["sheets"]:
            issues.append(("Medium", f"Dashboard **{db['name']}** has no worksheets"))
    for ds in m["datasources"]:
        if ds["relations"]["custom_sql"]:
            issues.append(("Medium", f"Data source **{ds['caption']}** uses Custom SQL"))
    return issues


def render_md(m: dict, sections: list[str]) -> str:
    out = []
    calcs = list(tu.iter_calcs(m))
    if "overview" in sections:
        out.append(f"# Workbook status: {Path(m['file']).name}\n")
        out.append(_md_table(["Item", "Value"], [
            ["File", m["file"]], ["Packaged (.twbx)", m["packaged"]],
            ["Tableau XML version / build", f"{m['tableau_version']} / {m['source_build']}"],
            ["Data sources", len(m["datasources"])],
            ["Fields (incl. calcs)", sum(len(d["fields"]) for d in m["datasources"])],
            ["Calculated fields", len(calcs)],
            ["Parameters", len(m["parameters"])],
            ["Worksheets", len(m["worksheets"])],
            ["Dashboards", len(m["dashboards"])], ["Stories", len(m["stories"])],
            ["Actions", len(m["actions"])],
        ]))
    if "datasources" in sections:
        out.append("\n## Data sources\n")
        for ds in m["datasources"]:
            r = ds["relations"]
            out.append(f"### {ds['caption']}  (`{ds['name']}`)\n")
            conns = "; ".join(", ".join(f"{k}={v}" for k, v in c.items()) for c in ds["connections"]) or "n/a"
            ex = ds["extract"]
            out.append(_md_table(["Property", "Value"], [
                ["Connections", conns], ["Published data source", ds["published"]],
                ["Extract", (f"yes ({ex.get('class')}, incremental={ex.get('incremental', False)}, filters={ex.get('has_filters')})" if ex["enabled"] else "no (live)")],
                ["Tables", ", ".join(r["tables"]) or "-"],
                ["Logical tables / relationships", f"{', '.join(filter(None, r['logical_tables'])) or '-'} / {r['relationships']}"],
                ["Joins", ", ".join(r["joins"]) or "-"], ["Unions", r["unions"]],
                ["Custom SQL", len(r["custom_sql"])],
                ["Fields", len(ds["fields"])], ["Hidden fields", sum(f["hidden"] for f in ds["fields"])],
                ["Folders", ", ".join(ds["folders"]) or "-"],
            ]))
            for sql in r["custom_sql"]:
                out.append(f"\nCustom SQL `{sql['name']}`:\n```sql\n{sql['sql']}\n```\n")
    if "fields" in sections:
        out.append("\n## Fields (non-calculated)\n")
        for ds in m["datasources"]:
            rows = [[f["caption"], f["datatype"], f["role"], f["table"], "hidden" if f["hidden"] else "",
                     "✓" if f.get("used_in_sheets") else ""]
                    for f in ds["fields"] if f["formula"] is None]
            out.append(f"**{ds['caption']}**\n\n" + _md_table(["Field", "Type", "Role", "Table", "Hidden", "Used"], rows))
    if "calcs" in sections:
        out.append("\n## Calculated fields\n")
        rows = []
        for ds, f in calcs:
            kind = "LOD" if f.get("is_lod") else "Table calc" if f.get("is_table_calc") else "Row/Agg"
            used = "sheet" if f["used_in_sheets"] else "calc" if f["used_by_calcs"] else "UNUSED"
            rows.append([f["caption"], ds["caption"], f["datatype"], kind, used, f"`{f['formula'].strip()[:160]}`"])
        out.append(_md_table(["Calc", "Data source", "Type", "Kind", "Used by", "Formula"], rows))
    if "parameters" in sections:
        out.append("\n## Parameters\n")
        out.append(_md_table(["Parameter", "Type", "Domain", "Current", "Values", "Used"],
                             [[p["caption"], p["datatype"], p["domain"], p["value"],
                               ", ".join(p["members"][:8]) or (p["range"] or ""), "✓" if p.get("used") else "UNUSED"]
                              for p in m["parameters"]]))
    if "worksheets" in sections:
        out.append("\n## Worksheets\n")
        rows = []
        for ws in m["worksheets"]:
            enc = ", ".join(f"{e['channel']}:{e['field']}" for e in ws["encodings"])
            flt = ", ".join(f["field"] + (" (context)" if f["context"] else "") for f in ws["filters"])
            rows.append([ws["name"], ", ".join(dict.fromkeys(ws["marks"])) or "-",
                         ", ".join(f["display"] for f in ws["cols"]) or "-",
                         ", ".join(f["display"] for f in ws["rows"]) or "-", enc or "-", flt or "-",
                         ws["table_calcs"], "✓" if ws["on_dashboard"] else "no"])
        out.append(_md_table(["Sheet", "Marks", "Columns", "Rows", "Marks card", "Filters", "Table calcs", "On dashboard"], rows))
    if "dashboards" in sections:
        out.append("\n## Dashboards\n")
        for db in m["dashboards"]:
            out.append(f"### {db['name']}\n")
            out.append(_md_table(["Property", "Value"], [
                ["Size", db["sizing"]], ["Sheets", ", ".join(db["sheets"]) or "-"],
                ["Filter controls", "; ".join(f"{f['field']} [{f['mode']}, {f['values']}]" for f in db["filters"]) or "-"],
                ["Parameter controls", ", ".join(db["parameter_controls"]) or "-"],
                ["Zone types", ", ".join(f"{k}={v}" for k, v in sorted(db["zone_counts"].items()))],
                ["Floating objects", db["floating_zones"]],
                ["Text objects", " / ".join(db["text_objects"]) or "-"],
                ["Device layouts", ", ".join(db["device_layouts"]) or "none"],
            ]))
    if "actions" in sections:
        out.append("\n## Actions\n")
        out.append(_md_table(["Action", "Type", "Trigger", "Source", "Target"],
                             [[a["caption"], a["type"], a["trigger"],
                               f"{a['source_dashboard'] or ''}/{a['source_sheet'] or '*'}", a["target"]]
                              for a in m["actions"]]))
    if "issues" in sections:
        out.append("\n## Structural issues\n")
        iss = collect_issues(m)
        out.append("\n".join(f"- **{s}** – {msg}" for s, msg in iss) + "\n" if iss else "_No structural issues found._\n")
        out.append("\n_Run `audit_performance.py` for performance, design and usability checks._\n")
    return "\n".join(out)


STATUS_TEMPLATE = """# Dashboard status: {name}

## Goals & audience
- Audience: _TBD_
- Key business questions: _TBD_
- KPIs: _TBD_
- Device / size: _TBD_
- Tableau version & authoring (Desktop/Cloud): _TBD_

## Decisions log
| Date | Decision | Why |
|---|---|---|

## TODO
- [ ] _Add next steps here_

## Done
-

<!-- AUTO:START -->
<!-- AUTO:END -->
"""


def write_status(m: dict) -> Path:
    path = tu.reports_dir(m["file"]) / "STATUS.md"
    text = path.read_text() if path.exists() else STATUS_TEMPLATE.format(name=Path(m["file"]).stem)
    if "<!-- AUTO:START -->" not in text:
        text += "\n<!-- AUTO:START -->\n<!-- AUTO:END -->\n"
    snapshot = (f"## Auto-generated snapshot ({dt.datetime.now():%Y-%m-%d %H:%M})\n\n"
                + render_md(m, ["overview", "dashboards", "worksheets", "calcs", "parameters", "issues"])
                .replace("\n# ", "\n### ").replace("\n## ", "\n#### "))
    head, rest = text.split("<!-- AUTO:START -->", 1)
    tail = rest.split("<!-- AUTO:END -->", 1)[1] if "<!-- AUTO:END -->" in rest else ""
    path.write_text(f"{head}<!-- AUTO:START -->\n{snapshot}\n<!-- AUTO:END -->{tail}")
    return path


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("workbook")
    ap.add_argument("--format", choices=["md", "json"], default="md")
    ap.add_argument("--section", action="append", choices=SECTIONS, help="repeatable; default all")
    ap.add_argument("--out", help="write output to this file")
    ap.add_argument("--write-status", action="store_true", help="update reports/<wb>/STATUS.md")
    a = ap.parse_args()

    m = tu.Workbook.load(a.workbook).model()
    if a.format == "json":
        text = json.dumps(m, indent=2, default=str)
    else:
        text = render_md(m, a.section or SECTIONS)
    if a.out:
        Path(a.out).write_text(text)
        print(f"Wrote {a.out}")
    else:
        print(text)
    if a.write_status:
        print(f"\nUpdated {write_status(m)}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
