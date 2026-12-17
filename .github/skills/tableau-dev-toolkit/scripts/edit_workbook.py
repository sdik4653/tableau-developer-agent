#!/usr/bin/env python3
"""Safe, targeted edits to a Tableau workbook (.twb or .twbx).

Every write: (1) copies the original to backups/<name>_<timestamp>.<ext>,
(2) writes atomically, (3) re-parses the result to validate it.
Close the workbook in Tableau first, then reopen it after the edit.

Sub-commands
  add-calc           --name N --formula F [--datatype real|integer|string|boolean|date|datetime]
                     [--role measure|dimension] [--format FMT] [--comment TEXT] [--datasource DS]
  update-calc        --name N --formula F
  rename-field       --field F --caption NEW
  hide-field         --field F          unhide-field --field F
  set-comment        --field F --text TEXT
  set-format         --field F --format FMT   (presets: currency, currency0, percent, percent1, number, number2, thousands, millions)
  set-dashboard-size --dashboard D (--width W --height H | --automatic)
  rename-sheet       --old OLD --new NEW   (updates dashboards, windows, actions, thumbnails)
  list-backups
  restore            --backup PATH       (restores a backup over the workbook; current file is backed up first)

Global options: --datasource DS (caption or internal name), --dry-run

Formulas may reference fields and parameters by their visible captions, e.g.
[Profit Ratio] or [Select Metric]; they are translated to Tableau's internal
names automatically.

Example
  python3 edit_workbook.py workbooks/Sales.twbx add-calc --name "Profit Ratio" \\
      --formula "SUM([Profit]) / SUM([Sales])" --format percent1 --comment "Profit as % of sales"
"""
from __future__ import annotations

import argparse
import random
import re
import shutil
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tableau-workbook-inspector" / "scripts"))
import twb_utils as tu  # noqa: E402

FORMAT_PRESETS = {
    "currency": 'c"$"#,##0.00;-"$"#,##0.00',
    "currency0": 'c"$"#,##0;-"$"#,##0',
    "percent": "p0%",
    "percent1": "p0.0%",
    "number": "n#,##0",
    "number2": "n#,##0.00",
    "thousands": 'n#,##0,"K"',
    "millions": 'n#,##0,,"M"',
}
TYPE_FOR = {("measure", "real"): "quantitative", ("measure", "integer"): "quantitative",
            ("dimension", "date"): "ordinal", ("dimension", "datetime"): "ordinal",
            ("dimension", "integer"): "ordinal", ("dimension", "real"): "ordinal"}


# --------------------------------------------------------------------------- helpers

def _columns(ds: ET.Element) -> list[ET.Element]:
    return ds.findall("column")


def find_column(ds: ET.Element, key: str, create: bool = False) -> ET.Element:
    k = tu.unbracket(key)
    for c in _columns(ds):
        if k in (tu.unbracket(c.get("name")), c.get("caption")):
            return c
    for mr in ds.iter("metadata-record"):
        if mr.get("class") == "column" and k in (tu.unbracket(mr.findtext("local-name")), mr.findtext("remote-name")):
            if not create:
                raise ValueError(f"Field '{key}' has no <column> element; use an editing command that creates it")
            local_type = mr.findtext("local-type") or "string"
            role = "measure" if local_type in ("real", "integer") and not re.search(r"id$|code$|year$", k, re.I) else "dimension"
            col = ET.Element("column", {"datatype": local_type, "name": f"[{tu.unbracket(mr.findtext('local-name'))}]",
                                        "role": role, "type": TYPE_FOR.get((role, local_type), "nominal")})
            insert_column(ds, col)
            return col
    caps = sorted({c.get("caption") or tu.unbracket(c.get("name")) for c in _columns(ds)})
    raise ValueError(f"Field '{key}' not found in data source '{tu.ds_caption(ds)}'. Known: {caps[:40]}")


def insert_column(ds: ET.Element, col: ET.Element) -> None:
    """Insert after the last <column> (or after connection/aliases) to keep Tableau's element order."""
    children = list(ds)
    idx = 0
    for i, ch in enumerate(children):
        if ch.tag in ("connection", "aliases", "column"):
            idx = i + 1
    ds.insert(idx, col)


def caption_to_internal(wb: tu.Workbook, ds: ET.Element, formula: str) -> str:
    """Rewrite [Caption] references to Tableau internal names, skipping strings/comments."""
    cap_map = {}
    for c in _columns(ds):
        name, cap = tu.unbracket(c.get("name")), c.get("caption")
        if cap and cap != name:
            cap_map[cap] = f"[{name}]"
    pds = wb.params_datasource()
    if pds is not None:
        for c in pds.findall("column"):
            name, cap = tu.unbracket(c.get("name")), c.get("caption") or tu.unbracket(c.get("name"))
            cap_map.setdefault(cap, f"[{tu.PARAMS_DS}].[{name}]")
            cap_map.setdefault(name, f"[{tu.PARAMS_DS}].[{name}]")
    skip = [(m.start(), m.end()) for m in re.finditer(r'//[^\n]*|"(?:[^"]|"")*"|\'(?:[^\']|\'\')*\'', formula)]
    in_skip = lambda pos: any(a <= pos < b for a, b in skip)  # noqa: E731
    out, last = [], 0
    for m in re.finditer(r"(\[(?:[^\]]|\]\])+\]\.)?\[((?:[^\]]|\]\])+)\]", formula):
        if in_skip(m.start()) or m.group(1):
            continue
        name = m.group(2).replace("]]", "]")
        if name in cap_map:
            out.append(formula[last:m.start()] + cap_map[name])
            last = m.end()
    out.append(formula[last:])
    return "".join(out)


