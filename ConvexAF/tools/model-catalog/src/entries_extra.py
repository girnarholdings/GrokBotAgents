from schema import E, rec, SEEN

def entries():
    return [
E(id="nba-api", name="nba_api (swar)",
  handles=[], url="https://github.com/swar/nba_api",
  github_url="https://github.com/swar/nba_api",
  sports=["NBA"], market_types=[],
  access="free", output_format=["Python package"],
  methodology="Community Python client for stats.nba.com and related NBA endpoints (box, PBP, tracking when available). Data client, not a prediction model.",
  unique_edge="The usual Python path onto official NBA stats. Cloud IPs are often blocked; pair with hoopR dumps.",
  track_record=rec("Client library, not a betting model.", "https://github.com/swar/nba_api", SEEN, "n/a (data/model platform)"),
  scrapeability="works locally; often blocked from cloud IPs", already_in_our_pipeline=False, priority_tier="A", category="data_platform"),

E(id="nfldata", name="nflverse/nfldata",
  handles=[], url="https://github.com/nflverse/nfldata",
  github_url="https://github.com/nflverse/nfldata",
  sports=["NFL"], market_types=[],
  access="free", output_format=["GitHub data"],
  methodology="Companion nflverse data/code repo (actively pushed). Related to the nflverse-data release pipeline.",
  unique_edge="Supporting data/code next to nflverse-data releases.",
  track_record=rec("Data repo, not a prediction model.", "https://github.com/nflverse/nfldata", SEEN, "n/a (data/model platform)"),
  scrapeability="works (GitHub)", already_in_our_pipeline=False, priority_tier="B", category="data_platform"),
    ]
