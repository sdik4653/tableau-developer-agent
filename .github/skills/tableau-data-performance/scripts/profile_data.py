#!/usr/bin/env python3
"""Profile a data file the way a Tableau developer needs: types, nulls,
cardinality, ranges, candidate keys / grain, and Tableau-specific advice.

Supported inputs
  .csv / .tsv / .txt  – standard library, always works
  .xlsx / .xlsm       – needs openpyxl:  uv run --with openpyxl python3 profile_data.py file.xlsx
  .hyper              – needs Hyper API: uv run --with tableauhyperapi python3 profile_data.py file.hyper

Examples
  python3 profile_data.py data/orders.csv
  python3 profile_data.py data/orders.csv --workbook workbooks/Sales.twbx   # flag columns unused in the workbook
  python3 profile_data.py data/book.xlsx --sheet Orders --max-rows 200000 --format json
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import re
import statistics
import sys
from collections import Counter
from pathlib import Path

DISTINCT_CAP = 200_000
DATE_FORMATS = ["%Y-%m-%d", "%m/%d/%Y", "%d/%m/%Y", "%Y/%m/%d", "%d-%m-%Y", "%m-%d-%Y", "%d-%b-%Y",
                "%b %d, %Y", "%Y%m%d"]
DATETIME_FORMATS = ["%Y-%m-%d %H:%M:%S", "%Y-%m-%dT%H:%M:%S", "%m/%d/%Y %H:%M", "%m/%d/%Y %H:%M:%S",
                    "%Y-%m-%d %H:%M:%S.%f", "%d/%m/%Y %H:%M"]
NULLS = {"", "null", "NULL", "None", "NaN", "nan", "N/A", "n/a", "#N/A", "-"}


# ------------------------------------------------------------------ readers

def read_csv(path: Path, max_rows: int):
    with path.open(newline="", encoding="utf-8-sig", errors="replace") as fh:
        sample = fh.read(65536)
        fh.seek(0)
        try:
            dialect = csv.Sniffer().sniff(sample, delimiters=",\t;|")
        except csv.Error:
            dialect = csv.excel_tab if path.suffix.lower() == ".tsv" else csv.excel
        rd = csv.reader(fh, dialect)
        header = next(rd)
        rows = []
        for i, r in enumerate(rd):
            if i >= max_rows:
                break
            rows.append(r)
    return header, rows


def read_excel(path: Path, max_rows: int, sheet: str | None):
    try:
        import openpyxl  # type: ignore
    except ImportError:
        sys.exit("openpyxl missing. Run: uv run --with openpyxl python3 " + " ".join(sys.argv))
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    ws = wb[sheet] if sheet else wb.worksheets[0]
    it = ws.iter_rows(values_only=True)
    header = [str(h) if h is not None else f"col{i}" for i, h in enumerate(next(it))]
    rows = []
    for i, r in enumerate(it):
        if i >= max_rows:
            break
        rows.append(["" if v is None else (v.isoformat(sep=" ") if isinstance(v, (dt.date, dt.datetime)) else str(v)) for v in r])
    print(f"(sheet: {ws.title}; other sheets: {[s for s in wb.sheetnames if s != ws.title]})", file=sys.stderr)
    return header, rows


def read_hyper(path: Path, max_rows: int, table: str | None):
    try:
        from tableauhyperapi import Connection, HyperProcess, Telemetry, TableName  # type: ignore
    except ImportError:
        sys.exit("tableauhyperapi missing. Run: uv run --with tableauhyperapi python3 " + " ".join(sys.argv))
    with HyperProcess(Telemetry.DO_NOT_SEND_USAGE_DATA_TO_TABLEAU) as hp, Connection(hp.endpoint, str(path)) as con:
        tables = [t for s in con.catalog.get_schema_names() for t in con.catalog.get_table_names(s)]
        tn = next((t for t in tables if table and str(t.name.unescaped) == table), tables[0])
        cols = [str(c.name.unescaped) for c in con.catalog.get_table_definition(tn).columns]
        total = con.execute_scalar_query(f"SELECT COUNT(*) FROM {tn}")
        rows = [["" if v is None else str(v) for v in r] for r in con.execute_list_query(f"SELECT * FROM {tn} LIMIT {max_rows}")]
        print(f"(table: {tn}; total rows: {total}; tables: {[str(t) for t in tables]})", file=sys.stderr)
    return cols, rows


# ------------------------------------------------------------------ inference

def _num(v: str):
    s = v.replace(",", "").replace("$", "").replace("%", "").strip()
    try:
        return int(s) if re.fullmatch(r"[-+]?\d+", s) else float(s)
    except ValueError:
        return None


def _date(v: str, fmts):
    for f in fmts:
        try:
            return dt.datetime.strptime(v.strip(), f), f
        except ValueError:
            continue
    return None, None


def profile_column(name: str, values: list[str]) -> dict:
    n = len(values)
    nonnull = [v for v in values if v.strip() not in NULLS]
    nulls = n - len(nonnull)
    counter = Counter(nonnull[:DISTINCT_CAP * 5])
    distinct = len(counter)
    sample = nonnull[:2000]
    p: dict = {"column": name, "rows": n, "nulls": nulls, "null_pct": round(100 * nulls / n, 1) if n else 0,
               "distinct": distinct, "distinct_capped": len(nonnull) > DISTINCT_CAP * 5}
    if not nonnull:
        p["type"] = "empty"
        return p
    nums = [_num(v) for v in sample]
    if all(x is not None for x in nums):
        allnums = [x for x in (_num(v) for v in nonnull) if x is not None]
        is_int = all(isinstance(x, int) for x in allnums)
        p["type"] = "integer" if is_int else "real"
        p["min"], p["max"] = min(allnums), max(allnums)
        p["mean"] = round(statistics.fmean(allnums), 4)
        p["leading_zeros"] = any(re.fullmatch(r"0\d+", v.strip()) for v in sample)
    else:
        dts = [_date(v, DATETIME_FORMATS)[0] for v in sample]
        ds = [_date(v, DATE_FORMATS)[0] for v in sample]
        if all(dts):
            parsed = [d for d in (_date(v, DATETIME_FORMATS)[0] for v in nonnull) if d]
            p["type"] = "datetime"
        elif all(ds):
            parsed = [d for d in (_date(v, DATE_FORMATS)[0] for v in nonnull) if d]
            p["type"] = "date"
        else:
            parsed = None
            low = {v.strip().lower() for v in counter}
            p["type"] = "boolean" if low <= {"true", "false", "yes", "no", "y", "n", "0", "1", "t", "f"} else "string"
        if parsed:
            p["min"], p["max"] = min(parsed).isoformat(sep=" "), max(parsed).isoformat(sep=" ")
            p["date_format"] = _date(sample[0], DATETIME_FORMATS if p["type"] == "datetime" else DATE_FORMATS)[1]
        if p["type"] == "string":
            lens = [len(v) for v in sample]
            p["avg_len"], p["max_len"] = round(statistics.fmean(lens), 1), max(lens)
    p["top_values"] = [[v[:40], c] for v, c in counter.most_common(5)]
    return p


def suggest_role(p: dict) -> str:
    name = p["column"].lower()
    if p["type"] in ("integer", "real"):
        if re.search(r"(^|_|\s)(id|key|code|zip|postal|year|phone|number|no)$", name) or p.get("leading_zeros"):
            return "dimension (numeric code)"
        if p["type"] == "integer" and p["distinct"] <= 12 and p["rows"] > 100:
            return "dimension? (low-cardinality integer)"
        return "measure"
    if p["type"] in ("date", "datetime"):
        return "dimension (date)"
    return "dimension"


def advice(profiles: list[dict], n_rows: int, used: set | None) -> list[str]:
    tips = []
    keys = [p["column"] for p in profiles if p["type"] != "empty" and p["nulls"] == 0 and p["distinct"] == n_rows and n_rows > 1]
    if keys:
        tips.append(f"Candidate unique key(s) / row grain: {', '.join(keys[:5])}. One row = one {keys[0]}.")
    else:
        tips.append("No single-column unique key – the grain is a combination of columns (e.g. order line). Confirm grain before using COUNT vs COUNTD.")
    for p in profiles:
        c = p["column"]
        if p["type"] == "empty":
            tips.append(f"[{c}] is entirely NULL – hide or remove it.")
        elif p["distinct"] == 1:
            tips.append(f"[{c}] has a single constant value – hide it (or use it as a caption).")
        if p["type"] == "string" and p["distinct"] > 10_000:
            tips.append(f"[{c}] is high-cardinality text ({p['distinct']:,} values) – avoid it as a quick filter (use a wildcard/type-in filter or parameter) and avoid string calcs on it.")
        if p["type"] in ("date", "datetime") and p.get("date_format") not in ("%Y-%m-%d", "%Y-%m-%d %H:%M:%S"):
            tips.append(f"[{c}] looks like a date in format {p.get('date_format')} – make sure Tableau types it as Date (or set the locale/DATEPARSE once in the source).")
        if p["type"] == "datetime":
            tips.append(f"[{c}] is datetime – if time of day is not needed, truncate to Date in the source/extract to shrink it.")
        if p.get("leading_zeros"):
            tips.append(f"[{c}] has leading zeros – keep it a String dimension, or the zeros are lost.")
        if 0 < p["null_pct"] >= 20:
            tips.append(f"[{c}] is {p['null_pct']}% NULL – decide how to show NULLs (ZN(), IFNULL(), alias 'Unknown', or filter them).")
    if len(profiles) > 50:
        tips.append(f"Wide table ({len(profiles)} columns) – hide unused fields before extracting; consider relationships to split facts and dimensions.")
    if n_rows >= 1_000_000:
        tips.append("≥1M rows sampled – use an extract; consider aggregating the extract to the visible level of detail.")
    if used is not None:
        unused = [p["column"] for p in profiles if p["column"] not in used]
        if unused:
            tips.append(f"{len(unused)} column(s) are not used by the workbook: {', '.join(unused[:15])}{' …' if len(unused) > 15 else ''} – hide them / drop from extract.")
    return tips


def render_md(path: Path, n_rows: int, profiles: list[dict], tips: list[str], truncated: bool) -> str:
    out = [f"# Data profile: {path.name}\n",
           f"Rows profiled: **{n_rows:,}**{' (truncated by --max-rows)' if truncated else ''} · Columns: **{len(profiles)}**\n",
           "| Column | Type | Suggested role | Null % | Distinct | Min | Max | Top values |", "|---|---|---|---|---|---|---|---|"]
    for p in profiles:
        top = ", ".join(f"{v} ({c})" for v, c in p.get("top_values", [])[:3]).replace("|", "/")
        out.append(f"| {p['column']} | {p['type']} | {suggest_role(p)} | {p['null_pct']} | {p['distinct']:,}{'+' if p['distinct_capped'] else ''} | "
                   f"{p.get('min', '')} | {p.get('max', '')} | {top} |")
    out.append("\n## Tableau recommendations\n")
    out += [f"- {t}" for t in tips]
    return "\n".join(out)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file")
    ap.add_argument("--sheet", help="Excel sheet name")
    ap.add_argument("--table", help=".hyper table name")
    ap.add_argument("--max-rows", type=int, default=1_000_000)
    ap.add_argument("--workbook", help="flag columns not used by this .twb/.twbx")
    ap.add_argument("--format", choices=["md", "json"], default="md")
    ap.add_argument("--out")
    a = ap.parse_args()

    path = Path(a.file)
    ext = path.suffix.lower()
    if ext in (".xlsx", ".xlsm"):
        header, rows = read_excel(path, a.max_rows, a.sheet)
    elif ext == ".hyper":
        header, rows = read_hyper(path, a.max_rows, a.table)
    else:
        header, rows = read_csv(path, a.max_rows)
    n = len(rows)
    cols = list(zip(*[(r + [""] * len(header))[: len(header)] for r in rows])) if rows else [[] for _ in header]
    profiles = [profile_column(h, list(c)) for h, c in zip(header, cols)]

    used = None
    if a.workbook:
        sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tableau-workbook-inspector" / "scripts"))
        import twb_utils as tu
        m = tu.Workbook.load(a.workbook).model()
        used = set()
        for ds in m["datasources"]:
            for f in ds["fields"]:
                if f.get("used_in_sheets") or f.get("used_by_calcs"):
                    used.update({f["name"], f["caption"], f.get("remote_name") or ""})
    tips = advice(profiles, n, used)
    text = (json.dumps({"rows": n, "columns": profiles, "recommendations": tips}, indent=2, default=str)
            if a.format == "json" else render_md(path, n, profiles, tips, n >= a.max_rows))
    if a.out:
        Path(a.out).write_text(text)
        print(f"Wrote {a.out}")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