def _check_formula(wb, ds, formula):
    try:
        sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tableau-calculations" / "scripts"))
        from lint_calc import lint
    except Exception:  # pragma: no cover
        return
    m = wb.model()
    dsm = next(d for d in m["datasources"] if d["name"] == ds.get("name"))
    fields = {f["name"]: f["caption"] for f in dsm["fields"]}
    params = {p["caption"] for p in m["parameters"]} | {p["name"] for p in m["parameters"]}
    res = lint(formula, fields, params)
    for lvl, msg in res:
        if lvl in ("ERROR", "WARN"):
            print(f"  lint [{lvl}] {msg}")
    if any(lvl == "ERROR" for lvl, _ in res):
        raise SystemExit("Formula has lint errors – not written. Fix it or check lint_calc.py output.")


def _set_desc(col: ET.Element, text: str) -> None:
    old = col.find("desc")
    if old is not None:
        col.remove(old)
    desc = ET.SubElement(col, "desc")
    ft = ET.SubElement(desc, "formatted-text")
    run = ET.SubElement(ft, "run")
    run.text = text


# --------------------------------------------------------------------------- commands

def cmd_add_calc(wb, a):
    ds = wb.find_datasource(a.datasource)
    for c in _columns(ds):
        if a.name in (c.get("caption"), tu.unbracket(c.get("name"))):
            raise SystemExit(f"A field named '{a.name}' already exists – use update-calc.")
    formula = caption_to_internal(wb, ds, a.formula)
    _check_formula(wb, ds, a.formula)
    internal = f"Calculation_{random.randint(10**18, 10**19 - 1)}"
    role = a.role
    datatype = a.datatype
    attrs = {"caption": a.name, "datatype": datatype, "name": f"[{internal}]", "role": role,
             "type": TYPE_FOR.get((role, datatype), "quantitative" if role == "measure" else "nominal")}
    if a.format:
        attrs["default-format"] = FORMAT_PRESETS.get(a.format, a.format)
    col = ET.Element("column", attrs)
    ET.SubElement(col, "calculation", {"class": "tableau", "formula": formula})
    if a.comment:
        _set_desc(col, a.comment)
    insert_column(ds, col)
    return f"Added calc [{a.name}] ({datatype}, {role}) to '{tu.ds_caption(ds)}' as {internal}\n  formula: {formula}"


def cmd_update_calc(wb, a):
    ds = wb.find_datasource(a.datasource)
    col = find_column(ds, a.name)
    calc = col.find("calculation")
    if calc is None or calc.get("formula") is None:
        raise SystemExit(f"'{a.name}' is not a calculated field")
    _check_formula(wb, ds, a.formula)
    old = calc.get("formula")
    calc.set("formula", caption_to_internal(wb, ds, a.formula))
    return f"Updated [{a.name}]\n  old: {old}\n  new: {calc.get('formula')}"


def cmd_rename_field(wb, a):
    ds = wb.find_datasource(a.datasource)
    col = find_column(ds, a.field, create=True)
    old = col.get("caption") or tu.unbracket(col.get("name"))
    col.set("caption", a.caption)
    return f"Renamed field '{old}' → '{a.caption}' (internal name unchanged, sheets keep working)"


def cmd_hide(wb, a, hide=True):
    ds = wb.find_datasource(a.datasource)
    col = find_column(ds, a.field, create=True)
    if hide:
        col.set("hidden", "true")
    elif "hidden" in col.attrib:
        del col.attrib["hidden"]
    return f"{'Hid' if hide else 'Unhid'} field '{a.field}'"


def cmd_set_comment(wb, a):
    ds = wb.find_datasource(a.datasource)
    col = find_column(ds, a.field, create=True)
    _set_desc(col, a.text)
    return f"Set comment on '{a.field}'"


def cmd_set_format(wb, a):
    ds = wb.find_datasource(a.datasource)
    col = find_column(ds, a.field, create=True)
    fmt = FORMAT_PRESETS.get(a.format, a.format)
    col.set("default-format", fmt)
    return f"Set default number format of '{a.field}' to {fmt}"


