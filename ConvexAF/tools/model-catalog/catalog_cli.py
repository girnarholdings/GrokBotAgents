#!/usr/bin/env python3
"""Indexed, editable knowledge base for the sports-model catalog.

Canonical source: /workspace/model-catalog/catalog.json
Usage: python3 /workspace/model-catalog/catalog_cli.py <command> ...
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import shutil
import sys
from collections import Counter, defaultdict
from copy import deepcopy
from datetime import datetime
from difflib import SequenceMatcher
from pathlib import Path
from zoneinfo import ZoneInfo

ET = ZoneInfo("America/New_York")
ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"
CATALOG_PATH = ROOT / "catalog.json"
HISTORY_DIR = ROOT / "history"
CHANGELOG_PATH = ROOT / "CHANGELOG.md"
INDEX_PATH = ROOT / "INDEX.md"
SCHEMA_VERSION = "1.1"

ALLOWED_SPORTS = {"NFL", "NBA", "NHL", "CFB", "CBB"}
ALLOWED_TIERS = {"A", "B", "C", "excluded"}
LIST_FIELDS = {"handles", "sports", "market_types", "output_format"}
BOOL_FIELDS = {"already_in_our_pipeline"}
ID_RE = re.compile(r"^[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*$")

ENTRY_REQUIRED = [
    "id",
    "name",
    "handles",
    "url",
    "github_url",
    "sports",
    "market_types",
    "access",
    "output_format",
    "methodology",
    "unique_edge",
    "track_record",
    "scrapeability",
    "already_in_our_pipeline",
    "priority_tier",
]

METHOD_ORDER = ["Elo", "regression", "sim", "ML", "ratings", "market-adjusted"]

METHOD_RULES = {
    "Elo": [
        r"\belo\b",
        r"bradley[-\s]?terry",
        r"\bglicko\b",
    ],
    "regression": [
        r"\blogistic\b",
        r"\bols\b",
        r"\bglm\b",
        r"linear model",
        r"least squares",
        r"ridge (?:reg|regression)",
        r"\bregress(?:ion|ed|es|ing)?\b",
    ],
    "sim": [
        r"simulat",
        r"monte carlo",
        r"\bsims?\b",
        r"10,?000 times",
    ],
    "ML": [
        r"machine learning",
        r"\bml(?:\b|/)",
        r"xgboost",
        r"lightgbm",
        r"random forest",
        r"neural net",
        r"gradient boost",
        r"deep learning",
        r"\bai model",
    ],
    "ratings": [
        r"power rank",
        r"\bratings?\b",
        r"kenpom",
        r"adjusted efficiency",
        r"plus[-\s]?minus",
        r"\braptor\b",
        r"\bepm\b",
        r"\bdarko\b",
        r"\bsp\+",
        r"\bbpi\b",
        r"\bfpi\b",
        r"tempo-free",
        r"four factors",
        r"pythag",
        r"\bsrs\b",
        r"\bcolley\b",
        r"\bmassey\b",
        r"player-impact",
        r"box[+\s]on/off",
        r"\bxg\b",
        r"expected goals",
    ],
    "market-adjusted": [
        r"market[-\s]informed",
        r"market[-\s]regress",
        r"toward the close",
        r"towards the close",
        r"market[-\s]adjust",
        r"closing[-\s]line prior",
        r"regressed to the market",
        r"market prior",
        r"informed by the market",
        r"preseason priors",
        r"blend(?:ed|s)? with the market",
        r"market.?implied",
        r"shrink(?:s|ing)? toward(?:s)? the (?:close|market|line)",
    ],
}

TRACK_RECORD_KEYS = {
    "summary",
    "metrics",
    "sample_size",
    "source_url",
    "date_seen",
    "verification",
}


# ---------------------------------------------------------------------------
# Time / IO helpers
# ---------------------------------------------------------------------------

def now_et() -> datetime:
    return datetime.now(ET)


def now_label() -> str:
    return now_et().strftime("%Y-%m-%d %-I:%M %p ET")


def today_iso() -> str:
    return now_et().strftime("%Y-%m-%d")


def load_catalog(path: Path = CATALOG_PATH) -> dict:
    if not path.exists():
        raise SystemExit(f"catalog not found: {path}")
    return json.loads(path.read_text(encoding="utf-8"))


def dump_catalog(catalog: dict, path: Path = CATALOG_PATH) -> None:
    path.write_text(json.dumps(catalog, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def backup_catalog(catalog_path: Path = CATALOG_PATH) -> Path | None:
    if not catalog_path.exists():
        return None
    HISTORY_DIR.mkdir(parents=True, exist_ok=True)
    ts = now_et().strftime("%Y%m%d-%H%M%S")
    dest = HISTORY_DIR / f"catalog-{ts}.json"
    n = 1
    while dest.exists():
        n += 1
        dest = HISTORY_DIR / f"catalog-{ts}-{n}.json"
    shutil.copy2(catalog_path, dest)
    return dest


def append_changelog(lines: list[str], when: str | None = None) -> None:
    when = when or now_label()
    HISTORY_DIR.mkdir(parents=True, exist_ok=True)
    header = (
        "# Catalog changelog\n\n"
        "Changes to the model catalog knowledge base (`catalog.json` is canonical). "
        "Times are America/New_York.\n"
    )
    existing = CHANGELOG_PATH.read_text(encoding="utf-8") if CHANGELOG_PATH.exists() else header + "\n"
    if not existing.startswith("# Catalog changelog"):
        existing = header + "\n" + existing
    block = f"## {when}\n\n" + "\n".join(f"- {ln}" if not ln.startswith("- ") else ln for ln in lines) + "\n\n"
    parts = re.split(r"(?m)^(?=## )", existing, maxsplit=1)
    if len(parts) == 2:
        text = parts[0].rstrip() + "\n\n" + block + parts[1]
    else:
        text = existing.rstrip() + "\n\n" + block
    CHANGELOG_PATH.write_text(text, encoding="utf-8")


# ---------------------------------------------------------------------------
# Schema / normalize
# ---------------------------------------------------------------------------

def empty_track_record() -> dict:
    return {
        "summary": "not public",
        "metrics": [],
        "sample_size": None,
        "source_url": "",
        "date_seen": "",
        "verification": "not public",
    }


def default_entry(partial: dict) -> dict:
    e = {
        "id": "",
        "name": "",
        "handles": [],
        "url": "",
        "github_url": None,
        "sports": [],
        "market_types": [],
        "access": "unknown",
        "output_format": [],
        "methodology": "",
        "unique_edge": "",
        "track_record": empty_track_record(),
        "scrapeability": "unknown",
        "already_in_our_pipeline": False,
        "priority_tier": "C",
        "category": "model",
        "notes": "",
    }
    e.update(partial or {})
    return e


def as_list(value):
    if value is None:
        return []
    if isinstance(value, list):
        return value
    return [value]


def format_note_item(item) -> str:
    if isinstance(item, str):
        return item.strip()
    if not isinstance(item, dict):
        return str(item)
    date = item.get("date") or item.get("added_at") or ""
    text = (item.get("text") or "").strip()
    if date and text:
        return f"{date}: {text}"
    return text or str(item)


def notes_as_text(entry: dict) -> str:
    parts = []
    n = entry.get("notes")
    if isinstance(n, str) and n.strip():
        parts.append(n.strip())
    elif isinstance(n, list):
        parts.extend(p for p in (format_note_item(x) for x in n) if p)
    for c in entry.get("context_notes") or []:
        p = format_note_item(c)
        if p:
            parts.append(p)
    return " | ".join(parts)


def primary_track_record(entry: dict) -> dict:
    tr = entry.get("track_record") or {}
    if isinstance(tr, list):
        return tr[0] if tr else {}
    return tr if isinstance(tr, dict) else {}


def record_status(entry: dict) -> str:
    tr = primary_track_record(entry)
    ver = (tr.get("verification") or "").strip()
    if ver:
        return ver
    summary = (tr.get("summary") or "").strip()
    if not summary:
        return "not public"
    low = summary.lower()
    if "not public" in low or "no public" in low:
        return "not public"
    if low.startswith("not a betting") or "n/a" in low:
        return "n/a"
    return "unverified"


def method_tags(entry: dict) -> list[str]:
    hay = " ".join(
        [
            entry.get("name") or "",
            entry.get("methodology") or "",
            entry.get("unique_edge") or "",
        ]
    ).lower()
    tags = []
    for method, patterns in METHOD_RULES.items():
        hit = False
        for pat in patterns:
            if re.search(pat, hay, flags=re.I):
                # Market shrinkage is market-adjusted, not a statistical regression.
                if method == "regression" and re.search(
                    r"market[-\s].{0,20}regress|regress.{0,20}(?:to|toward)w?s?\s+the\s+(?:close|market|line)",
                    hay,
                    flags=re.I,
                ):
                    if not re.search(r"\blogistic\b|\bols\b|\bglm\b|linear model|least squares", hay, flags=re.I):
                        other = re.findall(r"\bregress(?:ion|ed|es|ing)?\b", hay, flags=re.I)
                        marketish = re.findall(r"market[-\s].{0,20}regress|regress.{0,20}(?:to|toward)", hay, flags=re.I)
                        if other and len(other) <= len(marketish):
                            continue
                hit = True
                break
        if hit:
            tags.append(method)
    return tags


def entries_by_id(catalog: dict) -> dict:
    return {e["id"]: e for e in catalog.get("entries") or []}


def datasets_by_id(catalog: dict) -> dict:
    return {d["id"]: d for d in catalog.get("datasets") or []}


def normalize_handle(h: str) -> str:
    h = (h or "").strip()
    if h.startswith("@"):
        h = h[1:]
    if h.lower().startswith("https://x.com/"):
        h = h.split("x.com/", 1)[1].split("/")[0]
    if h.lower().startswith("https://twitter.com/"):
        h = h.split("twitter.com/", 1)[1].split("/")[0]
    return h.lstrip("@")


def alias_map(catalog: dict) -> dict[str, list[str]]:
    """Map handle / URL / name / github path -> [ids]."""
    mapping: dict[str, list[str]] = {}

    def add(alias: str, eid: str):
        alias = (alias or "").strip()
        if not alias:
            return
        mapping.setdefault(alias, [])
        if eid not in mapping[alias]:
            mapping[alias].append(eid)

    for e in catalog.get("entries") or []:
        eid = e["id"]
        add(eid, eid)
        add((e.get("name") or "").strip(), eid)
        for h in e.get("handles") or []:
            raw = str(h).strip()
            bare = normalize_handle(raw)
            if raw:
                add(raw, eid)
            if bare:
                add(bare, eid)
                add("@" + bare, eid)
        for key in ("url", "github_url"):
            url = e.get(key) or ""
            if not url:
                continue
            add(url, eid)
            add(url.rstrip("/"), eid)
            if "github.com/" in url:
                path = url.split("github.com/", 1)[1].strip("/")
                path = path.split("/tree/")[0].split("/releases")[0].strip("/")
                if path:
                    add(path, eid)
                    add("https://github.com/" + path, eid)
    return mapping


def resolve_id(catalog: dict, token: str) -> str:
    """Resolve an id, handle, URL, or unique prefix to a single entry id."""
    token = (token or "").strip()
    if not token:
        raise SystemExit("missing id")
    by_id = entries_by_id(catalog)
    if token in by_id:
        return token
    aliases = alias_map(catalog)
    lower = {k.lower(): v for k, v in aliases.items()}
    hits = lower.get(token.lower()) or lower.get(normalize_handle(token).lower())
    if hits and len(hits) == 1:
        return hits[0]
    if hits and len(hits) > 1:
        raise SystemExit(f"ambiguous alias {token!r} matches: {', '.join(hits)}")
    prefixes = [i for i in by_id if i.startswith(token) or i.startswith(token.lower())]
    if len(prefixes) == 1:
        return prefixes[0]
    if len(prefixes) > 1:
        raise SystemExit(f"ambiguous id prefix {token!r} matches: {', '.join(prefixes)}")
    raise SystemExit(f"unknown entry {token!r} (try: search {token})")


def validate_track_record(tr, loc: str, errors: list[str]) -> None:
    if tr is None:
        errors.append(f"{loc}: track_record is null")
        return
    if not isinstance(tr, (dict, list)):
        errors.append(f"{loc}: track_record must be an object or array")
        return
    records = tr if isinstance(tr, list) else [tr]
    for i, rec in enumerate(records):
        where = f"{loc}[{i}]" if isinstance(tr, list) else loc
        if not isinstance(rec, dict):
            errors.append(f"{where}: track_record item must be an object")
            continue
        if "summary" not in rec:
            errors.append(f"{where}: missing summary")


def validate_notes(notes, loc: str, errors: list[str]) -> None:
    if notes is None or notes == "":
        return
    if isinstance(notes, str):
        return
    if not isinstance(notes, list):
        errors.append(f"{loc}: notes must be a string or a list of dated notes")
        return
    for i, item in enumerate(notes):
        if isinstance(item, str):
            continue
        if not isinstance(item, dict) or "text" not in item:
            errors.append(f"{loc}[{i}]: note must be a string or {{date, text}}")


def validate_catalog(catalog: dict, *, strict_sports: bool = False) -> list[str]:
    errors = []
    if not isinstance(catalog, dict):
        return ["catalog is not an object"]
    if not catalog.get("schema_version"):
        errors.append("missing schema_version")
    if "entries" not in catalog or not isinstance(catalog["entries"], list):
        errors.append("missing entries array")
        return errors
    if "datasets" not in catalog or not isinstance(catalog.get("datasets"), list):
        errors.append("missing datasets array")
    ids = []
    for i, e in enumerate(catalog.get("entries") or []):
        loc = f"entries[{i}]"
        if not isinstance(e, dict):
            errors.append(f"{loc}: not an object")
            continue
        eid = e.get("id")
        if not eid or not isinstance(eid, str):
            errors.append(f"{loc}: missing id")
            continue
        if not ID_RE.match(eid):
            errors.append(f"{loc} id {eid!r}: must be a slug (letters, digits, hyphens)")
        ids.append(eid)
        missing = [k for k in ENTRY_REQUIRED if k not in e]
        if missing:
            errors.append(f"{eid}: missing fields {missing}")
        if not (e.get("name") or "").strip():
            errors.append(f"{eid}: name is empty")
        if not isinstance(e.get("handles"), list):
            errors.append(f"{eid}: handles must be a list")
        if not isinstance(e.get("sports"), list) or not e.get("sports"):
            errors.append(f"{eid}: sports must be a non-empty list")
        else:
            for s in e["sports"]:
                if s not in ALLOWED_SPORTS:
                    msg = f"{eid}: unusual sport {s!r} (expected one of {sorted(ALLOWED_SPORTS)})"
                    if strict_sports:
                        errors.append(msg)
        if e.get("market_types") is not None and not isinstance(e.get("market_types"), list):
            errors.append(f"{eid}: market_types must be a list")
        if e.get("output_format") is not None and not isinstance(e.get("output_format"), list) and not isinstance(e.get("output_format"), str):
            errors.append(f"{eid}: output_format must be a list or string")
        if e.get("priority_tier") not in ALLOWED_TIERS:
            errors.append(f"{eid}: priority_tier must be one of {sorted(ALLOWED_TIERS)}")
        if not isinstance(e.get("already_in_our_pipeline"), bool):
            errors.append(f"{eid}: already_in_our_pipeline must be a boolean")
        validate_track_record(e.get("track_record"), f"{eid}.track_record", errors)
        validate_notes(e.get("notes"), f"{eid}.notes", errors)
        validate_notes(e.get("context_notes"), f"{eid}.context_notes", errors)
        if e.get("track_record_history") is not None:
            validate_track_record(e.get("track_record_history"), f"{eid}.track_record_history", errors)
    dup = [i for i, c in Counter(ids).items() if c > 1]
    if dup:
        errors.append(f"duplicate ids: {dup}")
    known = set(ids)
    ds_ids = []
    for i, d in enumerate(catalog.get("datasets") or []):
        loc = f"datasets[{i}]"
        if not isinstance(d, dict):
            errors.append(f"{loc}: not an object")
            continue
        did = d.get("id")
        if not did or not ID_RE.match(str(did)):
            errors.append(f"{loc}: missing or invalid id")
            continue
        ds_ids.append(did)
        if not (d.get("name") or "").strip():
            errors.append(f"{did}: dataset name is empty")
        if not (d.get("description") or "").strip():
            errors.append(f"{did}: dataset description is empty")
        if not (d.get("path_or_url") or d.get("path") or d.get("url")):
            errors.append(f"{did}: dataset needs a path or URL")
        for lid in d.get("linked_entry_ids") or []:
            if lid not in known:
                errors.append(f"{did}: linked_entry_ids contains unknown id {lid!r}")
    dup_ds = [i for i, c in Counter(ds_ids).items() if c > 1]
    if dup_ds:
        errors.append(f"duplicate dataset ids: {dup_ds}")
    return errors


def ensure_schema(catalog: dict) -> list[str]:
    """Add schema_version and datasets if missing. Returns changelog lines. Does not rewrite entry bodies."""
    changes = []
    if catalog.get("schema_version") != SCHEMA_VERSION:
        old = catalog.get("schema_version")
        catalog["schema_version"] = SCHEMA_VERSION
        if old:
            changes.append(f"**schema:** schema_version {old} → {SCHEMA_VERSION}.")
        else:
            changes.append(f"**schema:** set schema_version to {SCHEMA_VERSION}.")
    if "datasets" not in catalog or not isinstance(catalog.get("datasets"), list):
        catalog["datasets"] = []
        changes.append("**schema:** added top-level `datasets` array.")
    if "timezone" not in catalog:
        catalog["timezone"] = "America/New_York"
    for e in catalog.get("entries") or []:
        if "notes" not in e:
            e["notes"] = ""
            changes.append(f"**schema:** added empty notes on `{e.get('id')}`.")
    return changes


def ordered_catalog(catalog: dict) -> dict:
    """Stable key order for catalog.json."""
    preferred = [
        "schema_version",
        "generated",
        "timezone",
        "notes",
        "counts",
        "datasets",
        "entries",
        "github_repos",
    ]
    out = {}
    for k in preferred:
        if k in catalog:
            out[k] = catalog[k]
    for k, v in catalog.items():
        if k not in out:
            out[k] = v
    return out


def sport_counts(entries: list[dict]) -> dict:
    c = Counter()
    for e in entries:
        if e.get("priority_tier") == "excluded" or e.get("category") == "aggregator_excluded":
            continue
        for s in e.get("sports") or []:
            c[s] += 1
    order = ["NFL", "CFB", "NBA", "CBB", "NHL"]
    out = {}
    for s in order:
        if s in c:
            out[s] = c[s]
    for s, n in c.items():
        if s not in out:
            out[s] = n
    return out


def recompute_counts(catalog: dict) -> dict:
    entries = catalog.get("entries") or []
    repos = catalog.get("github_repos") or []
    counts = {
        "entries_total": len(entries),
        "entries_excluding_aggregators": sum(1 for e in entries if e.get("category") != "aggregator_excluded"),
        "already_in_our_pipeline": sum(1 for e in entries if e.get("already_in_our_pipeline")),
        "with_github": sum(1 for e in entries if e.get("github_url")),
        "per_sport": sport_counts(entries),
        "github_repos_listed": len(repos),
        "datasets": len(catalog.get("datasets") or []),
    }
    catalog["counts"] = counts
    return counts


# ---------------------------------------------------------------------------
# Derived files
# ---------------------------------------------------------------------------

def _import_emit():
    if str(SRC) not in sys.path:
        sys.path.insert(0, str(SRC))
    import emit_catalog  # type: ignore

    return emit_catalog


def entry_for_flatten(entry: dict) -> dict:
    e = deepcopy(entry)
    e["notes"] = notes_as_text(entry)
    tr = e.get("track_record")
    if isinstance(tr, list):
        e["track_record"] = tr[0] if tr else empty_track_record()
    elif not isinstance(tr, dict):
        e["track_record"] = empty_track_record()
    return e


def write_csv_xlsx(catalog: dict) -> bool:
    emit = _import_emit()
    entries = catalog.get("entries") or []
    repos = catalog.get("github_repos") or []
    rows = [emit.flatten(entry_for_flatten(e)) for e in entries]
    fields = list(rows[0].keys()) if rows else [
        "id", "name", "handles", "url", "github_url", "sports", "market_types",
        "access", "output_format", "methodology", "unique_edge",
        "track_record_summary", "track_record_metrics", "sample_size",
        "track_record_source_url", "track_record_date_seen", "verification",
        "scrapeability", "already_in_our_pipeline", "priority_tier", "category", "notes",
    ]
    with (ROOT / "catalog.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    repo_fields = [
        "full_name", "html_url", "stars", "forks", "language", "pushed_at", "pushed_at_et",
        "updated_at", "updated_at_et", "archived", "license", "description", "implements", "topics",
    ]
    with (ROOT / "github_repos.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=repo_fields, extrasaction="ignore")
        w.writeheader()
        for r in repos:
            row = dict(r)
            row["topics"] = "; ".join(r.get("topics") or []) if isinstance(r.get("topics"), list) else (r.get("topics") or "")
            w.writerow(row)
    xlsx_ok = False
    try:
        import pandas as pd

        xlsx = ROOT / "catalog.xlsx"
        with pd.ExcelWriter(xlsx, engine="openpyxl") as xl:
            pd.DataFrame(rows).to_excel(xl, sheet_name="catalog", index=False)
            pd.DataFrame(
                [
                    {k: ("; ".join(v) if k == "topics" and isinstance(v, list) else v) for k, v in r.items()}
                    for r in repos
                ]
            ).to_excel(xl, sheet_name="github_repos", index=False)
            meta = [
                {"key": "schema_version", "value": catalog.get("schema_version")},
                {"key": "generated", "value": catalog.get("generated")},
                {"key": "entries_total", "value": catalog.get("counts", {}).get("entries_total")},
                {"key": "with_github", "value": catalog.get("counts", {}).get("with_github")},
                {"key": "in_pipeline", "value": catalog.get("counts", {}).get("already_in_our_pipeline")},
                {"key": "datasets", "value": catalog.get("counts", {}).get("datasets")},
            ]
            for s, n in (catalog.get("counts", {}).get("per_sport") or {}).items():
                meta.append({"key": f"sport_{s}", "value": n})
            pd.DataFrame(meta).to_excel(xl, sheet_name="meta", index=False)
            ds_rows = []
            for d in catalog.get("datasets") or []:
                sport = d.get("sport")
                if isinstance(sport, list):
                    sport = "; ".join(sport)
                ds_rows.append(
                    {
                        "id": d.get("id"),
                        "name": d.get("name"),
                        "description": d.get("description"),
                        "sport": sport or "",
                        "path_or_url": d.get("path_or_url") or d.get("path") or d.get("url") or "",
                        "linked_entry_ids": "; ".join(d.get("linked_entry_ids") or []),
                        "added": d.get("added") or "",
                    }
                )
            pd.DataFrame(
                ds_rows
                or [
                    {
                        "id": "",
                        "name": "",
                        "description": "",
                        "sport": "",
                        "path_or_url": "",
                        "linked_entry_ids": "",
                        "added": "",
                    }
                ]
            ).to_excel(xl, sheet_name="datasets", index=False)
        xlsx_ok = True
    except Exception as exc:
        print("xlsx failed:", exc, file=sys.stderr)
    return xlsx_ok


def write_catalog_md(catalog: dict, xlsx_ok: bool) -> None:
    emit = _import_emit()
    generated = catalog.get("generated") or now_label()
    emit.GENERATED = generated
    emit.write_md(catalog.get("entries") or [], catalog.get("github_repos") or [], xlsx_ok)
    md_path = ROOT / "CATALOG.md"
    text = md_path.read_text(encoding="utf-8")
    old = "Canonical machine-readable file: `catalog.json`. Also: `catalog.csv`, `catalog.xlsx`, `github_repos.csv`."
    new = (
        "Canonical machine-readable file: `catalog.json` (schema_version "
        + str(catalog.get("schema_version") or SCHEMA_VERSION)
        + "). Also: `catalog.csv`, `catalog.xlsx`, `github_repos.csv`, `INDEX.md`. "
        "Lookup / edit CLI: `python3 /workspace/model-catalog/catalog_cli.py` (see `README.md`)."
    )
    if old in text:
        text = text.replace(old, new, 1)
        md_path.write_text(text, encoding="utf-8")


def _fmt_handles(entry: dict) -> str:
    hs = []
    for h in entry.get("handles") or []:
        bare = normalize_handle(str(h))
        if bare and ("@" + bare) not in hs:
            hs.append("@" + bare)
    return " ".join(hs) if hs else "—"


def _yn(val) -> str:
    return "y" if val else "n"


def write_index_md(catalog: dict) -> None:
    entries = list(catalog.get("entries") or [])
    generated = catalog.get("generated") or now_label()
    counts = catalog.get("counts") or recompute_counts(catalog)
    tier_rank = {"A": 0, "B": 1, "C": 2, "excluded": 9}
    entries_sorted = sorted(
        entries,
        key=lambda e: (tier_rank.get(e.get("priority_tier") or "C", 5), (e.get("name") or "").lower(), e["id"]),
    )

    def line(e: dict) -> str:
        return (
            f"- `{e['id']}` — {e.get('name') or ''} | {_fmt_handles(e)} | "
            f"{', '.join(e.get('sports') or []) or '—'} | "
            f"{', '.join(e.get('market_types') or []) or '—'} | "
            f"tier {e.get('priority_tier') or '—'} | "
            f"pipe {_yn(e.get('already_in_our_pipeline'))} | "
            f"gh {_yn(e.get('github_url'))} | "
            f"record: {record_status(e)}"
        )

    lines = []
    a = lines.append
    a("# Model catalog index")
    a("")
    a(
        f"_Generated {generated} (America/New_York). Canonical file: `catalog.json`. "
        f"Full write-up: `CATALOG.md`. CLI: `python3 /workspace/model-catalog/catalog_cli.py`._"
    )
    a("")
    a(
        f"**{counts.get('entries_total', len(entries))}** entries"
        f" ({counts.get('entries_excluding_aggregators', len(entries))} excluding aggregators). "
        f"**Pipeline:** {counts.get('already_in_our_pipeline', 0)}. "
        f"**GitHub (entries):** {counts.get('with_github', 0)}. "
        f"**Datasets:** {counts.get('datasets', len(catalog.get('datasets') or []))}."
    )
    per = counts.get("per_sport") or {}
    if per:
        a(
            "**By sport** (entry can appear in more than one; aggregators omitted): "
            + ", ".join(f"{s} {per[s]}" for s in ["NFL", "CFB", "NBA", "CBB", "NHL"] if s in per)
            + "."
        )
    a("")
    a("One-line fields: `id` — name | handles | sports | markets | tier | pipe y/n | gh y/n | record status.")
    a("")

    a("## Quick lookup")
    a("")
    for e in entries_sorted:
        a(line(e))
    a("")

    for sport in ["NFL", "NBA", "NHL", "CFB", "CBB"]:
        a(f"## By sport: {sport}")
        a("")
        subset = [e for e in entries_sorted if sport in (e.get("sports") or [])]
        if not subset:
            a("_None._")
            a("")
            continue
        for e in subset:
            a(line(e))
        a("")

    market_labels = [
        ("sides", "By market type: sides"),
        ("totals", "By market type: totals"),
        ("props", "By market type: props"),
        ("futures", "By market type: futures"),
    ]
    for key, heading in market_labels:
        a(f"## {heading}")
        a("")
        subset = [e for e in entries_sorted if key in (e.get("market_types") or [])]
        if not subset:
            a("_None._")
            a("")
            continue
        for e in subset:
            a(line(e))
        a("")

    tagged = {m: [] for m in METHOD_ORDER}
    untagged = []
    for e in entries_sorted:
        tags = method_tags(e)
        if not tags:
            untagged.append(e)
        for t in tags:
            tagged[t].append(e)
    for method in METHOD_ORDER:
        a(f"## By method: {method}")
        a("")
        subset = tagged[method]
        if not subset:
            a("_None._")
            a("")
            continue
        for e in subset:
            also = [t for t in method_tags(e) if t != method]
            extra = f" _(also: {', '.join(also)})_" if also else ""
            a(line(e) + extra)
        a("")
    a("## By method: other / unspecified")
    a("")
    if untagged:
        for e in untagged:
            a(line(e))
    else:
        a("_None._")
    a("")

    a("## Alias map")
    a("")
    a("Handle, URL, GitHub path, or name → entry id. Ambiguous aliases list every match.")
    a("")
    aliases = alias_map(catalog)
    rows = []
    for alias, ids in aliases.items():
        if len(ids) == 1 and alias == ids[0]:
            continue
        rows.append((alias, ids))

    def alias_sort(item):
        alias, ids = item
        if alias.startswith("@"):
            kind = 0
        elif alias.startswith("http://") or alias.startswith("https://"):
            kind = 2
        elif "/" in alias and " " not in alias:
            kind = 1
        else:
            kind = 3
        return (kind, alias.lower())

    for alias, ids in sorted(rows, key=alias_sort):
        target = ", ".join(f"`{i}`" for i in ids)
        a(f"- `{alias}` → {target}")
    a("")

    datasets = catalog.get("datasets") or []
    a("## Datasets")
    a("")
    if not datasets:
        a("_No datasets registered yet. Add one with `catalog_cli.py add-dataset`._")
        a("")
    else:
        for d in datasets:
            sport = d.get("sport")
            if isinstance(sport, list):
                sport = ", ".join(sport)
            linked = ", ".join(f"`{i}`" for i in (d.get("linked_entry_ids") or [])) or "—"
            loc = d.get("path_or_url") or d.get("path") or d.get("url") or "—"
            a(f"- `{d.get('id')}` — {d.get('name')} | {sport or '—'} | {loc} | linked: {linked}")
            if d.get("description"):
                a(f"  {d['description']}")
        a("")

    INDEX_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")


def save_and_rebuild(
    catalog: dict,
    changelog_lines: list[str] | None = None,
    *,
    backup: bool = True,
    update_generated: bool = True,
) -> Path | None:
    errors = validate_catalog(catalog)
    if errors:
        raise SystemExit("schema validation failed:\n- " + "\n- ".join(errors))
    if update_generated:
        catalog["generated"] = now_label()
    recompute_counts(catalog)
    catalog_ordered = ordered_catalog(catalog)
    dest = backup_catalog() if backup else None
    dump_catalog(catalog_ordered)
    xlsx_ok = write_csv_xlsx(catalog_ordered)
    write_catalog_md(catalog_ordered, xlsx_ok)
    write_index_md(catalog_ordered)
    if changelog_lines:
        extra = list(changelog_lines)
        if dest:
            extra.append(f"**backup:** `{dest.relative_to(ROOT)}`")
        extra.append("**rebuild:** regenerated catalog.csv, catalog.xlsx, CATALOG.md, INDEX.md from catalog.json.")
        append_changelog(extra, catalog_ordered.get("generated"))
    return dest


def merge_from_existing(new_entries: list[dict], new_payload_extras: dict | None = None) -> tuple[list[dict], dict]:
    """When emit_catalog reseeds from Python sources, keep CLI-only data."""
    extras = {"schema_version": SCHEMA_VERSION, "datasets": []}
    if not CATALOG_PATH.exists():
        return new_entries, extras
    try:
        old = load_catalog()
    except Exception:
        return new_entries, extras
    extras["schema_version"] = old.get("schema_version") or SCHEMA_VERSION
    extras["datasets"] = old.get("datasets") or []
    old_by_id = entries_by_id(old)
    new_ids = {e["id"] for e in new_entries}
    preserve_keys = ("context_notes", "track_record_history", "added_via", "updated_at")
    for e in new_entries:
        o = old_by_id.get(e["id"])
        if not o:
            continue
        for k in preserve_keys:
            if o.get(k) and not e.get(k):
                e[k] = o[k]
        if isinstance(o.get("notes"), list) and not (e.get("notes") or ""):
            e["notes"] = o["notes"]
    for oid, o in old_by_id.items():
        if oid not in new_ids and o.get("added_via") == "cli":
            new_entries.append(o)
    if new_payload_extras:
        extras.update(new_payload_extras)
    return new_entries, extras


def sync_after_emit() -> None:
    """Hook for emit_catalog.py: stamp schema, write INDEX.md, changelog."""
    catalog = load_catalog()
    changes = ensure_schema(catalog)
    recompute_counts(catalog)
    catalog = ordered_catalog(catalog)
    dump_catalog(catalog)
    write_index_md(catalog)
    lines = changes or [
        "**emit:** src/emit_catalog.py rewrote catalog.json from Python entry modules; INDEX.md refreshed."
    ]
    append_changelog(lines, catalog.get("generated") or now_label())


# ---------------------------------------------------------------------------
# Search / list / show
# ---------------------------------------------------------------------------

def search_entries(catalog: dict, query: str, limit: int | None = None) -> list[tuple[float, dict]]:
    q = (query or "").strip()
    if not q:
        return []
    q_low = q.lower()
    tokens = [t for t in re.split(r"\s+", q_low) if t]
    scored = []
    for e in catalog.get("entries") or []:
        fields = {
            "id": e.get("id") or "",
            "name": e.get("name") or "",
            "handles": " ".join(str(h) for h in (e.get("handles") or [])),
            "sports": " ".join(e.get("sports") or []),
            "methodology": e.get("methodology") or "",
            "unique_edge": e.get("unique_edge") or "",
            "markets": " ".join(e.get("market_types") or []),
            "notes": notes_as_text(e),
            "url": e.get("url") or "",
            "github": e.get("github_url") or "",
            "category": e.get("category") or "",
        }
        hay = " ".join(fields.values()).lower()
        score = 0.0
        if q_low == (e.get("id") or "").lower() or q_low == (e.get("name") or "").lower():
            score += 200
        if q_low in (e.get("id") or "").lower():
            score += 80
        if q_low in (e.get("name") or "").lower():
            score += 60
        if any(
            q_low == normalize_handle(str(h)).lower() or q_low == str(h).lower().lstrip("@")
            for h in (e.get("handles") or [])
        ):
            score += 70
        if q_low in hay:
            score += 40
        tok_hits = sum(1 for t in tokens if t in hay)
        if tokens:
            score += 15 * tok_hits
            if tok_hits == 0:
                ratio = max(
                    SequenceMatcher(None, q_low, (e.get("id") or "").lower()).ratio(),
                    SequenceMatcher(None, q_low, (e.get("name") or "").lower()).ratio(),
                    SequenceMatcher(None, q_low, fields["handles"].lower()).ratio(),
                )
                if ratio >= 0.55:
                    score += 25 * ratio
                else:
                    continue
        else:
            continue
        if score <= 0:
            continue
        scored.append((score, e))
    scored.sort(key=lambda x: (-x[0], (x[1].get("name") or "").lower()))
    if limit:
        scored = scored[:limit]
    return scored


def print_entry_line(e: dict, prefix: str = "") -> None:
    print(
        f"{prefix}{e['id']}\t{e.get('name')}\ttier={e.get('priority_tier')}\t"
        f"pipe={_yn(e.get('already_in_our_pipeline'))}\tgh={_yn(e.get('github_url'))}\t"
        f"{','.join(e.get('sports') or [])}\t{','.join(e.get('market_types') or [])}\t"
        f"record={record_status(e)}"
    )


def filter_entries(
    catalog: dict,
    *,
    sport=None,
    tier=None,
    market=None,
    pipeline=None,
    github=None,
    method=None,
    category=None,
):
    out = []
    for e in catalog.get("entries") or []:
        if sport and sport.upper() not in [s.upper() for s in (e.get("sports") or [])]:
            continue
        if tier and str(tier).lower() != (e.get("priority_tier") or "").lower():
            continue
        if market and market.lower() not in [m.lower() for m in (e.get("market_types") or [])]:
            continue
        if pipeline is True and not e.get("already_in_our_pipeline"):
            continue
        if pipeline is False and e.get("already_in_our_pipeline"):
            continue
        if github is True and not e.get("github_url"):
            continue
        if github is False and e.get("github_url"):
            continue
        if method:
            tags = [t.lower() for t in method_tags(e)]
            want = method.lower()
            aliases = {
                "elo": "elo",
                "regression": "regression",
                "sim": "sim",
                "ml": "ml",
                "ratings": "ratings",
                "market-adjusted": "market-adjusted",
                "market": "market-adjusted",
            }
            want = aliases.get(want, want)
            if want not in tags and not (want in ("other", "unspecified") and not tags):
                continue
        if category and (e.get("category") or "").lower() != category.lower():
            continue
        out.append(e)
    return out


def show_entry(catalog: dict, entry: dict) -> None:
    tr = primary_track_record(entry)
    print(f"id:              {entry.get('id')}")
    print(f"name:            {entry.get('name')}")
    print(f"handles:         {', '.join(entry.get('handles') or []) or '—'}")
    print(f"url:             {entry.get('url') or '—'}")
    print(f"github_url:      {entry.get('github_url') or '—'}")
    print(f"sports:          {', '.join(entry.get('sports') or []) or '—'}")
    print(f"market_types:    {', '.join(entry.get('market_types') or []) or '—'}")
    print(f"access:          {entry.get('access') or '—'}")
    of = entry.get("output_format")
    if isinstance(of, list):
        of = ", ".join(of)
    print(f"output_format:   {of or '—'}")
    print(f"tier:            {entry.get('priority_tier')}")
    print(f"category:        {entry.get('category') or '—'}")
    print(f"in_pipeline:     {_yn(entry.get('already_in_our_pipeline'))}")
    print(f"scrapeability:   {entry.get('scrapeability') or '—'}")
    print(f"methods:         {', '.join(method_tags(entry)) or 'other / unspecified'}")
    print(f"methodology:     {entry.get('methodology') or '—'}")
    print(f"unique_edge:     {entry.get('unique_edge') or '—'}")
    print("track_record:")
    print(f"  verification:  {tr.get('verification') or '—'}")
    print(f"  summary:       {tr.get('summary') or '—'}")
    metrics = tr.get("metrics") or []
    if metrics:
        print(
            "  metrics:       "
            + "; ".join(f"{m.get('label')}: {m.get('value')}" for m in metrics if isinstance(m, dict))
        )
    print(f"  sample_size:   {tr.get('sample_size') or '—'}")
    print(f"  source_url:    {tr.get('source_url') or '—'}")
    print(f"  date_seen:     {tr.get('date_seen') or '—'}")
    hist = entry.get("track_record_history") or []
    if hist:
        print(f"track_record_history: {len(hist)} prior/additional record(s)")
        for i, rec in enumerate(hist, 1):
            print(f"  [{i}] {rec.get('date_seen') or '—'} | {rec.get('verification') or '—'} | {rec.get('source_url') or '—'}")
            if rec.get("summary"):
                print(f"      {rec['summary']}")
    notes = entry.get("notes")
    print(f"notes:           {notes if notes else '—'}")
    ctx = entry.get("context_notes") or []
    if ctx:
        print("context_notes:")
        for n in ctx:
            print(f"  - {format_note_item(n)}")
    linked = [
        d for d in (catalog.get("datasets") or []) if entry.get("id") in (d.get("linked_entry_ids") or [])
    ]
    if linked:
        print("datasets:")
        for d in linked:
            loc = d.get("path_or_url") or d.get("path") or d.get("url") or "—"
            print(f"  - {d.get('id')}: {d.get('name')} ({loc})")
    if entry.get("updated_at"):
        print(f"updated_at:      {entry.get('updated_at')}")


# ---------------------------------------------------------------------------
# Mutations
# ---------------------------------------------------------------------------

def parse_bool(value: str) -> bool:
    v = str(value).strip().lower()
    if v in {"1", "true", "t", "yes", "y"}:
        return True
    if v in {"0", "false", "f", "no", "n"}:
        return False
    raise SystemExit(f"invalid boolean {value!r} (use y/n or true/false)")


def parse_list_value(value: str) -> list:
    value = value.strip()
    if not value:
        return []
    if value.startswith("[") and value.endswith("]"):
        try:
            parsed = json.loads(value)
            if isinstance(parsed, list):
                return parsed
        except json.JSONDecodeError:
            pass
    return [v.strip() for v in value.split(",") if v.strip()]


def parse_set_clause(clause: str) -> tuple[str, str, str]:
    """Return (op, field, value) where op is '=', '+=', or '-='."""
    for op in ("+=", "-=", "="):
        if op in clause:
            field, value = clause.split(op, 1)
            return op, field.strip(), value
    raise SystemExit(f"invalid --set {clause!r}; use field=value, field+=item, or field-=item")


def parse_record_blob(value: str) -> dict:
    value = value.strip()
    if not value:
        raise SystemExit("empty track_record append")
    if value.startswith("{"):
        rec = json.loads(value)
        if not isinstance(rec, dict):
            raise SystemExit("track_record JSON must be an object")
    else:
        rec = {}
        parts = [p.strip() for p in re.split(r";\s*", value) if p.strip()]
        for part in parts:
            if "=" not in part:
                if "summary" not in rec:
                    rec["summary"] = part
                else:
                    raise SystemExit(f"track_record fragment {part!r} is not key=value")
                continue
            k, v = part.split("=", 1)
            rec[k.strip()] = v.strip()
    if "date" in rec and "date_seen" not in rec:
        rec["date_seen"] = rec.pop("date")
    if "source" in rec and "source_url" not in rec:
        rec["source_url"] = rec.pop("source")
    if "url" in rec and "source_url" not in rec:
        rec["source_url"] = rec.pop("url")
    rec.setdefault("metrics", [])
    rec.setdefault("sample_size", None)
    rec.setdefault("source_url", "")
    rec.setdefault("date_seen", today_iso())
    rec.setdefault("verification", "unverified")
    rec.setdefault("summary", "")
    if not rec["summary"]:
        raise SystemExit("track_record append requires summary")
    if not rec.get("source_url"):
        raise SystemExit("track_record append requires source_url")
    return rec


def coerce_value(field: str, value: str):
    if field in BOOL_FIELDS:
        return parse_bool(value)
    if field in LIST_FIELDS:
        return parse_list_value(value)
    if field in {"github_url", "url"} and value.strip().lower() in {"", "none", "null", "-"}:
        return None if field == "github_url" else ""
    if field == "priority_tier":
        v = value.strip()
        if v not in ALLOWED_TIERS:
            raise SystemExit(f"priority_tier must be one of {sorted(ALLOWED_TIERS)}")
        return v
    return value


def apply_set(entry: dict, clause: str) -> str:
    op, field, value = parse_set_clause(clause)
    if field.startswith("track_record.") and op == "=":
        key = field.split(".", 1)[1]
        tr = primary_track_record(entry)
        if not isinstance(entry.get("track_record"), dict):
            entry["track_record"] = dict(tr)
            tr = entry["track_record"]
        if key == "metrics":
            try:
                tr[key] = json.loads(value) if value.strip().startswith("[") else parse_list_value(value)
            except json.JSONDecodeError as exc:
                raise SystemExit(f"invalid metrics JSON: {exc}") from exc
        elif key == "sample_size" and value.strip().lower() in {"", "none", "null"}:
            tr[key] = None
        else:
            tr[key] = value
        return f"{entry['id']}.{field}={value}"

    if field in {"track_record", "track_record+"} or (field == "track_record" and op == "+="):
        rec = parse_record_blob(value)
        history = list(entry.get("track_record_history") or [])
        history.append(rec)
        entry["track_record_history"] = history
        primary = primary_track_record(entry)
        placeholder = (primary.get("verification") or "").lower() in {"", "not public"} and not (
            primary.get("source_url") or ""
        )
        if placeholder:
            entry["track_record"] = rec
        return f"{entry['id']}: appended track_record ({rec.get('date_seen')} {rec.get('source_url')})"

    if op == "=":
        entry[field] = coerce_value(field, value)
        return f"{entry['id']}.{field} set"
    items = parse_list_value(value)
    cur = list(as_list(entry.get(field)))
    if op == "+=":
        if field not in LIST_FIELDS and not isinstance(entry.get(field), list) and entry.get(field) not in (None, ""):
            raise SystemExit(f"{field} is not a list field; cannot use +=")
        for item in items:
            if item not in cur:
                cur.append(item)
        entry[field] = cur
        return f"{entry['id']}.{field} appended {items}"
    if op == "-=":
        if not isinstance(entry.get(field), list) and field not in LIST_FIELDS:
            raise SystemExit(f"{field} is not a list field; cannot use -=")
        entry[field] = [x for x in cur if x not in items]
        return f"{entry['id']}.{field} removed {items}"
    raise SystemExit(f"unsupported op on {field}")


def cmd_search(args) -> int:
    catalog = load_catalog()
    query = " ".join(args.text).strip()
    hits = search_entries(catalog, query)
    if not hits:
        print(f"no matches for {query!r}")
        return 1
    print(f"{len(hits)} match(es) for {query!r}:")
    for score, e in hits:
        print_entry_line(e, prefix=f"{score:.0f}\t")
    return 0


def cmd_show(args) -> int:
    catalog = load_catalog()
    eid = resolve_id(catalog, args.id)
    show_entry(catalog, entries_by_id(catalog)[eid])
    return 0


def cmd_list(args) -> int:
    catalog = load_catalog()
    pipeline = None
    if args.pipeline:
        pipeline = True
    if args.not_pipeline:
        pipeline = False
    github = None
    if args.github:
        github = True
    if args.no_github:
        github = False
    rows = filter_entries(
        catalog,
        sport=args.sport,
        tier=args.tier,
        market=args.market,
        pipeline=pipeline,
        github=github,
        method=args.method,
        category=args.category,
    )
    tier_rank = {"A": 0, "B": 1, "C": 2, "excluded": 9}
    rows.sort(key=lambda e: (tier_rank.get(e.get("priority_tier") or "C", 5), (e.get("name") or "").lower()))
    print(f"{len(rows)} entr{'y' if len(rows) == 1 else 'ies'}")
    for e in rows:
        print_entry_line(e)
    return 0


def _load_add_payload(args) -> dict:
    payload = {}
    if args.json:
        path = Path(args.json).expanduser()
        if not path.is_absolute():
            if not path.exists() and (ROOT / path).exists():
                path = ROOT / path
        raw = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(raw, list):
            raise SystemExit("add --json must be a single entry object, not a list")
        if isinstance(raw, dict) and "entry" in raw and isinstance(raw["entry"], dict):
            raw = raw["entry"]
        if not isinstance(raw, dict):
            raise SystemExit("add --json must contain an entry object")
        payload.update(raw)
    flag_map = {
        "id": args.id,
        "name": args.name,
        "url": args.url,
        "github_url": args.github_url,
        "access": args.access,
        "methodology": args.methodology,
        "unique_edge": args.unique_edge,
        "scrapeability": args.scrapeability,
        "priority_tier": args.tier,
        "category": args.category,
        "notes": args.notes,
    }
    for k, v in flag_map.items():
        if v is not None:
            payload[k] = v
    if args.handles is not None:
        payload["handles"] = parse_list_value(args.handles)
    if args.sports is not None:
        payload["sports"] = [
            s.strip().upper() if s.strip().upper() in ALLOWED_SPORTS else s.strip()
            for s in parse_list_value(args.sports)
        ]
    if args.market_types is not None:
        payload["market_types"] = parse_list_value(args.market_types)
    if args.output_format is not None:
        payload["output_format"] = parse_list_value(args.output_format)
    if args.pipeline is not None:
        payload["already_in_our_pipeline"] = bool(args.pipeline)
    if payload.get("github_url") in ("", "none", "null"):
        payload["github_url"] = None
    return payload


def cmd_add(args) -> int:
    catalog = load_catalog()
    ensure_schema(catalog)
    payload = _load_add_payload(args)
    if not payload.get("id") or not payload.get("name") or not payload.get("sports"):
        raise SystemExit("add requires --id, --name, and --sports (or a --json file that includes them)")
    eid = payload["id"].strip()
    if not ID_RE.match(eid):
        raise SystemExit(f"id {eid!r} must be a slug (letters, digits, hyphens)")
    if eid in entries_by_id(catalog):
        raise SystemExit(f"entry {eid} already exists (use edit)")
    entry = default_entry(payload)
    entry["id"] = eid
    entry["added_via"] = "cli"
    entry["updated_at"] = now_label()
    entry["handles"] = list(as_list(entry.get("handles")))
    entry["sports"] = list(as_list(entry.get("sports")))
    entry["market_types"] = list(as_list(entry.get("market_types")))
    if isinstance(entry.get("output_format"), str):
        entry["output_format"] = [entry["output_format"]] if entry["output_format"] else []
    entry["output_format"] = list(as_list(entry.get("output_format")))
    if not isinstance(entry.get("already_in_our_pipeline"), bool):
        entry["already_in_our_pipeline"] = parse_bool(str(entry.get("already_in_our_pipeline")))
    if entry.get("priority_tier") not in ALLOWED_TIERS:
        raise SystemExit(f"priority_tier must be one of {sorted(ALLOWED_TIERS)}")
    catalog["entries"].append(entry)
    save_and_rebuild(catalog, [f"**add:** `{eid}` ({entry.get('name')}) via CLI."])
    print(f"added {eid}")
    return 0


def cmd_edit(args) -> int:
    catalog = load_catalog()
    ensure_schema(catalog)
    eid = resolve_id(catalog, args.id)
    entry = entries_by_id(catalog)[eid]
    if not args.set:
        raise SystemExit("edit requires one or more --set field=value")
    changes = []
    for clause in args.set:
        changes.append(apply_set(entry, clause))
    entry["updated_at"] = now_label()
    save_and_rebuild(catalog, [f"**edit:** `{eid}`: " + "; ".join(changes)])
    print(f"edited {eid}")
    for c in changes:
        print(" ", c)
    return 0


def cmd_add_note(args) -> int:
    catalog = load_catalog()
    ensure_schema(catalog)
    eid = resolve_id(catalog, args.id)
    entry = entries_by_id(catalog)[eid]
    text = " ".join(args.text).strip()
    if not text:
        raise SystemExit("add-note requires text")
    note = {"date": today_iso(), "text": text, "added_at": now_label()}
    ctx = list(entry.get("context_notes") or [])
    ctx.append(note)
    entry["context_notes"] = ctx
    entry["updated_at"] = now_label()
    save_and_rebuild(catalog, [f"**add-note:** `{eid}` ({today_iso()}): {text}"])
    print(f"noted {eid}: {today_iso()}: {text}")
    return 0


def cmd_add_dataset(args) -> int:
    catalog = load_catalog()
    ensure_schema(catalog)
    did = (args.id or "").strip()
    if not did:
        base = re.sub(r"[^a-z0-9]+", "-", (args.name or "").lower()).strip("-")
        did = base or f"dataset-{today_iso()}"
    if not ID_RE.match(did):
        raise SystemExit(f"dataset id {did!r} must be a slug (letters, digits, hyphens)")
    if did in datasets_by_id(catalog):
        raise SystemExit(f"dataset {did} already exists")
    if not (args.name or "").strip() or not (args.description or "").strip():
        raise SystemExit("add-dataset requires --name and --description")
    path_or_url = args.path_or_url or args.path or args.url
    if not path_or_url:
        raise SystemExit("add-dataset requires --path, --url, or --path-or-url")
    linked = parse_list_value(args.entries or "")
    known = entries_by_id(catalog)
    missing = [i for i in linked if i not in known]
    if missing:
        raise SystemExit(f"unknown linked entry ids: {missing}")
    sport = args.sport
    if sport and "," in sport:
        sport = [
            s.strip().upper() if s.strip().upper() in ALLOWED_SPORTS else s.strip()
            for s in sport.split(",")
            if s.strip()
        ]
    elif sport:
        sport = sport.strip().upper() if sport.strip().upper() in ALLOWED_SPORTS else sport.strip()
    ds = {
        "id": did,
        "name": args.name.strip(),
        "description": args.description.strip(),
        "sport": sport or "",
        "path_or_url": path_or_url,
        "linked_entry_ids": linked,
        "added": now_label(),
    }
    catalog.setdefault("datasets", []).append(ds)
    save_and_rebuild(
        catalog,
        [f"**add-dataset:** `{did}` ({ds['name']}) → {path_or_url} (linked: {', '.join(linked) or '—'})."],
    )
    print(f"added dataset {did}")
    return 0


def cmd_remove(args) -> int:
    catalog = load_catalog()
    ensure_schema(catalog)
    eid = resolve_id(catalog, args.id)
    if not args.yes:
        raise SystemExit(f"refusing to remove {eid} without --yes")
    catalog["entries"] = [e for e in catalog["entries"] if e["id"] != eid]
    for d in catalog.get("datasets") or []:
        if eid in (d.get("linked_entry_ids") or []):
            d["linked_entry_ids"] = [i for i in d["linked_entry_ids"] if i != eid]
    save_and_rebuild(catalog, [f"**remove:** `{eid}`."])
    print(f"removed {eid}")
    return 0


def cmd_remove_dataset(args) -> int:
    catalog = load_catalog()
    ensure_schema(catalog)
    did = (args.id or "").strip()
    if did not in datasets_by_id(catalog):
        raise SystemExit(f"unknown dataset {did!r}")
    if not args.yes:
        raise SystemExit(f"refusing to remove dataset {did} without --yes")
    catalog["datasets"] = [d for d in catalog["datasets"] if d["id"] != did]
    save_and_rebuild(catalog, [f"**remove-dataset:** `{did}`."])
    print(f"removed dataset {did}")
    return 0


def cmd_rebuild(args) -> int:
    catalog = load_catalog()
    changes = ensure_schema(catalog)
    if args.note:
        changes.append(args.note)
    if not changes:
        changes.append("**rebuild:** derived files regenerated from catalog.json.")
    dest = save_and_rebuild(catalog, changes, backup=not args.no_backup)
    errors = validate_catalog(load_catalog())
    if errors:
        raise SystemExit("post-rebuild validation failed:\n- " + "\n- ".join(errors))
    c = catalog.get("counts") or {}
    print(f"rebuilt catalog.json + derived files ({c.get('entries_total')} entries, {c.get('datasets')} datasets)")
    if dest:
        print(f"backup {dest}")
    return 0


def cmd_validate(args) -> int:
    catalog = load_catalog()
    errors = validate_catalog(catalog)
    if errors:
        print(f"{len(errors)} error(s):")
        for e in errors:
            print("-", e)
        return 1
    c = catalog.get("counts") or {}
    print(
        f"ok  schema_version={catalog.get('schema_version')}  "
        f"entries={len(catalog.get('entries') or [])}  "
        f"datasets={len(catalog.get('datasets') or [])}  "
        f"generated={catalog.get('generated')}"
    )
    if c:
        print(
            f"    pipeline={c.get('already_in_our_pipeline')}  "
            f"github={c.get('with_github')}  per_sport={c.get('per_sport')}"
        )
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="catalog_cli.py",
        description="Search, show, edit, and rebuild the sports-model catalog (catalog.json is canonical).",
    )
    sub = p.add_subparsers(dest="cmd", required=True)

    sp = sub.add_parser("search", help="Fuzzy search over name, handles, methodology, sport, and related fields")
    sp.add_argument("text", nargs="+", help="Search text")
    sp.set_defaults(func=cmd_search)

    sp = sub.add_parser("show", help="Print one entry (id, handle, URL, or unique prefix)")
    sp.add_argument("id", help="Entry id, handle, URL, or unique prefix")
    sp.set_defaults(func=cmd_show)

    sp = sub.add_parser("list", help="List entries with optional filters")
    sp.add_argument("--sport", help="NFL, NBA, NHL, CFB, or CBB")
    sp.add_argument("--tier", help="A, B, C, or excluded")
    sp.add_argument("--market", help="sides, totals, props, or futures")
    sp.add_argument("--method", help="Elo, regression, sim, ML, ratings, market-adjusted, or other")
    sp.add_argument("--category", help="model, data_platform, tracker, ...")
    sp.add_argument("--pipeline", action="store_true", help="Only entries already in our pipeline")
    sp.add_argument("--not-pipeline", action="store_true")
    sp.add_argument("--github", action="store_true", help="Only entries with a GitHub repo")
    sp.add_argument("--no-github", action="store_true")
    sp.set_defaults(func=cmd_list)

    sp = sub.add_parser("add", help="Add an entry from flags or a --json file")
    sp.add_argument("--json", dest="json", help="Path to a JSON file with one entry object")
    sp.add_argument("--id")
    sp.add_argument("--name")
    sp.add_argument("--sports", help="Comma-separated, e.g. NFL,NBA")
    sp.add_argument("--handles", help="Comma-separated, without required @")
    sp.add_argument("--url")
    sp.add_argument("--github-url", dest="github_url")
    sp.add_argument("--market-types", dest="market_types", help="Comma-separated: sides,totals,props")
    sp.add_argument("--access")
    sp.add_argument("--output-format", dest="output_format")
    sp.add_argument("--methodology")
    sp.add_argument("--unique-edge", dest="unique_edge")
    sp.add_argument("--scrapeability")
    sp.add_argument("--tier", dest="tier", default=None)
    sp.add_argument("--category")
    sp.add_argument("--notes")
    sp.add_argument("--pipeline", action="store_true", default=None)
    sp.set_defaults(func=cmd_add)

    sp = sub.add_parser("edit", help="Edit fields on an entry")
    sp.add_argument("id")
    sp.add_argument(
        "--set",
        action="append",
        default=[],
        help=(
            "field=value, field+=item, field-=item, track_record.summary=..., "
            "or track_record+=summary=...;source_url=...;date_seen=YYYY-MM-DD"
        ),
    )
    sp.set_defaults(func=cmd_edit)

    sp = sub.add_parser("add-note", help="Append a dated context note to an entry")
    sp.add_argument("id")
    sp.add_argument("text", nargs="+")
    sp.set_defaults(func=cmd_add_note)

    sp = sub.add_parser("add-dataset", help="Register a dataset, file, or URL and link it to entries")
    sp.add_argument("--id", help="Slug id (default: slugged --name)")
    sp.add_argument("--name", required=True)
    sp.add_argument("--description", required=True)
    sp.add_argument("--sport", help="NFL, NBA, NHL, CFB, CBB, or a comma-separated list")
    sp.add_argument("--path-or-url", dest="path_or_url")
    sp.add_argument("--path")
    sp.add_argument("--url")
    sp.add_argument("--entries", help="Comma-separated entry ids to link")
    sp.set_defaults(func=cmd_add_dataset)

    sp = sub.add_parser("remove", help="Delete an entry (requires --yes)")
    sp.add_argument("id")
    sp.add_argument("--yes", action="store_true")
    sp.set_defaults(func=cmd_remove)

    sp = sub.add_parser("remove-dataset", help="Delete a dataset (requires --yes)")
    sp.add_argument("id")
    sp.add_argument("--yes", action="store_true")
    sp.set_defaults(func=cmd_remove_dataset)

    sp = sub.add_parser("rebuild", help="Validate catalog.json and regenerate csv/xlsx/CATALOG.md/INDEX.md")
    sp.add_argument("--no-backup", action="store_true", help="Skip the history/ snapshot")
    sp.add_argument("--note", help="Optional changelog line")
    sp.set_defaults(func=cmd_rebuild)

    sp = sub.add_parser("validate", help="Validate catalog.json without writing")
    sp.set_defaults(func=cmd_validate)

    return p


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
