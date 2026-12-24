# India Weather & Disaster Platform: sample dataset + ingestion layer

Python 3.10+. SQLite works with no setup; MySQL needs `pip install pymysql`.

## Run (Windows PowerShell)
```powershell
py -m venv .venv ; .\.venv\Scripts\Activate.ps1
python generate_dataset.py                          # data/imd_records.csv (2000) + data/public_records.csv (3000)
python ingest.py --reset --export data\clean        # SQLite: weather_platform.db
pip install pymysql
python ingest.py --reset --db "mysql://root:YourPassword@localhost:3306/weather_platform"
```
Special characters in the password must be URL-encoded (`@` -> `%40`). The database is created if missing.
Re-running without `--reset` is idempotent: already-landed rows are skipped by content hash.

## Pipeline (ingest.py -> processing.py)
1. **Landing**: every raw payload is stored untouched in `raw_records` (hash-deduplicated, replayable).
2. **Parse**: 5 timestamp formats (+epoch, IST/UTC) -> UTC; units (F/K -> C, cm -> mm, kt and m/s -> km/h);
   hazard-name aliases -> 23 canonical hazards; state/district aliases (Orissa, Bangalore, UP ...) -> canonical;
   missing/invalid coordinates -> district centroid; place extracted from text when location fields are blank.
3. **Validate**: physical range checks (bad values nulled and flagged in `qc_flags`), India bounding box,
   metric-vs-hazard consistency flag (`metrics_consistent`).
4. **Text clean (public)**: HTML unescape, NFKC, URLs/@mentions/emoji stripped, RT/"Forwarded" detected,
   language tag (en / hi / hi-Latn).
5. **Spam filter**: shorteners, promo/scam phrases, phone numbers, hashtag/caps/emoji/punctuation bursts,
   follower-vs-share anomalies; additive score, threshold 3.
6. **Irrelevance filter**: weather lexicon (English/Hinglish/Hindi) + impact cues + location vs figurative or
   entertainment contexts (cricket, movies, songs, stocks ...). Weak posts are kept as `low_signal`.
7. **Dedupe**: IMD re-issued bulletins; public exact / repost / near-duplicate (token + char-trigram Jaccard,
   same numbers, compatible location, +/-1 day). Survivor keeps `duplicate_count`.
8. **Categorise**: rule-based multilingual hazard tagger (`hazard_rule`, score, confidence); rainfall class
   resolved from mm values. Posts it can't tag are left for your ML model.
9. **Score**: `corroboration_count` (other handles, same state + hazard, +/-3 h) and `credibility` (0-1).
10. **Split**: 70/15/15 train/val/test **by event_id** (no leakage between linked IMD and public rows).
11. **Load**: `imd_clean`, `public_clean`, `rejected_records` (stage, reason, duplicate_of), `pipeline_runs`.

To go real-time, replace `read_csv()` in `ingest.py` with a Kafka consumer or API poller; steps 2-9 operate on dicts.

## Tests and re-runs
`python -m unittest discover -s tests -v` runs 15 regression tests (no database server needed).
A `record_id` that already exists (earlier run, or repeated in one file) is kept as first loaded and the later version is
logged in `rejected_records` with reason `record_id_conflict`. See CHANGELOG.md.

## Dataset notes
* 5000 raw rows are deliberately noisy: ~6% spam, ~7% irrelevant, ~10% duplicates/reposts, ~3% resent IMD
  bulletins, messy formats, typos, Hinglish and Hindi text. Expect about 4250 clean rows after processing.
* `event_id` links IMD and public rows; `hazard_label` is the ML target; `_gt_noise` is ground truth used only
  by the evaluation printout (it never influences a filter decision).
* Synthetic data: values follow IMD-style thresholds but are not real observations.

## ML hazard classifier (train_classifier.py)
```powershell
pip install -r requirements.txt
python ingest.py --reset          # fills the database
python train_classifier.py        # trains on split=train, prints val/test/hand-written scores, saves models/hazard_clf.joblib
```
TF-IDF (words + character n-grams) -> logistic regression. Best used as a **hybrid**: keep the rule tag when a rule fires,
ask the model otherwise. `tests/hand_labeled.csv` (113 posts written by hand, not by the generator) is the score to quote.
Scores on the synthetic splits are optimistic because the generator reuses templates; swap in real posts when you get API access.

## Dashboard export (export_dashboard.py)
```powershell
python ingest.py --reset
python train_classifier.py        # optional, lets the ML model tag posts the rules miss
python export_dashboard.py        # writes ../dashboard_prototype_2/public/data/indra-dataset.json
```
Builds incidents from the cleaned posts and writes the JSON file the dashboard reads (schema 1.0.0). It never uses the ground-truth
columns (`event_id`, `hazard_label`): each post gets the rule tag, or the ML model's guess when no rule fires; posts with the same state and
hazard are chained into one incident (max 6 h gap); an IMD record for the same state and hazard inside that window verifies the incident and
supplies its severity colour and reading. Confidence is the mean post credibility. Options: `--max-incidents`, `--gap-hours`, `--window-hours`, `--no-model`.

## Live IMD data (imd_client.py, imd_live.py, update_live.py)
IMD calls need **two** headers: `X-API-KEY` (bound to the static public IP you registered on the portal) and
`Authorization: Bearer <JWT>` (from your portal email + password, valid about 1 hour).
```bash
# once: put the key in weather_platform_v2/.env (git-ignored)
echo "IMD_API_KEY=your_key" > .env
python imd_client.py login     # account owner types the portal password (hidden, never saved); token kept 1 h in .imd_token.json
python imd_client.py check     # says exactly what is wrong: key, token, or IP mismatch (prints the IP IMD sees)
# account owner on another machine: portal > API Test Console > "Generate Sample JWT From Session", then add the
# access_token here as IMD_JWT=eyJ... in .env (expired IMD_JWT values are ignored; a fresh `login` token wins)
python update_live.py          # fetch -> convert -> clean into weather_live.db -> dashboard JSON (real IMD warnings only)
```
`imd_live.py` turns district warnings (codes 2-17, colours Red/Orange/Yellow; note district warnings number colours
1 = Red, the reverse of nowcast) into the same IMD rows the pipeline already cleans. State comes from
`state_district_rainfall_forecast`, coordinates from AWS stations. Districts missing from the gazetteer are kept; all IMD states/UTs are known (incl. the North-East, islands and UTs).
Colours are read as numbers (district numbering) or hex values; network errors and expired tokens give a clear message.
Raw snapshots go to `data/raw/imd/` (git-ignored). Without social-media feeds, live incidents are official warnings only;
the synthetic demo database is untouched.

**Live status (24 Dec 2026):** key, token and IP accepted. Working: `current_wx` (399 stations), `cityforecastloc`,
`cityforecast_mapping`, `aws_data_mapping`, `coastalbulletin`, `sunmoon`. HTTP 500 from IMD: `districtwarning` and the
other warning/rainfall endpoints. 403: `cyclonetrack`, `cyclonecou`. So live incidents currently come from station
observations: WMO weather codes (fog, thunderstorm, hail, dust storm, squall, heavy snow/rain), 24 h rainfall
(64.5 / 115.6 / 204.5 mm) and temperature departures (cold wave, cold day, heatwave). Their Yellow/Orange/Red level
is INDRA's estimate from IMD thresholds, not an IMD warning, and every alert says so. IMD's `0.0 / 0.0` temperature
placeholders are treated as missing. Stations without a state are placed from the AWS station list.
