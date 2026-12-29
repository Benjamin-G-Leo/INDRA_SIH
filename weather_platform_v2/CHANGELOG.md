# Changelog

## Pass 8 - automatic refresh
- **Added:** GitHub Actions workflow that runs the live update every 30 minutes without IMD and pushes the data file
  (`.github/workflows/live-update.yml`); `update_live.py --no-imd` to skip IMD entirely.
- **Added:** six newspapers' own RSS feeds beside Google News (which refuses GitHub's servers); a failing feed is
  skipped, and newspaper headlines are kept only if they name a hazard. 61 Python tests.

## Pass 7 - official alerts and news beside IMD
- **Added:** `feeds.py` - NDMA SACHET alerts (state disaster authorities, IMD centres), USGS earthquakes and Google News
  disaster headlines, none needing an API key. SACHET and USGS become official records; headlines become public reports
  that the existing filters clean and the export links to official records. Raw copies kept; SACHET files fetched once.
- **Added:** hazards Avalanche, Landslide, Earthquake and Tsunami (keywords in English and Hindi); "J&K" / "J-K" are
  recognised in text; news-style impact words (dead, trapped, disrupts ...) count towards relevance; "goes viral"
  stories do not.
- **Changed:** `update_live.py` publishes whatever sources are fresh, so an IMD failure no longer stops the update; the
  export and dashboard name the real issuer (IMD, SACHET, USGS) instead of always "IMD"; an incident takes a district
  only when most of its reports agree on it.
- **Security:** outside XML is parsed with `defusedxml`; unsafe or broken files are skipped, not fatal.
- 58 Python tests (13 new) and 20 dashboard tests.
- **Dashboard fixes (same day):** state-wide incidents (no single district) could not be opened from the incident
  panel, the "Reports by source" donut drew nothing when one source had every report, the trend chart's y-axis labels
  did not match its scale, average confidence counted official-only incidents (no AI score) as 0%, and the consensus
  level followed model confidence instead of the number of independent platforms. README screenshots retaken from
  the live data. 23 dashboard tests.

