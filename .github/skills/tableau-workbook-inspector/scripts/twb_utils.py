#!/usr/bin/env python3
"""Shared helpers for reading and writing Tableau workbooks (.twb / .twbx).

Standard library only. Imported by the other tableau-developer scripts:

    sys.path.insert(0, <path to tableau-workbook-inspector/scripts>)
    import twb_utils as tu
    wb = tu.Workbook.load("workbooks/Sales.twbx")
    model = wb.model()          # plain dict describing the whole workbook
"""
from __future__ import annotations

import datetime as _dt
import io
import os
import re
import shutil
import tempfile
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

PARAMS_DS = "Parameters"

# --------------------------------------------------------------------------- paths


def _is_global_config(p: Path) -> bool:
    home = Path.home().resolve()
    return p == home or any(part in (".copilot", ".gemini") for part in p.parts)


def workspace_root(workbook_path: str | os.PathLike | None = None) -> Path:
    """Resolve active project workspace for reports/ and backups/ (works for repo & global installs)."""
    cwd = Path.cwd().resolve()
    for p in [cwd, *cwd.parents]:
        if _is_global_config(p):
            break
        if any((p / marker).exists() for marker in ("workbooks", ".agents", ".github", ".git")):
            return p
    if workbook_path is not None:
        wb_parent = Path(workbook_path).resolve().parent
        if wb_parent.name.lower() == "workbooks":
            return wb_parent.parent
    here = Path(__file__).resolve()
    if not _is_global_config(here):
        for p in here.parents:
            if _is_global_config(p):
                break
            if any((p / marker).is_dir() for marker in (".agents", ".github")):
                return p
    return cwd


def reports_dir(workbook_path: str | os.PathLike) -> Path:
    d = workspace_root(workbook_path) / "reports" / Path(workbook_path).stem
    d.mkdir(parents=True, exist_ok=True)
    return d


# --------------------------------------------------------------------------- field-ref parsing

_STR_RE = re.compile(r'"(?:[^"]|"")*"|\'(?:[^\']|\'\')*\'')
_COMMENT_RE = re.compile(r"//[^\n]*")
_REF_RE = re.compile(r"\[((?:[^\]]|\]\])+)\](?:\.\[((?:[^\]]|\]\])+)\])?")
_SHELF_REF_RE = re.compile(r"\[((?:[^\]]|\]\])+)\]\.\[((?:[^\]]|\]\])+)\]")


def strip_strings_comments(formula: str) -> str:
    formula = _COMMENT_RE.sub("", formula or "")
    return _STR_RE.sub('""', formula)


def formula_refs(formula: str) -> list[tuple[str | None, str]]:
    """Return [(datasource_or_None, field)] referenced in a calc formula (no brackets)."""
    out = []
    for m in _REF_RE.finditer(strip_strings_comments(formula)):
        a, b = m.group(1).replace("]]", "]"), m.group(2)
        out.append((a, b.replace("]]", "]")) if b else (None, a))
    return out


def unbracket(name: str | None) -> str:
    if not name:
        return ""
    name = name.strip()
    if name.startswith("[") and name.endswith("]"):
        name = name[1:-1]
    return name.replace("]]", "]")


DERIVATIONS = {
    "none": "", "sum": "SUM", "avg": "AVG", "cnt": "CNT", "ctd": "CNTD", "min": "MIN",
    "max": "MAX", "med": "MEDIAN", "attr": "ATTR", "usr": "AGG", "yr": "YEAR", "qr": "QUARTER",
    "mn": "MONTH", "wk": "WEEK", "dy": "DAY", "tyr": "YEAR(c)", "tqr": "QUARTER(c)",
    "tmn": "MONTH(c)", "twk": "WEEK(c)", "tdy": "DAY(c)", "stdev": "STDEV", "var": "VAR",
    "pcto": "%TOTAL", "pctd": "%DIFF", "diff": "DIFF", "rank": "RANK", "run": "RUNNING",
    "cum": "RUNNING", "mavg": "MOVING AVG",
}


