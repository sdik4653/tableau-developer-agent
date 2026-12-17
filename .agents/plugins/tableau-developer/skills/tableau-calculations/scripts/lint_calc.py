#!/usr/bin/env python3
"""Lint Tableau calculated-field formulas.

Examples
  python3 lint_calc.py --formula 'IF SUM([Sales]) > 0 THEN [Profit] END'
  python3 lint_calc.py --file my_calc.txt --workbook workbooks/Sales.twbx
  python3 lint_calc.py --workbook workbooks/Sales.twbx --all        # every calc in the workbook
  python3 lint_calc.py --workbook workbooks/Sales.twbx --calc "Profit Ratio"

Checks: balanced () {} [] and quotes, IF/CASE..END pairing, ELSE IF pitfalls,
aggregate/non-aggregate mixing, nested LODs, unknown field references (needs
--workbook), expensive patterns (string-heavy logic, COUNTD, DATEPARSE, nested IIF).
Exit code 1 if any ERROR is found.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tableau-workbook-inspector" / "scripts"))
import twb_utils as tu  # noqa: E402

AGG_FUNCS = r"SUM|AVG|MIN|MAX|COUNT|COUNTD|MEDIAN|ATTR|STDEV|STDEVP|VAR|VARP|PERCENTILE|COLLECT|CORR|COVAR|COVARP"
TABLE_FUNCS = r"WINDOW_\w+|RUNNING_\w+|LOOKUP|INDEX|RANK\w*|FIRST|LAST|SIZE|TOTAL|PREVIOUS_VALUE|SCRIPT_\w+"


def _depth_scan(s: str) -> list[str]:
    errs, stack = [], []
    pairs = {")": "(", "}": "{"}
    for i, ch in enumerate(s):
        if ch in "({":
            stack.append((ch, i))
        elif ch in ")}":
            if not stack or stack[-1][0] != pairs[ch]:
                errs.append(f"Unmatched '{ch}' at position {i}")
            else:
                stack.pop()
    errs += [f"Unclosed '{c}' opened at position {i}" for c, i in stack]
    return errs


def _remove_calls(s: str, start_pattern: str) -> str:
    """Remove every call matching start_pattern including its balanced (...) argument list."""
    rx = re.compile(start_pattern, re.I)
    while True:
        m = rx.search(s)
        if not m:
            return s
        depth, i = 1, m.end()
        while i < len(s) and depth:
            depth += {"(": 1, ")": -1}.get(s[i], 0)
            i += 1
        s = s[:m.start()] + " " + s[i:]


def _strip_fields(s: str, params: set | None = None) -> str:
    params = params or set()
    s = re.sub(r"\[Parameters\]\.\[(?:[^\]]|\]\])+\]", " PARAM_V ", s, flags=re.I)

    def _tok(m: re.Match) -> str:
        name = m.group(1).replace("]]", "]")
        return " PARAM_V " if name in params else " FIELD_V "

    return re.sub(r"\[((?:[^\]]|\]\])+)\]", _tok, s)


def lint(formula: str, fields: dict | None = None, params: set | None = None) -> list[tuple[str, str]]:
    """Return [(level, message)], level in ERROR/WARN/TIP."""
    out: list[tuple[str, str]] = []
    no_comments = re.sub(r"//[^\n]*", "", formula)
    # quotes
    q = re.sub(r'"(?:[^"]|"")*"|\'(?:[^\']|\'\')*\'', "", no_comments)
    if q.count('"') % 2 or q.count("'") % 2:
        out.append(("ERROR", "Unbalanced string quotes"))
    code = tu.strip_strings_comments(formula)
    # brackets
    if code.count("[") != code.count("]") and not re.search(r"\]\]", code):
        out.append(("ERROR", "Unbalanced square brackets around a field name"))
    bare = _strip_fields(code, params)
    for e in _depth_scan(bare):
        out.append(("ERROR", e))
    up = bare.upper()
    words = re.findall(r"\b(IF|CASE|END|ELSEIF|ELSE|THEN|WHEN|IIF)\b", up)
    opens = sum(1 for w in words if w in ("IF", "CASE"))
    ends = words.count("END")
    if opens != ends:
        out.append(("ERROR", f"{opens} IF/CASE block(s) but {ends} END(s)"))
    if re.search(r"\bELSE\s+IF\b", up):
        out.append(("WARN", "'ELSE IF' opens a nested IF that needs its own END – did you mean ELSEIF?"))
    if words.count("THEN") < sum(1 for w in words if w in ("IF", "ELSEIF", "WHEN")):
        out.append(("ERROR", "Missing THEN after IF/ELSEIF/WHEN"))
    # LODs
    lods = re.findall(r"\{\s*(FIXED|INCLUDE|EXCLUDE)\b", up)
    if len(lods) > 1 and re.search(r"\{[^{}]*\{", bare):
        out.append(("WARN", "Nested LOD expressions – correct but costly; consider pre-aggregating in the data source"))
    if re.search(r"\{\s*FIXED\s*:", up):
        out.append(("TIP", "Table-scoped {FIXED : …} computes over the whole data source and ignores dimension filters (add filters to context if they should apply)"))
    if lods and not re.search(rf"\b({AGG_FUNCS})\s*\(", up):
        out.append(("ERROR", "LOD expression body must be aggregated, e.g. {FIXED [Customer] : MIN([Order Date])}"))
    # aggregate / non-aggregate mixing (outside LODs)
    outside = re.sub(r"\{[^{}]*\}", " AGGV ", bare)
    outside_up = outside.upper()
    has_agg = bool(re.search(rf"\b({AGG_FUNCS}|{TABLE_FUNCS})\s*\(", outside_up)) or "AGGV" in outside_up
    no_agg_text = _remove_calls(outside, rf"\b({AGG_FUNCS}|{TABLE_FUNCS})\s*\(")
    has_raw_field = "FIELD_V" in no_agg_text
    if has_agg and has_raw_field and not lods:
        out.append(("WARN", "Possible mix of aggregate and non-aggregate arguments – wrap the bare field in an aggregation (or ATTR) or use an LOD"))
    # table calcs
    if re.search(rf"\b({TABLE_FUNCS})\s*\(", up):
        out.append(("TIP", "Table calculation – remember to set Compute Using (Edit Table Calculation) and note it runs after most filters"))
    # performance smells
    if len(re.findall(r"\bCONTAINS\s*\(|\bFIND\s*\(|\bMID\s*\(|\bREGEXP_\w+\s*\(", up)) >= 2:
        out.append(("WARN", "Several string functions – string logic is slow on large data; consider doing it in prep/ETL or using integer/boolean flags"))
    if len(re.findall(r"=\s*\"", code)) >= 4 and "IF" in up and "CASE" not in up:
        out.append(("TIP", "Long IF chain comparing strings – CASE [Field] WHEN … is easier to read and often faster; or use a group"))
    if "COUNTD(" in up.replace(" ", ""):
        out.append(("TIP", "COUNTD is expensive on large/live data; consider an extract, a FIXED LOD with MIN/MAX, or pre-aggregation"))
    if re.search(r"\bDATEPARSE\s*\(|\bDATE\s*\(\s*STR\s*\(", up):
        out.append(("TIP", "String→date conversion per row is slow; convert in the data source or use an extract with a proper date type"))
    if up.count("IIF(") >= 3:
        out.append(("TIP", "Nested IIF calls – consider IF/ELSEIF or CASE for readability"))
    if re.search(r"/\s*SUM\s*\(", up) and "ZN(" not in up and "NULLIF" not in up:
        out.append(("TIP", "Ratio of aggregates – Tableau returns NULL on divide-by-zero; wrap in ZN() if a 0 should display"))
    if re.search(r"\bISNULL\s*\(", up) and re.search(r"\bIF\b", up):
        out.append(("TIP", "IF ISNULL(x) THEN y ELSE x END can be simplified to IFNULL(x, y) or ZN(x)"))
    # unknown fields
    if fields is not None:
        known = set(fields) | {f for f in fields.values()}
        params = params or set()
        for ds_ref, name in tu.formula_refs(formula):
            if ds_ref == tu.PARAMS_DS or name in params:
                continue
            if ds_ref is not None:
                continue
            if name not in known:
                out.append(("ERROR", f"Unknown field [{name}] (not in data source; check spelling/caption)"))
    if not out:
        out.append(("OK", "No issues found"))
    return out


def _print(title: str, results) -> bool:
    print(f"\n== {title}")
    bad = False
    for lvl, msg in results:
        print(f"  [{lvl}] {msg}")
        bad |= lvl == "ERROR"
    return bad


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--formula")
    g.add_argument("--file")
    g.add_argument("--all", action="store_true", help="lint every calc in --workbook")
    g.add_argument("--calc", help="lint one calc (by caption) in --workbook")
    ap.add_argument("--workbook")
    ap.add_argument("--datasource", help="caption/name; default first data source")
    a = ap.parse_args()

    fields = params = None
    model = None
    if a.workbook:
        model = tu.Workbook.load(a.workbook).model()
        params = {p["caption"] for p in model["parameters"]} | {p["name"] for p in model["parameters"]}
    def ds_fields(ds):
        return {f["name"]: f["caption"] for f in ds["fields"]}
    bad = False
    if a.all or a.calc:
        if not model:
            ap.error("--all/--calc need --workbook")
        for ds, f in tu.iter_calcs(model):
            if a.calc and a.calc not in (f["caption"], f["name"]):
                continue
            bad |= _print(f"{f['caption']}  ({ds['caption']})\n   {f['formula'].strip()[:300]}",
                          lint(f["formula"], ds_fields(ds), params))
    else:
        formula = a.formula if a.formula is not None else Path(a.file).read_text() if a.file else sys.stdin.read()
        if model:
            ds = next((d for d in model["datasources"] if a.datasource in (None, d["name"], d["caption"])), None)
            fields = ds_fields(ds) if ds else None
        bad |= _print("formula", lint(formula, fields, params))
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
