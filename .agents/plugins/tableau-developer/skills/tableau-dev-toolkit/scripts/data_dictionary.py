#!/usr/bin/env python3
"""Generate a data dictionary / documentation for a Tableau workbook.

Examples
  python3 data_dictionary.py workbooks/Sales.twbx                     # writes reports/Sales/data-dictionary.md
  python3 data_dictionary.py workbooks/Sales.twbx --format csv --out reports/Sales/dictionary.csv
  python3 data_dictionary.py workbooks/Sales.twbx --stdout

Includes every field (data, calculated, parameter, group/bin) with caption,
internal name, data type, role, formula (with internal names resolved to
captions), comment, hidden flag, default format and the sheets using it.
"""
from __future__ import annotations

import argparse
import csv
import io
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tableau-workbook-inspector" / "scripts"))
import twb_utils as tu  # noqa: E402


def readable_formula(formula: str, name_to_cap: dict, param_map: dict) -> str:
    """Replace internal names ([Calculation_123], [Parameters].[Parameter 1]) with captions."""
    def rep(m: re.Match) -> str:
        prefix, name = m.group(1), m.group(2)
        if prefix:
            if tu.unbracket(prefix) == tu.PARAMS_DS:
                return f"[{param_map.get(name, name)}]"
            return m.group(0)  # cross-datasource reference: leave as-is
        return f"[{name_to_cap.get(name, name)}]"
    return re.sub(r"(?:\[([^\]]+)\]\.)?\[([^\]]+)\]", rep, formula)


def rows(m: dict) -> list[dict]:
    param_map = {p["name"]: p["caption"] for p in m["parameters"]}
    sheets_using: dict = {}
    for ws in m["worksheets"]:
        for dsn, f in ws["used_fields"]:
            sheets_using.setdefault((dsn, f), []).append(ws["name"])
    out = []
    for ds in m["datasources"]:
        n2c = {f["name"]: f["caption"] for f in ds["fields"]}
        for f in sorted(ds["fields"], key=lambda x: (x["formula"] is not None, x["caption"].lower())):
            out.append({
                "data_source": ds["caption"], "field": f["caption"], "internal_name": f["name"],
                "kind": f["source"], "datatype": f["datatype"], "role": f["role"], "table": f["table"],
                "formula": readable_formula(f["formula"], n2c, param_map) if f["formula"] else "",
                "comment": f["description"], "hidden": f["hidden"], "default_format": f["default_format"] or "",
                "used_in": ", ".join(sorted(set(sheets_using.get((ds["name"], f["name"]), [])))),
            })
    for p in m["parameters"]:
        out.append({"data_source": "Parameters", "field": p["caption"], "internal_name": p["name"], "kind": "parameter",
                    "datatype": p["datatype"], "role": "", "table": "", "formula": "",
                    "comment": f"domain={p['domain']}; current={p['value']}; values={', '.join(p['members'][:10])}",
                    "hidden": False, "default_format": "", "used_in": "✓" if p.get("used") else ""})
    return out


def to_md(m: dict, rs: list[dict]) -> str:
    lines = [f"# Data dictionary – {Path(m['file']).stem}\n"]
    for ds in sorted({r["data_source"] for r in rs}, key=lambda s: (s == "Parameters", s)):
        lines += [f"\n## {ds}\n", "| Field | Kind | Type | Role | Formula / details | Comment | Used in |", "|---|---|---|---|---|---|---|"]
        for r in (r for r in rs if r["data_source"] == ds):
            formula = f"`{r['formula'].strip()}`".replace("\n", " ") if r["formula"] else ""
            if r["data_source"] == "Parameters":
                formula, comment = r["comment"], ""
            else:
                comment = r["comment"]
            name = r["field"] + (" _(hidden)_" if r["hidden"] else "")
            lines.append("| " + " | ".join(str(x).replace("|", "\\|") for x in
                                           [name, r["kind"], r["datatype"], r["role"], formula, comment, r["used_in"]]) + " |")
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("workbook")
    ap.add_argument("--format", choices=["md", "csv"], default="md")
    ap.add_argument("--out")
    ap.add_argument("--stdout", action="store_true")
    a = ap.parse_args()
    m = tu.Workbook.load(a.workbook).model()
    rs = rows(m)
    if a.format == "csv":
        buf = io.StringIO()
        w = csv.DictWriter(buf, fieldnames=list(rs[0].keys()) if rs else ["field"])
        w.writeheader()
        w.writerows(rs)
        text = buf.getvalue()
    else:
        text = to_md(m, rs)
    if a.stdout:
        print(text)
        return 0
    out = Path(a.out) if a.out else tu.reports_dir(a.workbook) / f"data-dictionary.{a.format}"
    out.write_text(text)
    print(f"Wrote {out} ({len(rs)} fields)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