def parse_instance(instance: str) -> dict:
    """'[sum:Sales:qk]' -> {'derivation':'sum','field':'Sales','type':'qk'} (best effort)."""
    raw = unbracket(instance)
    parts = raw.split(":")
    if len(parts) >= 3 and len(parts[-1]) <= 3:
        derivs, field, typ = parts[:-2], parts[-2], parts[-1]
        # table calcs nest: pcto:sum:Sales:qk
        return {"derivation": ":".join(derivs), "field": field, "type": typ, "raw": raw}
    return {"derivation": "", "field": raw, "type": "", "raw": raw}


# --------------------------------------------------------------------------- workbook


class Workbook:
    def __init__(self, path: Path, tree: ET.ElementTree, twb_member: str | None):
        self.path = Path(path)
        self.tree = tree
        self.root = tree.getroot()
        self.twb_member = twb_member  # name of .twb inside .twbx, else None

    # ---- load / save -------------------------------------------------------
    @staticmethod
    def _register_namespaces(data: bytes) -> None:
        for _, (prefix, uri) in ET.iterparse(io.BytesIO(data), events=("start-ns",)):
            if prefix:
                ET.register_namespace(prefix, uri)

    @classmethod
    def load(cls, path: str | os.PathLike) -> "Workbook":
        path = Path(path)
        if not path.exists():
            raise FileNotFoundError(path)
        member = None
        if path.suffix.lower() == ".twbx":
            with zipfile.ZipFile(path) as z:
                twbs = [n for n in z.namelist() if n.lower().endswith(".twb") and "/" not in n.strip("/")]
                twbs = twbs or [n for n in z.namelist() if n.lower().endswith(".twb")]
                if not twbs:
                    raise ValueError(f"No .twb found inside {path}")
                member = twbs[0]
                data = z.read(member)
        else:
            data = path.read_bytes()
        cls._register_namespaces(data)
        tree = ET.ElementTree(ET.fromstring(data))
        return cls(path, tree, member)

    def to_bytes(self) -> bytes:
        buf = io.BytesIO()
        self.tree.write(buf, encoding="utf-8", xml_declaration=True)
        return buf.getvalue()

    def backup(self) -> Path:
        bdir = workspace_root(self.path) / "backups"
        bdir.mkdir(exist_ok=True)
        stamp = _dt.datetime.now().strftime("%Y%m%d-%H%M%S")
        dest = bdir / f"{self.path.stem}_{stamp}{self.path.suffix}"
        n = 2
        while dest.exists():
            dest = bdir / f"{self.path.stem}_{stamp}-{n}{self.path.suffix}"
            n += 1
        shutil.copy2(self.path, dest)
        return dest

    def save(self, path: str | os.PathLike | None = None) -> Path:
        """Write atomically. For .twbx, repack every other archive member unchanged."""
        dest = Path(path) if path else self.path
        data = self.to_bytes()
        ET.fromstring(data)  # validation: must re-parse
        fd, tmp = tempfile.mkstemp(dir=dest.parent, suffix=dest.suffix + ".tmp")
        os.close(fd)
        try:
            if self.twb_member and dest.suffix.lower() == ".twbx":
                with zipfile.ZipFile(self.path) as zin, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
                    for item in zin.infolist():
                        payload = data if item.filename == self.twb_member else zin.read(item.filename)
                        zout.writestr(item, payload)
            else:
                Path(tmp).write_bytes(data)
            os.replace(tmp, dest)
        finally:
            if os.path.exists(tmp):
                os.remove(tmp)
        return dest

    # ---- element access ----------------------------------------------------
    def datasource_elements(self, include_params: bool = True) -> list[ET.Element]:
        dss = self.root.findall("./datasources/datasource")
        return [d for d in dss if include_params or d.get("name") != PARAMS_DS]

    def find_datasource(self, key: str | None) -> ET.Element:
        dss = self.datasource_elements(include_params=False)
        if not dss:
            raise ValueError("Workbook has no data sources")
        if not key:
            return dss[0]
        for d in dss:
            if key in (d.get("name"), d.get("caption")):
                return d
        raise ValueError(f"Data source '{key}' not found. Available: {[ds_caption(d) for d in dss]}")

    def params_datasource(self) -> ET.Element | None:
        for d in self.datasource_elements():
            if d.get("name") == PARAMS_DS:
                return d
        return None

    # ---- model -------------------------------------------------------------
    def model(self) -> dict:
        return build_model(self)


