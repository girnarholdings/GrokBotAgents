#!/usr/bin/env python3
"""X sweep for a slate (added 2026-11-30). Public reads only — never posts.

Step 1  queries:  python3 scripts/x_sweep.py queries <date> <AWAY@HOME> [hours]
        -> prints search_posts_all argument JSON batches (from: handle groups AND matchup keywords)
           built from manual/x_handles.json (catalog NFL/CFB handles + BetBoltWatch list + trusted list).
        The agent runs each batch through the `x` MCP search_posts_all tool with write_to_file,
        and copies the result paths into runs/<date>/x_sweep_files.txt (one per line).
Step 2  parse:    python3 scripts/x_sweep.py parse <date> <AWAY@HOME>
        -> runs/<date>/x_sweep_posts.json (every matching post, ET time, URL) and lists silent handles.
Step 3  the agent reads x_sweep_posts.json, writes the extracted picks to runs/<date>/x_picks.json
        ([{pick, market, side, account, url, posted_et, stated_edge}]), then:
          python3 scripts/x_sweep.py alpha <date>
        -> runs/<date>/X_ALPHA.md (pick, # accounts, which, freshness, matches-model-consensus column).
"""
from __future__ import annotations
import json, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path("/workspace/nfl-models")
ET = ZoneInfo("America/New_York")
TEAM_KW = {"CAR": ["Panthers", "Carolina", "#KeepPounding"], "TB": ["Buccaneers", "Bucs", "Tampa", "#GoBucs"],
          "KC": ["Chiefs", "Kansas City", "#ChiefsKingdom"], "LAR": ["Rams", "#RamsHouse"]}


def handles():
    hs = json.loads((ROOT / "manual" / "x_handles.json").read_text())
    seen, out = set(), []
    for h in hs:
        if h.lower() not in seen:
            seen.add(h.lower()); out.append(h)
    return out


def queries(date, gid, hours=5):
    a, h = gid.split("@")
    kw = TEAM_KW.get(a, [a]) + TEAM_KW.get(h, [h]) + ["MNF", f"#{a}vs{h}"]
    kwf = ROOT / "manual" / f"x_keywords_{a}{h}.json"   # optional player names / prop terms for this game
    if kwf.exists():
        kw += json.loads(kwf.read_text())
    kwq = "(" + " OR ".join(f'"{k}"' if " " in k else k for k in kw) + ")"
    hs = handles()
    batches, cur = [], []
    for x in hs:
        trial = cur + [x]
        q = "(" + " OR ".join(f"from:{y}" for y in trial) + f") {kwq} -is:retweet"
        if len(q) > 1000:
            batches.append(cur); cur = [x]
        else:
            cur = trial
    if cur:
        batches.append(cur)
    start = (datetime.now(timezone.utc) - timedelta(hours=hours)).strftime("%Y-%m-%dT%H:%M:%SZ")
    out = []
    for b in batches:
        out.append({"query": "(" + " OR ".join(f"from:{y}" for y in b) + f") {kwq} -is:retweet",
                    "start_time": start, "max_results": 100, "sort_order": "recency",
                    "tweet.fields": ["created_at", "author_id", "note_tweet"], "expansions": ["author_id"],
                    "user.fields": ["username"]})
    return out


def _load(path):
    raw = Path(path).read_text()
    i = raw.find("{")
    return json.loads(raw[i:raw.rfind("}") + 1])


def et(iso):
    return datetime.fromisoformat(iso.replace("Z", "+00:00")).astimezone(ET).strftime("%-I:%M %p ET")


def parse(date, gid):
    files = (ROOT / "runs" / date / "x_sweep_files.txt").read_text().split()
    posts, seen = [], set()
    for f in files:
        d = _load(f)
        users = {u["id"]: u["username"] for u in d.get("includes", {}).get("users", [])}
        for p in d.get("data", []):
            if p["id"] in seen:
                continue
            seen.add(p["id"])
            u = users.get(p["author_id"], p["author_id"])
            text = (p.get("note_tweet") or {}).get("text") or p["text"]
            posts.append({"account": u, "id": p["id"], "created_at": p["created_at"], "posted_et": et(p["created_at"]),
                          "url": f"https://x.com/{u}/status/{p['id']}", "text": text})
    posts.sort(key=lambda x: x["created_at"], reverse=True)
    active = {p["account"].lower() for p in posts}
    silent = [h for h in handles() if h.lower() not in active]
    out = {"date": date, "game": gid, "posts": posts, "silent": silent}
    (ROOT / "runs" / date / "x_sweep_posts.json").write_text(json.dumps(out, indent=1))
    return out


def alpha(date):
    picks = json.loads((ROOT / "runs" / date / "x_picks.json").read_text())
    groups = {}
    for p in picks:
        groups.setdefault(p["pick"], []).append(p)
    rows = sorted(groups.items(), key=lambda kv: -len({x["account"] for x in kv[1]}))
    md = ["| Pick | # accounts | Accounts (time ET) | Stated edge | Matches model consensus? |", "| --- | ---: | --- | --- | --- |"]
    for pick, ps in rows:
        accts = sorted({x["account"] for x in ps})
        who = "; ".join(f"[{x['account']}]({x['url']}) {x['posted_et']}" for x in ps)
        edge = "; ".join(x.get("stated_edge") or "" for x in ps if x.get("stated_edge"))
        md.append(f"| {pick} | {len(accts)} | {who} | {edge or '—'} | {ps[0].get('matches_models', '?')} |")
    (ROOT / "runs" / date / "X_ALPHA.md").write_text("\n".join(md) + "\n")
    return md


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "queries":
        hrs = float(sys.argv[4]) if len(sys.argv) > 4 else 5
        print(json.dumps(queries(sys.argv[2], sys.argv[3], hrs), indent=1))
    elif cmd == "parse":
        o = parse(sys.argv[2], sys.argv[3])
        print(len(o["posts"]), "posts; silent:", o["silent"])
    elif cmd == "alpha":
        print("\n".join(alpha(sys.argv[2])))
