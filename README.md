<div align="center">

<img src="docs/icon.svg" width="88" alt="A storm cloud over a radar pulse">

# INDRA

**India's National Disaster Risk Analysis Platform<br>Spots weather disasters early, checks them against official bulletins and shows them on a live map.**

![Smart India Hackathon](https://img.shields.io/badge/Smart_India_Hackathon-team_project-FF9933)
![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-classifier-F7931E?logo=scikitlearn&logoColor=white)
![Next.js](https://img.shields.io/badge/Next.js-dashboard-000000?logo=nextdotjs&logoColor=white)
![IMD API](https://img.shields.io/badge/IMD_API-connected-16A34A)
![Status](https://img.shields.io/badge/Status-working_prototype-F59E0B)

[**Live demo**](https://indra-dashboard-zeta.vercel.app) · [**How it works**](#how-it-works) · [**The logic**](#the-logic) · [**Results**](#results) · [**Quick start**](#quick-start) · [**Limitations**](#known-bugs-and-limitations) · [**Report (PDF)**](Project%20Report/INDRA_Session_Report.pdf)

<a href="https://indra-dashboard-zeta.vercel.app"><img src="docs/screenshots/dashboard.jpg" width="820" alt="INDRA dashboard: map of India with incidents, key figures and an alert stream"></a>

</div>

---

> **Working prototype, now connected to the live IMD API.** Real IMD station observations (fog, hail, thunderstorms, heavy
> rain, cold and heat waves) flow through the pipeline to the dashboard with one command ([live IMD data](#3-live-imd-data)).
> Social-media API keys aren't available yet, so public posts are still realistic generated data, and the hosted demo shows
> the generated sample unless a live run is committed.

## At a glance

| | |
|---|---|
| **99%** | hazard accuracy on 113 hand-written posts, using rules and the ML model together |
| **23** | hazard types recognised, in English, Hindi and Hinglish |
| **5,000 → 4,248** | raw records in, clean records out, with every rejection and its reason kept |

People post about a flood long before it reaches an official bulletin, but those posts are full of spam, jokes and repeats.
INDRA combines both: the speed of public reports with the trust of official warnings from the India Meteorological Department
(IMD).

## How it works

```mermaid
flowchart TB
  I["IMD API<br/>observations, warnings"] --> C["Clean<br/>units, time, place"]
  P["Public posts<br/>English, Hindi, Hinglish"] --> C
  C --> F["Filter<br/>spam, off-topic, duplicates"]
  F --> H["Classify<br/>23 hazards, rules + ML"]
  H --> V["Verify<br/>credibility, IMD match"]
  V --> DB[("SQLite / MySQL")]
  DB --> D["Live dashboard"]
  D -.->|planned| E["Emergency alerts"]
```

1. **Collect** official IMD observations/warnings and public reports.
2. **Clean** the raw data: normalise timestamps, units, place names and text in English, Hindi and Hinglish.
3. **Filter** spam and irrelevant posts, and remove duplicates and reposts.
4. **Classify** each post into one of 23 hazard types (rule-based tagger plus a machine-learning model).
5. **Verify** by scoring credibility and counting independent corroborating reports.
6. **Act** - show confirmed incidents on the dashboard and alert emergency services (alerting is planned).

## The logic

**Is it spam?** Each post collects points for signs such as shortened links, promotional phrases, phone numbers and too many
hashtags. Too many points and it's rejected, with the reason saved.

**Is it about real weather?** Weather and impact words count for it. Figurative uses count against it, such as a "storm" of
runs in a cricket match.

**Is it a repeat?** Posts are compared for identical text, then for how many words they share. Near-copies are removed.

**Which hazard?** Rules look for known words in English, Hindi and Hinglish. If none match, the machine-learning model decides.

**Can it be trusted?** Each post gets a score from 0 to 1:

| Starting trust | Then add or subtract |
|---|---|
| News 0.75 · citizen app 0.55 · Facebook 0.45 · X 0.40 · YouTube 0.30 · WhatsApp forward 0.25 | **+** exact location, photo or video, a measurement, a large following, and up to 0.20 for other people reporting the same thing<br>**−** weak evidence that it's about weather |

**Is it one event?** Posts about the same hazard in the same state are joined into one incident until there's a 6-hour gap. A
matching IMD bulletin verifies it and sets its severity.

## Why these tools

| Technology | What it does here | Why it fits |
|---|---|---|
| **Python** | The data pipeline and model | The usual choice for data work, with machine-learning libraries to match |
| **scikit-learn** | The hazard classifier | Trains in moments on an ordinary laptop, with no GPU |
| **TF-IDF + logistic regression** | The model itself | Matching on pieces of words copes with typos and Hinglish, and the results are easy to inspect |
| **SQLite** | Stores clean data | A single file with no setup; MySQL is available for a shared database |
| **Next.js + React** | The dashboard | Splits a busy screen into parts that update together when a filter changes |
| **TypeScript** | Dashboard code | The pipeline and dashboard share one agreed data format, and types enforce it |
| **Tailwind CSS** | Styling | Consistent light and dark themes |
| **Vercel** | Hosting | Publishes the dashboard on every push |

## Results

Measured on the 5,000-row synthetic dataset (seed 42). All figures were produced by the code in this repository.

**Pipeline filters**

| Stage | Recall | Precision |
|---|---|---|
| Spam filter | 95% | 100% |
| Irrelevant-post filter | 100% | 90% |
| Duplicate removal (per pair) | 94% | 97% |
| Rule tagger | 90% coverage | 98% accuracy where it fires |

Output: 1,934 clean IMD rows, 2,314 clean public posts, 752 rejected; 12 genuine posts wrongly rejected, 0 noise rows leaked into clean data.

**Hazard classification accuracy**

| Test set | Rules only | Model only | Rules + model |
|---|---|---|---|
| Hand-written (113 posts) | 75% | 97% | **99%** |
| Synthetic validation (321 posts) | 88% | 98% | 98% |
| Synthetic test (349 posts) | 89% | 98% | 98% |

The hand-written score is the one to quote. Scores on synthetic splits are optimistic because the generator reuses templates.

## Quick start

### Requirements
- Python 3.10+ (SQLite works with no setup; MySQL needs `pymysql`)
- Node.js 20+ and npm (dashboard only)

### 1. Data pipeline and ML model
```bash
cd weather_platform_v2
python3 -m venv .venv
source .venv/bin/activate            # Windows: .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

python generate_dataset.py                       # 2,000 IMD rows + 3,000 public posts -> data/
python ingest.py --reset --export data/clean     # clean + load into weather_platform.db
python train_classifier.py                       # train and evaluate the hazard classifier
python export_dashboard.py                       # build the dashboard dataset (uses the model if trained)
python -m unittest discover -s tests -v          # 35 tests
```

To load into MySQL instead of SQLite:
```bash
python ingest.py --reset --db "mysql://root:YourPassword@localhost:3306/weather_platform"
```
Special characters in the password must be URL-encoded (`@` becomes `%40`). The MySQL path is implemented but not yet tested against a live server.

### 2. Dashboard
The repository already contains a generated dataset, so the dashboard runs without step 1.
```bash
cd dashboard_prototype_2
npm install
npm run dev          # development server, usually http://localhost:3000
npm test             # 14 unit tests
npm run build && npm start     # production build
```
To refresh the data, re-run `python export_dashboard.py` in `weather_platform_v2/` and reload the page (the dashboard also re-reads the file every 10 seconds).

### 3. Live IMD data
IMD calls need two things: an **API key** bound to the static public IP of the machine making the calls, and a
**login token** (JWT) from the IMD portal account, valid about 1 hour. Both are kept out of git.
```bash
cd weather_platform_v2
echo "IMD_API_KEY=your_key" > .env        # from the portal's API Keys page, generated for this machine's IP
python imd_client.py login                # account owner types the portal password (hidden, never saved)
#   ...or, if the owner is elsewhere: portal > API Test Console > "Generate Sample JWT From Session",
#   then add  IMD_JWT=eyJ...  to .env
python imd_client.py check                # says exactly what is wrong: key, token or IP (and shows the IP IMD sees)
python update_live.py                     # fetch -> clean -> weather_live.db -> dashboard file (real IMD data only)
```
`update_live.py` overwrites `dashboard_prototype_2/public/data/indra-dataset.json`; commit and push it to update the hosted
dashboard. Use `--offline` to rebuild from the last saved IMD snapshots without calling IMD.

**Only current data is shown.** A station reading older than 6 hours (two IMD report times) is dropped, temperature
reports count only for their own IMD day, warning days that are over are dropped, and `update_live.py` refuses to publish
a snapshot older than 6 hours. A quiet day publishes an empty, all-clear dataset instead of leaving old incidents up.
The dashboard judges freshness by when IMD observed the data (`dataAsOf`), not by when the page re-read the file: it says
**FRESH / LIVE** for data under 3 hours old, **STALE DATA** after that, and **SAMPLE DATA** for the generated demo set.

**What comes through today.** On 24 Dec 2026 the key, token and IP were accepted. `current_wx` (399 stations),
`cityforecastloc` and the station lists work; the official warning endpoints (`districtwarning` and others) return HTTP
500 from IMD. Live incidents therefore come from station observations, for example dense fog at eight stations in
Rajasthan, Punjab, Uttar Pradesh and Himachal Pradesh and hail at Mukteshwar on the first run. Their Yellow/Orange/Red
level is INDRA's estimate from IMD thresholds, not an IMD warning, and every alert says so. The warning path is built and
tested and is used automatically once IMD serves it.

## Dashboard

[`dashboard_prototype_2/`](dashboard_prototype_2/) is the frontend: **Next.js, React, TypeScript and Tailwind CSS**.

Incidents built only from IMD data (no public posts linked) show "IMD / official warning" instead of an AI confidence
score, and observation-based alerts state that their level is INDRA's estimate.

**Live:** <https://indra-dashboard-zeta.vercel.app>. Hosted on Vercel from the `dashboard_prototype_2/` folder and linked to this repository. The site serves the committed `public/data/indra-dataset.json`; to update it, run `export_dashboard.py`, then commit and push. Vercel installs with `npm ci` (set in the project settings) because the repo also contains an out-of-date `pnpm-lock.yaml`.

- **Home:** filter toolbar, a live intelligence map of India (markers coloured by IMD severity), an incident report panel that drills from state to district to incident, KPI cards, and a red/orange/yellow alert stream.
- **Analysis:** reports over time (1H to 1Y), incidents by type and state, reports by source, top incidents by confidence, and reliability figures.
- **Help and Privacy** pages, light/dark theme, and an accessible skip link.

See the [full home page](Project%20Report/screenshots/dashboard_home.png), or these two views:

| Incident detail | Analysis |
|---|---|
| ![Incident detail](Project%20Report/screenshots/dashboard_incident_detail.png) | ![Analysis page](Project%20Report/screenshots/dashboard_analysis.png) |

### From pipeline to dashboard
`weather_platform_v2/export_dashboard.py` turns the cleaned database into `dashboard_prototype_2/public/data/indra-dataset.json` (schema 1.0.0, defined in `lib/types.ts`):

1. Every clean public post gets a hazard: the rule tag if a rule fired, otherwise the ML model's guess. Ground-truth columns are never used.
2. Posts with the same state and hazard are chained into one **incident** while no gap exceeds 6 hours.
3. An **IMD bulletin** for the same state and hazard inside that window *verifies* the incident: it sets the severity colour (Red, Orange, Yellow, Green) and supplies the reading (for example 48.2 C or 341 mm).
4. **Confidence** is the mean credibility of the supporting posts. Alerts are created only where IMD gives a severity.
5. The dashboard loads and validates the file. If it is missing, it shows an error and does **not** fall back to other data.

Current export: 60 incidents, 59 alerts, 885 source records, all marked synthetic. Options (`--max-incidents`, `--gap-hours`, `--window-hours`, `--no-model`) are described in the [pipeline README](weather_platform_v2/README.md).

Still demonstration values: the KPI change percentages (for example +12.8%), the System Health panel, and the fixed "Source consensus: Medium" label on incident cards.

## Repository layout

| Path | What it is |
|---|---|
| [`weather_platform_v2/`](weather_platform_v2/) | **Current data pipeline.** Live IMD API client, realistic synthetic data generator, cleaning pipeline, evaluation, and the ML hazard classifier. Start here. |
| [`weather_platform/`](weather_platform/) | First version of the pipeline, kept unchanged for reference. |
| [`dashboard_prototype_2/`](dashboard_prototype_2/) | **Current dashboard** (Next.js): map, KPI cards, alerts and analysis. Reads the JSON exported by the pipeline. |
| [`Project Report/`](Project%20Report/) | PDF report of the data-pipeline and ML work. |

## What each file does

<details>
<summary><b>Data pipeline, in <code>weather_platform_v2/</code></b></summary>

| File | What it does |
|---|---|
| [`generate_dataset.py`](weather_platform_v2/generate_dataset.py) | Creates the realistic, messy sample data |
| [`ingest.py`](weather_platform_v2/ingest.py) | Runs the whole pipeline, from raw files to database |
| [`processing.py`](weather_platform_v2/processing.py) | The steps themselves: parsing, checks, filters, duplicates, hazard rules and trust scores |
| [`lexicons.py`](weather_platform_v2/lexicons.py) | Hazards, Indian places, alternative spellings and keywords |
| [`db.py`](weather_platform_v2/db.py) | Lets the same code use SQLite or MySQL |
| [`hazard_model.py`](weather_platform_v2/hazard_model.py) | The text model |
| [`train_classifier.py`](weather_platform_v2/train_classifier.py) | Trains the model and compares it with the rules |
| [`export_dashboard.py`](weather_platform_v2/export_dashboard.py) | Groups posts into incidents and writes the dashboard's data file |
| [`imd_client.py`](weather_platform_v2/imd_client.py) | Talks to the IMD API: login token, key, fetching and saving raw responses, clear error messages |
| [`imd_live.py`](weather_platform_v2/imd_live.py) | Turns IMD warnings and hazardous station observations into rows the pipeline already cleans |
| [`update_live.py`](weather_platform_v2/update_live.py) | One command for live data: fetch, clean, load, write the dashboard file |
| [`test_pipeline.py`](weather_platform_v2/tests/test_pipeline.py), [`test_export.py`](weather_platform_v2/tests/test_export.py), [`test_imd_live.py`](weather_platform_v2/tests/test_imd_live.py) | 35 tests |
| [`hand_labeled.csv`](weather_platform_v2/tests/hand_labeled.csv) | 113 hand-written posts for a fairer accuracy score |

</details>

<details>
<summary><b>Dashboard, in <code>dashboard_prototype_2/</code></b></summary>

| File | What it does |
|---|---|
| [`page.tsx`](dashboard_prototype_2/app/page.tsx), [`page.tsx`](dashboard_prototype_2/app/analysis/page.tsx) | The home and analysis pages |
| [`page.tsx`](dashboard_prototype_2/app/help/page.tsx), [`page.tsx`](dashboard_prototype_2/app/privacy/page.tsx) | Help and privacy pages |
| [`LiveIntelligence.tsx`](dashboard_prototype_2/components/dashboard/LiveIntelligence.tsx), [`IntelligenceMap.tsx`](dashboard_prototype_2/components/dashboard/IntelligenceMap.tsx) | The map panel, and the map of India |
| [`SelectedIncidentReport.tsx`](dashboard_prototype_2/components/dashboard/SelectedIncidentReport.tsx) | Drills down from state to district to incident |
| [`AlertSystem.tsx`](dashboard_prototype_2/components/dashboard/AlertSystem.tsx), [`KPISection.tsx`](dashboard_prototype_2/components/dashboard/KPISection.tsx) | The alert stream and key figures |
| [`AnalysisView.tsx`](dashboard_prototype_2/components/dashboard/AnalysisView.tsx), [`Charts.tsx`](dashboard_prototype_2/components/dashboard/Charts.tsx) | The analysis page and its charts |
| [`FilterToolbar.tsx`](dashboard_prototype_2/components/dashboard/FilterToolbar.tsx), [`FilterContext.tsx`](dashboard_prototype_2/components/dashboard/FilterContext.tsx), [`SearchableSelect.tsx`](dashboard_prototype_2/components/dashboard/SearchableSelect.tsx) | Filters |
| [`Navigation.tsx`](dashboard_prototype_2/components/dashboard/Navigation.tsx), [`Topbar.tsx`](dashboard_prototype_2/components/dashboard/Topbar.tsx), [`Panel.tsx`](dashboard_prototype_2/components/dashboard/Panel.tsx), [`ThemeProvider.tsx`](dashboard_prototype_2/components/dashboard/ThemeProvider.tsx), [`SystemHealth.tsx`](dashboard_prototype_2/components/dashboard/SystemHealth.tsx) | Page frame, themes and the demo health panel |
| [`data-source.ts`](dashboard_prototype_2/lib/data-source.ts) | Loads the data file and converts it for the dashboard |
| [`types.ts`](dashboard_prototype_2/lib/types.ts) | The shape of the data |
| [`geo.ts`](dashboard_prototype_2/lib/geo.ts), [`boundaries.ts`](dashboard_prototype_2/lib/boundaries.ts) | Map positions and state borders |
| [`utils.ts`](dashboard_prototype_2/lib/utils.ts) | Time and formatting helpers |
| [`data.ts`](dashboard_prototype_2/lib/data.ts) | Older built-in sample data and the incident stages |
| [`indra-dataset.json`](dashboard_prototype_2/public/data/indra-dataset.json) | The incidents shown on the dashboard |

</details>

## Technical details

<details>
<summary><b>Data pipeline, stage by stage</b></summary>

Located in [`weather_platform_v2/`](weather_platform_v2/). Full details are in its [README](weather_platform_v2/README.md).

| Stage | What happens |
|---|---|
| Landing | Every raw payload is stored untouched and hash-deduplicated, so runs are replayable and idempotent. |
| Parse | Five timestamp formats (plus epoch, IST/UTC) to UTC; F/K to C, cm/in to mm, knots and m/s to km/h; hazard and place aliases (Orissa, Bangalore, UP, ...) to canonical names; coordinates fixed or filled from district centroids. |
| Validate | Physical range checks, India bounding box, metric-versus-hazard consistency flag. |
| Spam filter | Link shorteners, promo and scam phrases, phone numbers, hashtag/caps/emoji bursts, follower-versus-share anomalies. |
| Relevance filter | English/Hinglish/Hindi weather lexicon plus impact cues, with figurative and entertainment contexts rejected (cricket, movies, stocks, ...). |
| Deduplicate | IMD re-issued bulletins; public exact copies, reposts and near-duplicates. |
| Categorise | Rule-based multilingual tagger for 23 hazards, completed by the ML classifier. |
| Score | Corroboration count and a 0-1 credibility score per post. |
| Split | 70/15/15 train/val/test **by event**, so linked IMD and public rows never leak between splits. |
| Load | `imd_clean`, `public_clean`, `rejected_records` (with stage and reason), `pipeline_runs`. |

### Synthetic data
The sample dataset is deliberately noisy and now includes the hard cases real posts have: posts with no hazard keyword, vague or sarcastic wording,
questions, forecasts, mixed hazards, typos, SMS short-forms, Hinglish and Devanagari Hindi, weather words with no event behind them,
and 2% label noise. Values follow IMD-style thresholds but are **not real observations**.

</details>

<details>
<summary><b>ML hazard classifier</b></summary>

[`weather_platform_v2/train_classifier.py`](weather_platform_v2/train_classifier.py) trains a text classifier that labels a post with one of the 23 hazards.

- **Model:** TF-IDF on words (1-2 grams) and characters (2-5 grams, so typos and Hinglish still match) feeding a logistic regression.
- **Training:** train split to fit, validation split to tune, test split scored once.
- **Honest test set:** [`tests/hand_labeled.csv`](weather_platform_v2/tests/hand_labeled.csv) holds 113 posts written by hand rather than generated.
- **Recommended use:** a hybrid - keep the rule tag when a rule fires, ask the model otherwise.

```python
from train_classifier import load_model, predict
predict(load_model(), ["Water everywhere in Kochi, cars floating, send boats"])
# [('Flood', 0.90)]
```

</details>

## Known bugs and limitations

**Open bugs** (found in review, not fixed yet)

| Where | Bug | Effect |
|---|---|---|
| Dashboard | KPI change figures (for example "+12.8%") and the System Health panel are hard-coded | Shown as demo values, not measurements |
| Dashboard | "Source consensus: Medium" on every incident card is a fixed placeholder in `lib/data-source.ts` | Not a measured value |
| Dashboard | The floating "?" help button overlaps page content (alert tabs, timestamps) | Minor visual issue |
| Dashboard | The donut total ("719 TOTAL REPORTS") renders below the ring instead of inside it | Minor visual issue |
| Dashboard | `useFilterState` in `FilterContext.tsx` duplicates `useFilters` in `FilterToolbar.tsx` | Dead duplicate code |
| Dashboard repo | `pnpm-lock.yaml` is out of date next to `package-lock.json` (a default Vercel install fails on it) | Worked around with `npm ci` in the Vercel project settings; deleting the pnpm lockfile is the proper fix |
| Dashboard repo | `dashboard_prototype_2/` still tracks 14 development scratch files not covered by its ignore rules (`build*.txt`, `final_build*.txt`, `debug_read*.js`, `build_page.py`, `write_script.py`, `_find_close.py`, `line103.txt`, `tsc-output.txt`) | Repo clutter only. The `fix*` scripts, screenshots, `__pycache__` and `tsconfig.tsbuildinfo` are now ignored and untracked |
| Pipeline | About 12 genuine posts per 5,000 are wrongly rejected, mostly ones that describe an event without any weather word | Small data loss |
| Pipeline | Duplicate detection works within one batch only | Reposts arriving in a later run are not caught |
| Pipeline | Corrected IMD bulletins are not applied as updates; the first version wins | Corrections ignored |
| Pipeline | MySQL support is implemented but never tested against a live server | Unknown |
| IMD API | `districtwarning`, `state_district_rainfall_forecast`, `aws_data`, both nowcasts, the rainfall, basin, port and sea endpoints return HTTP 500 (IMD server side; tested 24 Dec 2026). `cyclonetrack` and `cyclonecou` return 403 (no access for this account); `cyclonewind` returns 404 | No official colour-coded warnings yet: live mode uses station observations (`current_wx`, `cityforecastloc`). The warning code path is ready and is used automatically once IMD serves it |
| IMD API | The login token (JWT) expires after about 1 hour and comes from a teammate's portal account | Every live refresh needs a fresh token, so the site cannot refresh itself and goes STALE DATA 3 hours after the last run |
| IMD API | The API key is bound to one static IP. The current key is for this Mac's home IP (`110.226.112.4`), which can change; Vercel has no fixed IP | Calls fail after an IP change until a key for the new IP is made; live fetching must run on the registered machine |
| IMD live | Stations IMD lists without a state or coordinates (on 24 Dec: Banasthali Vidyapeeth) are rejected and logged | A few observations lost |
| IMD live | Severity of observation-based incidents is INDRA's estimate from IMD thresholds, not an IMD warning colour | Said so in every alert; may differ from IMD's own warnings |
| IMD live | Cold and heat wave rules use departure from normal only; IMD's absolute plains/hills/coastal thresholds need station classes the data does not give | Some cold or heat waves can be missed |
| IMD live | The district-warning converter is built from IMD's documentation; a real `districtwarning` response has never been seen | Field formats may need adjusting when that endpoint starts working |

**Limitations**

- **Social media is still synthetic.** IMD data can now be live (station observations), but there are no social-media API keys, so live incidents are IMD-only and the classifier's accuracy on real posts is unknown.
- **The classifier only picks a hazard.** It does not decide whether a post is real; spam and relevance filters run first for that.
- **Hand-written test set is small** (113 posts) and was written alongside the generator. A blind set from a teammate would be a fairer test.
- **Model files are pickles.** Only load model files you trained yourself.
- **The hosted dashboard is only as current as the last live run.** It shows IMD data from the last time `update_live.py` was run on the registered machine and pushed; Vercel cannot call IMD itself. After 3 hours without a run, the dashboard says STALE DATA rather than pretending to be live. (The generated 2022-2025 sample is labelled SAMPLE DATA if it is ever loaded again.)

## Roadmap

- [ ] Blind evaluation set written by a teammate; re-score the classifier
- [ ] Credibility model combining classifier output, corroboration, source trust and IMD match
- [x] Pipeline-to-dashboard export (JSON file)
- [ ] Replace the JSON file with a live API layer over the database
- [x] Live IMD ingestion (station observations via the IMD API)
- [ ] Official IMD district warnings (code ready; IMD's endpoint returns HTTP 500 for now)
- [ ] Run live updates on a server with a static IP, on a schedule
- [ ] Social-media API ingestion in place of the generated posts
- [ ] Image and video verification of media attached to posts
- [ ] Emergency-service alert dispatch (SMS, email, webhook)
- [ ] Cross-batch deduplication and MySQL/PostgreSQL testing

## Project report

A 9-page PDF report covering the pipeline review, the ML classifier, the dashboard connection (with screenshots), results tables and next steps is in [`Project Report/`](Project%20Report/INDRA_Session_Report.pdf).

## Team

A team project for Smart India Hackathon. See the [contributors](https://github.com/Benjamin-G-Leo/INDRA_SIH/graphs/contributors).

## License

**All rights reserved by the team.** You're welcome to read the code, but you may not copy, reuse, modify or deploy it without
written permission from every member. Smart India Hackathon's own rules come first. See [LICENSE](LICENSE).