def ds_caption(ds: ET.Element) -> str:
    return ds.get("caption") or ds.get("name") or "?"


def _text_runs(el: ET.Element | None) -> str:
    if el is None:
        return ""
    return "".join((r.text or "") for r in el.iter("run")).strip()


# --------------------------------------------------------------------------- model builders


def _connections(ds: ET.Element) -> list[dict]:
    out = []
    for c in ds.iter("connection"):
        cls_ = c.get("class")
        if cls_ in (None, "federated"):
            continue
        info = {"class": cls_}
        for k in ("server", "dbname", "schema", "warehouse", "filename", "directory", "port",
                  "authentication", "service", "project"):
            if c.get(k):
                info[k] = c.get(k)
        if c.get("username"):
            info["username"] = "***"
        out.append(info)
    # de-duplicate
    seen, uniq = set(), []
    for i in out:
        key = tuple(sorted(i.items()))
        if key not in seen:
            seen.add(key)
            uniq.append(i)
    return uniq


def _relations(ds: ET.Element) -> dict:
    tables, joins, custom_sql, unions = set(), [], [], 0
    for el in ds.iter():
        if not el.tag.endswith("relation"):
            continue
        t = el.get("type")
        if t == "table" and el.get("name"):
            tables.add(el.get("name"))
        elif t == "join":
            joins.append(el.get("join", "inner"))
        elif t == "text":
            custom_sql.append({"name": el.get("name"), "sql": (el.text or "").strip()[:500]})
        elif t == "union":
            unions += 1
    rels = len(ds.findall(".//object-graph/relationships/relationship"))
    objects = [o.get("caption") for o in ds.findall(".//object-graph/objects/object")]
    return {"tables": sorted(tables), "joins": joins, "custom_sql": custom_sql, "unions": unions,
            "relationships": rels, "logical_tables": objects}


def _extract(ds: ET.Element) -> dict:
    ex = ds.find("extract")
    if ex is None:
        return {"enabled": False}
    info = {"enabled": ex.get("enabled") == "true"}
    conn = ex.find("connection")
    if conn is not None:
        info["class"] = conn.get("class")
        if conn.get("dbname"):
            info["file"] = os.path.basename(conn.get("dbname"))
        if conn.get("update-time"):
            info["updated"] = conn.get("update-time")
    if ex.find(".//refresh") is not None:
        info["incremental"] = ex.find(".//refresh").get("increment-key") is not None
    info["has_filters"] = ex.find(".//filter") is not None
    return info


def _fields(ds: ET.Element) -> dict[str, dict]:
    """internal name (no brackets) -> field dict."""
    fields: dict[str, dict] = {}
    for mr in ds.iter("metadata-record"):
        if mr.get("class") != "column":
            continue
        local = unbracket(mr.findtext("local-name"))
        if not local:
            continue
        fields[local] = {
            "name": local, "caption": unbracket(mr.findtext("remote-alias")) or local,
            "datatype": mr.findtext("local-type") or "", "role": "", "type": "",
            "table": unbracket(mr.findtext("parent-name")), "remote_name": mr.findtext("remote-name"),
            "aggregation": mr.findtext("aggregation") or "", "formula": None, "hidden": False,
            "description": "", "source": "data", "default_format": None,
        }
    for col in ds.findall("column"):
        name = unbracket(col.get("name"))
        f = fields.setdefault(name, {
            "name": name, "caption": name, "datatype": "", "role": "", "type": "", "table": "",
            "remote_name": None, "aggregation": "", "formula": None, "hidden": False,
            "description": "", "source": "data", "default_format": None,
        })
        if col.get("caption"):
            f["caption"] = col.get("caption")
        for k in ("datatype", "role", "type"):
            if col.get(k):
                f[k] = col.get(k)
        f["hidden"] = col.get("hidden") == "true"
        f["default_format"] = col.get("default-format")
        f["description"] = _text_runs(col.find("desc"))
        calc = col.find("calculation")
        if calc is not None:
            if calc.get("class") == "categorical-bin" or calc.get("class") == "bin":
                f["source"] = "bin"
            elif calc.get("formula") is not None:
                f["formula"] = calc.get("formula")
                f["source"] = "calculation"
            else:
                f["source"] = calc.get("class") or "calculation"
        if col.get("param-domain-type"):
            f["source"] = "parameter"
    for grp in ds.findall("group"):
        name = unbracket(grp.get("name"))
        fields.setdefault(name, {"name": name, "caption": grp.get("caption") or name, "datatype": "string",
                                 "role": "dimension", "type": "nominal", "table": "", "remote_name": None,
                                 "aggregation": "", "formula": None, "hidden": grp.get("hidden") == "true",
                                 "description": "", "source": "group/set", "default_format": None})
    return fields


