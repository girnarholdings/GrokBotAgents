from __future__ import annotations

import html as htmlmod
import json
import re
from datetime import datetime, timezone
from typing import Optional

# Common team aliases -> official abbreviation used in game_id
ALIASES = {
    "GB": "GB", "GREEN BAY": "GB", "PACKERS": "GB",
    "LA": "LAR", "LAR": "LAR", "LOS ANGELES RAMS": "LAR", "RAMS": "LAR", "L.A. RAMS": "LAR",
    "LAC": "LAC", "CHARGERS": "LAC", "LOS ANGELES CHARGERS": "LAC",
    "CHI": "CHI", "CHICAGO": "CHI", "BEARS": "CHI",
    "DET": "DET", "DETROIT": "DET", "LIONS": "DET",
    "PHI": "PHI", "PHILADELPHIA": "PHI", "EAGLES": "PHI",
    "DAL": "DAL", "DALLAS": "DAL", "COWBOYS": "DAL",
    "KC": "KC", "KANSAS CITY": "KC", "CHIEFS": "KC",
    "BUF": "BUF", "BUFFALO": "BUF", "BILLS": "BUF",
    "SF": "SF", "SAN FRANCISCO": "SF", "49ERS": "SF",
    "MIN": "MIN", "MINNESOTA": "MIN", "VIKINGS": "MIN",
    "NO": "NO", "NEW ORLEANS": "NO", "SAINTS": "NO",
    "ATL": "ATL", "ATLANTA": "ATL", "FALCONS": "ATL",
    "TB": "TB", "TAMPA BAY": "TB", "BUCCANEERS": "TB", "BUCS": "TB",
    "CAR": "CAR", "CAROLINA": "CAR", "PANTHERS": "CAR",
    "NYG": "NYG", "GIANTS": "NYG", "NEW YORK GIANTS": "NYG",
    "NYJ": "NYJ", "JETS": "NYJ", "NEW YORK JETS": "NYJ",
    "NE": "NE", "NEW ENGLAND": "NE", "PATRIOTS": "NE",
    "MIA": "MIA", "MIAMI": "MIA", "DOLPHINS": "MIA",
    "BAL": "BAL", "BALTIMORE": "BAL", "RAVENS": "BAL",
    "PIT": "PIT", "PITTSBURGH": "PIT", "STEELERS": "PIT",
    "CIN": "CIN", "CINCINNATI": "CIN", "BENGALS": "CIN",
    "CLE": "CLE", "CLEVELAND": "CLE", "BROWNS": "CLE",
    "HOU": "HOU", "HOUSTON": "HOU", "TEXANS": "HOU",
    "IND": "IND", "INDIANAPOLIS": "IND", "COLTS": "IND",
    "JAX": "JAX", "JAC": "JAX", "JACKSONVILLE": "JAX", "JAGUARS": "JAX",
    "TEN": "TEN", "TENNESSEE": "TEN", "TITANS": "TEN",
    "DEN": "DEN", "DENVER": "DEN", "BRONCOS": "DEN",
    "LV": "LV", "LAS VEGAS": "LV", "RAIDERS": "LV", "OAK": "LV",
    "ARI": "ARI", "ARIZONA": "ARI", "CARDINALS": "ARI",
    "SEA": "SEA", "SEATTLE": "SEA", "SEAHAWKS": "SEA",
    "WAS": "WAS", "WASHINGTON": "WAS", "COMMANDERS": "WAS", "WSH": "WAS",
}


def now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def team(s: str) -> Optional[str]:
    if not s:
        return None
    t = re.sub(r"\s+", " ", s).strip().upper()
    if t in ALIASES:
        return ALIASES[t]
    # last token (nickname)
    last = t.split()[-1]
    return ALIASES.get(last) or ALIASES.get(t)


def game_id(away: str, home: str) -> str:
    return f"{team(away) or away}@{team(home) or home}"


def html_to_text(s: str) -> str:
    t = re.sub(r"<script.*?</script>|<style.*?</style>", "", s, flags=re.S)
    t = htmlmod.unescape(re.sub(r"<[^>]+>", "|", t))
    return re.sub(r"\s*\|[\s|]*", "|", t)


def american_int(s) -> Optional[int]:
    if s is None or s == "":
        return None
    if isinstance(s, (int, float)):
        return int(s)
    m = re.search(r"([+-]?\d+)", str(s).replace("−", "-").replace("–", "-"))
    return int(m.group(1)) if m else None


def extract_json_objects(text: str, start_re: str):
    dec = json.JSONDecoder(strict=False)
    out = []
    for m in re.finditer(start_re, text):
        try:
            o, _ = dec.raw_decode(text, m.start())
            out.append(o)
        except Exception:
            continue
    return out