def cmd_dashboard_size(wb, a):
    db = next((d for d in wb.root.findall("./dashboards/dashboard") if d.get("name") == a.dashboard), None)
    if db is None:
        raise SystemExit(f"Dashboard '{a.dashboard}' not found: {[d.get('name') for d in wb.root.findall('./dashboards/dashboard')]}")
    size = db.find("size")
    if size is None:
        size = ET.Element("size")
        db.insert(1 if db.find("style") is not None else 0, size)
    size.attrib.clear()
    if a.automatic:
        size.set("sizing-mode", "automatic")
        return f"Dashboard '{a.dashboard}' size → Automatic"
    if not (a.width and a.height):
        raise SystemExit("Give --width and --height, or --automatic")
    for k, v in (("maxheight", a.height), ("maxwidth", a.width), ("minheight", a.height), ("minwidth", a.width)):
        size.set(k, str(v))
    size.set("sizing-mode", "fixed")
    return f"Dashboard '{a.dashboard}' size → Fixed {a.width}x{a.height}"


SHEET_TAGS = {"worksheet", "zone", "window", "viewpoint", "thumbnail", "source", "story-point"}


def cmd_rename_sheet(wb, a):
    names = {w.get("name") for w in wb.root.findall("./worksheets/worksheet")} | \
            {d.get("name") for d in wb.root.findall("./dashboards/dashboard")}
    if a.old not in names:
        raise SystemExit(f"Sheet '{a.old}' not found. Sheets/dashboards: {sorted(names)}")
    if a.new in names:
        raise SystemExit(f"'{a.new}' already exists")
    n = 0
    for el in wb.root.iter():
        if el.tag in SHEET_TAGS or el.tag == "dashboard":
            for attr in ("name", "worksheet", "captured-sheet", "dashboard"):
                if el.get(attr) == a.old:
                    el.set(attr, a.new)
                    n += 1
        if el.tag == "param" and el.get("name") in ("target", "exclude") and el.get("value") == a.old:
            el.set("value", a.new)
            n += 1
    return f"Renamed sheet '{a.old}' → '{a.new}' ({n} references updated)"


def cmd_list_backups(path: Path):
    bdir = tu.workspace_root(path) / "backups"
    items = sorted(bdir.glob(f"{path.stem}_*{path.suffix}")) if bdir.exists() else []
    print("\n".join(str(p) for p in items) or "No backups yet.")


def cmd_restore(path: Path, backup: str):
    b = Path(backup)
    if not b.exists():
        raise SystemExit(f"Backup not found: {b}")
    tu.Workbook.load(b)  # make sure it parses
    safety = tu.Workbook.load(path).backup()
    shutil.copy2(b, path)
    print(f"Restored {b} → {path} (previous version saved to {safety})")


# --------------------------------------------------------------------------- main

def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("workbook")
    ap.add_argument("--datasource")
    ap.add_argument("--dry-run", action="store_true")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("add-calc"); p.add_argument("--name", required=True); p.add_argument("--formula", required=True)
    p.add_argument("--datatype", default="real", choices=["real", "integer", "string", "boolean", "date", "datetime"])
    p.add_argument("--role", default="measure", choices=["measure", "dimension"])
    p.add_argument("--format"); p.add_argument("--comment")
    p = sub.add_parser("update-calc"); p.add_argument("--name", required=True); p.add_argument("--formula", required=True)
    p = sub.add_parser("rename-field"); p.add_argument("--field", required=True); p.add_argument("--caption", required=True)
    p = sub.add_parser("hide-field"); p.add_argument("--field", required=True)
    p = sub.add_parser("unhide-field"); p.add_argument("--field", required=True)
    p = sub.add_parser("set-comment"); p.add_argument("--field", required=True); p.add_argument("--text", required=True)
    p = sub.add_parser("set-format"); p.add_argument("--field", required=True); p.add_argument("--format", required=True)
    p = sub.add_parser("set-dashboard-size"); p.add_argument("--dashboard", required=True)
    p.add_argument("--width", type=int); p.add_argument("--height", type=int); p.add_argument("--automatic", action="store_true")
    p = sub.add_parser("rename-sheet"); p.add_argument("--old", required=True); p.add_argument("--new", required=True)
    sub.add_parser("list-backups")
    p = sub.add_parser("restore"); p.add_argument("--backup", required=True)
    a = ap.parse_args()

    path = Path(a.workbook)
    if a.cmd == "list-backups":
        cmd_list_backups(path); return 0
    if a.cmd == "restore":
        cmd_restore(path, a.backup); return 0

    wb = tu.Workbook.load(path)
    handlers = {
        "add-calc": cmd_add_calc, "update-calc": cmd_update_calc, "rename-field": cmd_rename_field,
        "hide-field": lambda w, x: cmd_hide(w, x, True), "unhide-field": lambda w, x: cmd_hide(w, x, False),
        "set-comment": cmd_set_comment, "set-format": cmd_set_format,
        "set-dashboard-size": cmd_dashboard_size, "rename-sheet": cmd_rename_sheet,
    }
    try:
        msg = handlers[a.cmd](wb, a)
    except ValueError as e:
        raise SystemExit(f"Error: {e}")
    if a.dry_run:
        print("[dry-run] " + msg)
        return 0
    backup = wb.backup()
    wb.save()
    tu.Workbook.load(path).model()  # validation: reload + rebuild model
    print(msg)
    print(f"Backup: {backup}\nValidated: {path} re-parsed OK. Reopen it in Tableau to see the change.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