def _parameters(wb: Workbook) -> list[dict]:
    pds = wb.params_datasource()
    if pds is None:
        return []
    out = []
    for col in pds.findall("column"):
        members = [m.get("value") for m in col.findall("./members/member")]
        rng = col.find("range")
        out.append({
            "name": unbracket(col.get("name")), "caption": col.get("caption") or unbracket(col.get("name")),
            "datatype": col.get("datatype"), "domain": col.get("param-domain-type"),
            "value": col.get("value"), "members": members,
            "range": dict(rng.attrib) if rng is not None else None,
        })
    return out


def _shelf_fields(text: str | None, name_map: dict) -> list[dict]:
    out = []
    for m in _SHELF_REF_RE.finditer(text or ""):
        ds, inst = m.group(1), m.group(2)
        p = parse_instance(inst)
        p["datasource"] = name_map.get(("__ds__", ds), ds)
        p["caption"] = name_map.get((ds, p["field"]), p["field"])
        d = DERIVATIONS.get(p["derivation"].split(":")[0], p["derivation"].upper())
        p["display"] = f"{d}({p['caption']})" if d else p["caption"]
        out.append(p)
    return out


_ACTION_TYPES = {"tsc:tsl-filter": "filter", "tsc:brush": "highlight", "tsc:url": "url",
                 "tsc:goto-sheet": "go-to-sheet", "tsc:change-parameter": "parameter",
                 "tsc:update-set": "set", "tsc:goto": "go-to-sheet"}


