from datetime import datetime
from zoneinfo import ZoneInfo

ET = ZoneInfo("America/New_York")
GENERATED = datetime.now(ET).strftime("%Y-%m-%d %-I:%M %p ET")
SEEN = "2026-11-28"
SEEN_NBA_AUDIT = "2026-11-22"
SEEN_CFBPICKER = "2026-11-25"
CFBPICKER = "https://public.tableau.com/app/profile/andrew.percival/viz/CFBPicker/Standings"
NFELO_PERF = "https://www.nfeloapp.com/games/nfl-model-performance/"
SAM_NBA = "https://samthemodelman.smmodel.workers.dev/nba/record.html"
SAM_NFL = "https://samthemodelman.smmodel.workers.dev/nfl/record.html"
SAM_HOME = "https://samthemodelman.smmodel.workers.dev/index.html"
PE_NBA = "https://predictionengine.app/nba-performance"

def rec(summary, source_url, date_seen, verification, sample_size=None, metrics=None):
    return {
        "summary": summary,
        "metrics": metrics or [],
        "sample_size": sample_size,
        "source_url": source_url,
        "date_seen": date_seen,
        "verification": verification,
    }

def E(**kw):
    kw.setdefault("handles", [])
    kw.setdefault("github_url", None)
    kw.setdefault("notes", "")
    kw.setdefault("category", "model")
    kw.setdefault("market_types", [])
    return kw
