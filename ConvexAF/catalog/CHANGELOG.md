# Catalog changelog

Changes to the model catalog knowledge base (`catalog.json` is canonical). Times are America/New_York.

## 2026-11-30 3:17 PM ET

- **self-test:** add/edit/add-note/add-dataset/remove were exercised with temporary test-kb-entry / test-kb-json / test-kb-dataset, then removed. The 81 original entries are unchanged.
- **backup:** `history/catalog-20261130-151753.json`
- **rebuild:** regenerated catalog.csv, catalog.xlsx, CATALOG.md, INDEX.md from catalog.json.

## 2026-11-30 3:17 PM ET

- **remove-dataset:** `test-kb-dataset`.
- **backup:** `history/catalog-20261130-151727-2.json`
- **rebuild:** regenerated catalog.csv, catalog.xlsx, CATALOG.md, INDEX.md from catalog.json.

## 2026-11-30 3:17 PM ET

- **remove:** `test-kb-entry`.
- **backup:** `history/catalog-20261130-151727.json`
- **rebuild:** regenerated catalog.csv, catalog.xlsx, CATALOG.md, INDEX.md from catalog.json.

## 2026-11-30 3:17 PM ET

- **remove:** `test-kb-json`.
- **backup:** `history/catalog-20261130-151726-2.json`
- **rebuild:** regenerated catalog.csv, catalog.xlsx, CATALOG.md, INDEX.md from catalog.json.

## 2026-11-30 3:17 PM ET

- **add:** `test-kb-json` (TEST KB JSON Entry) via CLI.
- **backup:** `history/catalog-20261130-151726.json`
- **rebuild:** regenerated catalog.csv, catalog.xlsx, CATALOG.md, INDEX.md from catalog.json.

## 2026-11-30 3:17 PM ET

- **test:** mid-test rebuild while test-kb-entry is present (will be removed).
- **backup:** `history/catalog-20261130-151720.json`
- **rebuild:** regenerated catalog.csv, catalog.xlsx, CATALOG.md, INDEX.md from catalog.json.

## 2026-11-30 3:17 PM ET

- **add-dataset:** `test-kb-dataset` (TEST dataset) → https://example.com/data.csv (linked: test-kb-entry, nfelo).
- **backup:** `history/catalog-20261130-151719-2.json`
- **rebuild:** regenerated catalog.csv, catalog.xlsx, CATALOG.md, INDEX.md from catalog.json.

## 2026-11-30 3:17 PM ET

- **edit:** `test-kb-entry`: test-kb-entry: appended track_record (2026-11-30 https://example.com/r)
- **backup:** `history/catalog-20261130-151719.json`
- **rebuild:** regenerated catalog.csv, catalog.xlsx, CATALOG.md, INDEX.md from catalog.json.

## 2026-11-30 3:17 PM ET

- **add-note:** `test-kb-entry` (2026-11-30): Temporary test note, please ignore.
- **backup:** `history/catalog-20261130-151718-3.json`
- **rebuild:** regenerated catalog.csv, catalog.xlsx, CATALOG.md, INDEX.md from catalog.json.

## 2026-11-30 3:17 PM ET

- **edit:** `test-kb-entry`: test-kb-entry.unique_edge set; test-kb-entry.handles appended ['alias2']; test-kb-entry.sports appended ['NBA']
- **backup:** `history/catalog-20261130-151718-2.json`
- **rebuild:** regenerated catalog.csv, catalog.xlsx, CATALOG.md, INDEX.md from catalog.json.

## 2026-11-30 3:17 PM ET

- **add:** `test-kb-entry` (TEST KB Entry) via CLI.
- **backup:** `history/catalog-20261130-151718.json`
- **rebuild:** regenerated catalog.csv, catalog.xlsx, CATALOG.md, INDEX.md from catalog.json.

## 2026-11-30 3:16 PM ET

- **schema:** set schema_version to 1.1.
- **schema:** added top-level `datasets` array.
- **index:** catalog is now an indexed, editable knowledge base (INDEX.md, catalog_cli.py, CHANGELOG.md, history/ backups).
- **backup:** `history/catalog-20261130-151650.json`
- **rebuild:** regenerated catalog.csv, catalog.xlsx, CATALOG.md, INDEX.md from catalog.json.