def build_model(wb: Workbook) -> dict:
    root = wb.root
    model: dict = {
        "file": str(wb.path), "packaged": wb.twb_member is not None,
        "tableau_version": root.get("version"), "source_build": root.get("source-build"),
        "source_platform": root.get("source-platform"),
        "datasources": [], "parameters": _parameters(wb), "worksheets": [], "dashboards": [],
        "stories": [], "actions": [],
    }
    # name map for display: (ds_internal, field_internal) -> caption ; ("__ds__", ds) -> caption
    name_map: dict = {}
    for ds in wb.datasource_elements():
        name_map[("__ds__", ds.get("name"))] = ds_caption(ds)
        if ds.get("name") == PARAMS_DS:
            for p in model["parameters"]:
                name_map[(PARAMS_DS, p["name"])] = p["caption"]
            continue
        fields = _fields(ds)
        for f in fields.values():
            name_map[(ds.get("name"), f["name"])] = f["caption"]
        model["datasources"].append({
            "name": ds.get("name"), "caption": ds_caption(ds),
            "connections": _connections(ds), "relations": _relations(ds), "extract": _extract(ds),
            "fields": list(fields.values()),
            "folders": [f.get("name") for f in ds.findall(".//folder")],
            "published": any(c.get("class") == "sqlproxy" for c in ds.iter("connection")),
        })

    hidden_windows = {w.get("name") for w in root.findall("./windows/window") if w.get("hidden") == "true"}
    for ws in root.findall("./worksheets/worksheet"):
        table = ws.find("table")
        view = table.find("view") if table is not None else None
        sheet = {"name": ws.get("name"), "hidden": ws.get("name") in hidden_windows,
                 "title": _text_runs(ws.find("./layout-options/title")),
                 "datasources": [], "rows": [], "cols": [], "marks": [], "encodings": [],
                 "filters": [], "used_fields": [], "table_calcs": 0, "reference_lines": 0,
                 "custom_tooltip": False}
        if table is not None:
            sheet["rows"] = _shelf_fields(table.findtext("rows"), name_map)
            sheet["cols"] = _shelf_fields(table.findtext("cols"), name_map)
            for pane in table.findall("./panes/pane"):
                mk = pane.find("mark")
                if mk is not None:
                    sheet["marks"].append(mk.get("class"))
                enc = pane.find("encodings")
                if enc is not None:
                    for e in enc:
                        for f in _shelf_fields(e.get("column"), name_map):
                            sheet["encodings"].append({"channel": e.tag, "field": f["display"]})
                if pane.find("customized-tooltip") is not None:
                    sheet["custom_tooltip"] = True
            sheet["reference_lines"] = len(table.findall(".//reference-line"))
        if view is not None:
            for d in view.findall("./datasources/datasource"):
                sheet["datasources"].append(d.get("caption") or d.get("name"))
            for dep in view.findall("datasource-dependencies"):
                dsn = dep.get("datasource")
                for ci in dep.findall("column-instance"):
                    sheet["used_fields"].append((dsn, unbracket(ci.get("column"))))
                    if ci.find("table-calc") is not None:
                        sheet["table_calcs"] += 1
                for c in dep.findall("column"):
                    sheet["used_fields"].append((dsn, unbracket(c.get("name"))))
            for flt in view.findall("filter"):
                fr = _shelf_fields(flt.get("column"), name_map)
                sheet["filters"].append({
                    "class": flt.get("class"), "field": fr[0]["display"] if fr else flt.get("column"),
                    "context": flt.get("context") == "true",
                })
        sheet["used_fields"] = sorted(set(sheet["used_fields"]))
        model["worksheets"].append(sheet)

    for db in root.findall("./dashboards/dashboard"):
        if db.get("type") == "storyboard":
            model["stories"].append({"name": db.get("name")})
            continue
        size = db.find("size")
        size_info = dict(size.attrib) if size is not None else {}
        if not size_info or size_info.get("sizing-mode") == "automatic":
            sizing = "automatic"
        elif size_info.get("minwidth") == size_info.get("maxwidth") and size_info.get("minheight") == size_info.get("maxheight"):
            sizing = f"fixed {size_info.get('maxwidth')}x{size_info.get('maxheight')}"
        else:
            sizing = "range " + ", ".join(f"{k}={v}" for k, v in size_info.items())
        zones_root = db.find("zones")
        counts: dict[str, int] = {}
        sheets, filters, params, floating, texts = [], [], [], 0, []
        if zones_root is not None:
            top = list(zones_root.findall("zone"))
            floating_ids = {id(z) for z in top[1:]}
            for z in zones_root.iter("zone"):
                ztype = z.get("type-v2") or z.get("type") or ("worksheet" if z.get("name") else "empty")
                counts[ztype] = counts.get(ztype, 0) + 1
                if id(z) in floating_ids or z.get("is-floating") == "true" or z.get("floating") == "true":
                    floating += 1
                if ztype == "worksheet" and z.get("name") not in sheets:
                    sheets.append(z.get("name"))
                elif ztype == "filter":
                    fr = _shelf_fields(z.get("param"), name_map)
                    filters.append({"sheet": z.get("name"), "field": fr[0]["caption"] if fr else z.get("param"),
                                    "mode": z.get("mode", "checklist"), "values": z.get("values", "database")})
                elif ztype == "paramctrl":
                    fr = _SHELF_REF_RE.search(z.get("param") or "")
                    params.append(name_map.get((PARAMS_DS, fr.group(2)), fr.group(2)) if fr else z.get("param"))
                elif ztype == "text":
                    t = _text_runs(z.find("formatted-text"))
                    if t:
                        texts.append(t[:80])
        devices = [d.get("name") + (" (auto)" if d.get("auto-generated") == "true" else "")
                   for d in db.findall("./devicelayouts/devicelayout")]
        model["dashboards"].append({
            "name": db.get("name"), "sizing": sizing, "size": size_info, "sheets": sheets,
            "filters": filters, "parameter_controls": params, "zone_counts": counts,
            "floating_zones": floating, "text_objects": texts, "device_layouts": devices,
        })

    for a in root.findall("./actions/action"):
        cmd = a.find("command")
        src = a.find("source")
        act = a.find("activation")
        model["actions"].append({
            "caption": a.get("caption") or a.get("name"),
            "type": _ACTION_TYPES.get(cmd.get("command") if cmd is not None else "", cmd.get("command") if cmd is not None else "?"),
            "trigger": act.get("type") if act is not None else None,
            "source_dashboard": src.get("dashboard") if src is not None else None,
            "source_sheet": src.get("worksheet") if src is not None else None,
            "target": next((p.get("value") for p in (cmd.findall("param") if cmd is not None else []) if p.get("name") == "target"), None),
        })

    _usage_analysis(model)
    return model