## Pass 6 - live-only codebase, settings for AWS
- **Changed:** main now holds only the live version (Varsha's "INDRA SIH ver 1"): the synthetic data generator, sample
  CSVs, hand-written test set, System Health panel, demo KPI changes and the old `weather_platform/` folder are removed
  (still in git history and on the frozen `showcase` branch). `ingest.py` refuses to run without real input files.
- **Added:** `.env.example` templates; automatic IMD login from `IMD_EMAIL` / `IMD_PASSWORD` when no valid token is left,
  with one retry when IMD rejects a token; optional S3 upload of the dashboard file (`INDRA_S3_BUCKET`, boto3);
  AWS setup guide in the README. 45 tests.
- **Fixed:** `export_dashboard.py`'s missing-database message pointed at a command that no longer works on its own.

## Pass 5 - live status, not old records
- **Fixed:** the hosted dashboard showed the 29 Oct synthetic sample (incidents dated 2022-2025, labelled IMD-verified)
  under FRESH / LIVE badges that only meant "file re-read". It now shows today's live IMD data.
- **Added:** stale-data guards - station readings older than 6 h dropped, temperature reports valid for their IMD day
  only, finished warning days dropped, no publishing of a snapshot older than 6 h, empty all-clear dataset on quiet days;
  `dataAsOf` in the dataset; dashboard freshness (FRESH / STALE DATA / SAMPLE DATA) and "Last updated" now use the data's
  own time; the map's LIVE label follows it; the alert stream opens on the most severe level that has alerts.
- **Fixed:** capitalised IMD station names (DHUBRI); `datetime.utcnow()` deprecation. 41 Python + 18 dashboard tests.

## Pass 4 - live IMD API
- **Added:** `imd_client.py` (key + JWT auth, clear errors for key/token/IP problems, raw snapshots), `imd_live.py`
  (district warnings -> pipeline rows), `update_live.py` (fetch -> clean -> dashboard), 6 tests on documented samples.
- **Changed:** official IMD rows keep district names the gazetteer lacks; `export_dashboard.py --imd-only` shows
  IMD warnings with no matching posts as incidents; the dashboard accepts non-synthetic data and labels these
  incidents "IMD / official warning" instead of an AI score.
- **Fixed (review):** a network failure crashed the whole fetch; an expired `IMD_JWT` in `.env` hid a fresh login;
  hex colour codes dropped real warnings under a wrong "unknown code" reason; day-1 warnings looked valid before they
  were issued; 9 states/UTs (North-East, Andaman & Nicobar, Puducherry, Chandigarh, Lakshadweep, Dadra/Daman) were
  rejected as unknown locations. 4 regression tests added (29 total).
- **Live (24 Dec 2026):** connected with key + token. Warning endpoints return HTTP 500 from IMD, so added a station
  observation converter (`current_wx` + `cityforecastloc`; weather codes, rainfall, temperature departures). First
  live run: 14 hazardous observations -> 13 incidents (dense fog in 7 states, hail at Mukteshwar).
- **Fixed:** IMD spellings Chhatisgarh, Uttrakhand, Ladakh UT, Diu; `0.0 / 0.0` temperature placeholders; IMD portal
  tokens keep `exp` in their first part; tests read the developer's real `.env`; live runs were scored against
  generator ground truth ("genuine records wrongly rejected"). 35 tests.

## Pass 3 - more realistic data + fixes
- **Generator:** ~45% of genuine posts now use extra phrasings, ~12% describe the event with NO hazard keyword (only ML can label
  them), ~8% are vague / sarcastic / questions / forecasts / mixed-hazard. Added SMS short-forms, 3 typo kinds, 8 weather-word
  non-events (hard negatives) and 2% annotator label noise (`hazard_label` can be wrong; true value in `_gt_hazard`).
- **Fixed eval:** duplicates are scored per original/copy pair (`_gt_dup_of`), so keeping the copy instead of the original is no
  longer counted as a lost genuine record. `genuine_lost` ignores dedupe decisions.
- **Lexicons:** extra impact cues and non-event phrases (trip planning, throwback, nickname ...).
- **Repo:** removed the accidental nested copy `weather_platform/weather_platform/`, added `.gitignore`, db file untracked.
- Rule tagger coverage is now ~90% (was 98%): the rest is the ML model's job.

## Pass 2 - robustness fixes + regression tests
- **Fixed:** Hinglish "gaya" ("went/happened"), "puri" (food) and "surat" (face) were read as the cities Gaya, Puri, Surat,
  giving wrong state/district and inflating relevance. They now count only when Capitalised in mixed-case text.
- **Fixed crash:** a feed with a missing/blank `record_id` raised `KeyError`. Such rows are now rejected as `missing_record_id`.
- **Fixed crash:** re-ingesting a corrected record with an existing `record_id` (or a repeated id inside one file) raised
  `IntegrityError` and aborted the whole run. Now logged to `rejected_records` as `record_id_conflict`; the first version is kept.
- **Changed:** raw rows carry a private `_raw_id`, so lineage is correct even when ids are missing or repeated.
- **Added:** `tests/test_pipeline.py` (15 tests: parsing, units, geography, language, hashtags, spam, relevance,
  near-duplicates, ingest edge cases). Run `python -m unittest discover -s tests -v`.

## Pass 1 - first debug pass
- Generator: day-max temperature could be below night-min.
- Tagger: concatenated hashtags, "Thunder, lightning", "lifting loose dust", weak single cues.
- Language: any real Devanagari content now marks a post Hindi.
- Earlier: duplicate timestamp ties, "market" as negative context, over-broad impact cues, near-duplicate numbers/district
  rule, pressure jitter.

## Known open items
- MySQL path untested (no server in the build environment).
- Dedupe compares only within one run, not against earlier batches.
- Corrected IMD bulletins are not applied as updates (first version wins).
