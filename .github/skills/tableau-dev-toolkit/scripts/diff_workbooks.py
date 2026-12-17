#!/usr/bin/env python3
"""Compare two versions of a Tableau workbook (semantic diff, not raw XML).

Examples
  python3 diff_workbooks.py backups/Sales_20261217-101500.twbx workbooks/Sales.twbx
  python3 diff_workbooks.py old.twb new.twb --out reports/Sales/changes.md

Git tip: register as a textconv driver to get readable `git diff` on .twb files:
  git config diff.tableau.textconv "python3 <path>/inspect_workbook.py --format md"
  echo "*.twb diff=tableau" >> .gitattributes ; echo "*.twbx diff=tableau" >> .gitattributes
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tableau-workbook-inspector" / "scripts"))
import twb_utils as tu  # noqa: E402


def _index(m: dict) -> dict:
    idx = {"datasources": {}, "fields": {}, "calcs": {}, "parameters": {}, "worksheets": {}, "dashboards": {}, "actions": {}}
    for ds in m["datasources"]:
        idx["datasources"][ds["caption"]] = {"connections": ds["connections"], "extract": ds["extract"]["enabled"],
                                             "tables": ds["relations"]["tables"], "custom_sql": len(ds["relations"]["custom_sql"])}
        for f in ds["fields"]:
            key = f"{ds['caption']} › {f['caption']}"
            props = {k: f.get(k) for k in ("datatype", "role", "hidden", "default_format", "description")}
            if f.get("formula") is not None:
                idx["calcs"][f"{ds['caption']} › {f['name']}"] = {"caption": f["caption"], "formula": f["formula"].strip(), **props}
            else:
                idx["fields"][key] = props
    for p in m["parameters"]:
        idx["parameters"][p["caption"]] = {k: p[k] for k in ("datatype", "domain", "value", "members", "range")}
    for ws in m["worksheets"]:
        idx["worksheets"][ws["name"]] = {
            "rows": [f["display"] for f in ws["rows"]], "cols": [f["display"] for f in ws["cols"]],
            "marks": sorted(set(ws["marks"])), "encodings": sorted(f"{e['channel']}:{e['field']}" for e in ws["encodings"]),
            "filters": sorted(f["field"] for f in ws["filters"]), "title": ws["title"]}
    for db in m["dashboards"]:
        idx["dashboards"][db["name"]] = {"sizing": db["sizing"], "sheets": db["sheets"],
                                         "filters": sorted(f"{f['field']} [{f['mode']}]" for f in db["filters"]),
                                         "parameter_controls": db["parameter_controls"], "zones": db["zone_counts"],
                                         "floating": db["floating_zones"], "device_layouts": db["device_layouts"]}
    for a in m["actions"]:
        idx["actions"][a["caption"]] = {k: a[k] for k in ("type", "trigger", "source_dashboard", "source_sheet", "target")}
    return idx


def diff(old: dict, new: dict) -> list[str]:
    out = []
    a, b = _index(old), _index(new)
    for section in a:
        added = sorted(set(b[section]) - set(a[section]))
        removed = sorted(set(a[section]) - set(b[section]))
        changed = sorted(k for k in set(a[section]) & set(b[section]) if a[section][k] != b[section][k])
        if not (added or removed or changed):
            continue
        out.append(f"\n## {section.title()}\n")
        label = (lambda k, d: d[k].get("caption", k)) if section == "calcs" else (lambda k, d: k)
        out += [f"- ➕ **added** {label(k, b[section])}" + (f": `{b[section][k]['formula'][:200]}`" if section == "calcs" else "") for k in added]
        out += [f"- ➖ **removed** {label(k, a[section])}" for k in removed]
        for k in changed:
            o, n = a[section][k], b[section][k]
            props = [p for p in set(o) | set(n) if o.get(p) != n.get(p)]
            out.append(f"- ✏️ **changed** {label(k, b[section])}")
            for p in sorted(props):
                out.append(f"    - {p}: `{str(o.get(p))[:200]}` → `{str(n.get(p))[:200]}`")
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("old")
    ap.add_argument("new")
    ap.add_argument("--out")
    a = ap.parse_args()
    lines = diff(tu.Workbook.load(a.old).model(), tu.Workbook.load(a.new).model())
    text = f"# Workbook diff\n\n`{a.old}` → `{a.new}`\n" + ("\n".join(lines) if lines else "\n_No semantic differences._")
    if a.out:
        Path(a.out).write_text(text)
        print(f"Wrote {a.out}")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