def _usage_analysis(model: dict) -> None:
    """Annotate unused calcs/params, broken references, sheets not on dashboards."""
    used = set()
    for ws in model["worksheets"]:
        for dsn, f in ws["used_fields"]:
            used.add((dsn, f))
    param_names = {p["name"] for p in model["parameters"]}
    param_captions = {p["caption"]: p["name"] for p in model["parameters"]}
    referenced_params = set()
    for ds in model["datasources"]:
        names = {f["name"] for f in ds["fields"]}
        captions = {f["caption"] for f in ds["fields"]}
        refs_by_calc: dict[str, set] = {}
        for f in ds["fields"]:
            if f["formula"] is None:
                continue
            refs = formula_refs(f["formula"])
            missing = []
            refs_by_calc[f["name"]] = set()
            for dsref, name in refs:
                if dsref == PARAMS_DS or (dsref is None and (name in param_names or name in param_captions)):
                    referenced_params.add(param_captions.get(name, name))
                    continue
                if dsref is not None and dsref != ds["name"]:
                    continue  # cross-datasource ref (blend) – not checked
                if name in names or name in captions:
                    refs_by_calc[f["name"]].add(name)
                else:
                    missing.append(name)
            f["missing_refs"] = missing
            f["is_lod"] = bool(re.search(r"\{\s*(FIXED|INCLUDE|EXCLUDE)\b", f["formula"], re.I))
            f["is_table_calc"] = bool(re.search(r"\b(WINDOW_\w+|RUNNING_\w+|LOOKUP|INDEX|RANK\w*|FIRST|LAST|SIZE|TOTAL|PREVIOUS_VALUE)\s*\(", f["formula"], re.I))
        # calcs referenced by other calcs count as used
        used_by_calcs = set().union(*refs_by_calc.values()) if refs_by_calc else set()
        cap_to_name = {f["caption"]: f["name"] for f in ds["fields"]}
        used_by_calcs = {cap_to_name.get(n, n) for n in used_by_calcs}
        for f in ds["fields"]:
            f["used_in_sheets"] = (ds["name"], f["name"]) in used
            f["used_by_calcs"] = f["name"] in used_by_calcs
    for ws in model["worksheets"]:
        for dsn, f in ws["used_fields"]:
            if dsn == PARAMS_DS:
                referenced_params.add(next((p["caption"] for p in model["parameters"] if p["name"] == f), f))
    on_dash = set()
    for db in model["dashboards"]:
        on_dash.update(db["sheets"])
        referenced_params.update(db["parameter_controls"])
    for p in model["parameters"]:
        p["used"] = p["caption"] in referenced_params or p["name"] in referenced_params
    for ws in model["worksheets"]:
        ws["on_dashboard"] = ws["name"] in on_dash


def iter_calcs(model: dict):
    for ds in model["datasources"]:
        for f in ds["fields"]:
            if f.get("formula") is not None:
                yield ds, f
