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

[**Showcase (judges)**](https://indra-showcase.vercel.app) · [**Working version**](https://indra-dashboard-zeta.vercel.app) · [**How it works**](#how-it-works) · [**The logic**](#the-logic) · [**Results**](#results) · [**Quick start**](#quick-start) · [**Limitations**](#known-bugs-and-limitations) · [**Report (PDF)**](Project%20Report/INDRA_Session_Report.pdf)

<a href="https://indra-dashboard-zeta.vercel.app"><img src="docs/screenshots/dashboard.jpg" width="820" alt="INDRA dashboard: map of India with incidents, key figures and an alert stream"></a>

</div>

---

> **Working prototype on live, real data.** One command ([live data](#3-live-data)) collects official alerts from the
> IMD API, NDMA SACHET (state disaster authorities and IMD centres) and USGS (earthquakes), plus news headlines as public
> reports, and the pipeline links the two. Instagram and X are not used: they forbid scraping and their APIs need paid
> or approved access ([why](#other-live-sources-no-api-key)).

## At a glance

| | |
|---|---|
| **4** | live sources, none of them simulated: IMD, NDMA SACHET, USGS and news headlines |
| **27** | hazard types recognised, in English, Hindi and Hinglish (weather, plus avalanche, landslide, earthquake and tsunami) |
| **16 incidents, 10 verified** | from the live run at 18:32 IST on 29 Dec 2026 (shown in the screenshots): 11 official alerts and 188 headlines in, 12 headlines rejected as off-topic or duplicates |

People post about a flood long before it reaches an official bulletin, but those posts are full of spam, jokes and repeats.
INDRA combines both: the speed of public reports (today, news headlines) with the trust of official warnings from the India
Meteorological Department (IMD), state disaster management authorities (via NDMA SACHET) and USGS.

## How it works

```mermaid
flowchart TB
  I["IMD API<br/>observations, warnings"] --> C["Clean<br/>units, time, place"]
  S["NDMA SACHET<br/>state & IMD alerts"] --> C
  U["USGS<br/>earthquakes"] --> C
  P["Public reports<br/>news headlines"] --> C
  C --> F["Filter<br/>spam, off-topic, duplicates"]
  F --> H["Classify<br/>27 hazards, rules + ML"]
  H --> V["Verify<br/>credibility, official match"]
  V --> DB[("SQLite / MySQL")]
  DB --> D["Live dashboard"]
  D -.->|planned| E["Emergency alerts"]
```

1. **Collect** official records (IMD observations and warnings, SACHET alerts, USGS earthquakes) and public reports (news headlines).
2. **Clean** the raw data: normalise timestamps, units, place names and text in English, Hindi and Hinglish.
3. **Filter** spam and irrelevant posts, and remove duplicates and reposts.
4. **Classify** each post into one of 27 hazard types (rule-based tagger plus a machine-learning model).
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
matching official record (IMD, SACHET or USGS) verifies it and sets its severity.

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

No accuracy figures yet: the classifier still has to be trained and tested on real, hand-checked posts.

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

python ingest.py --public posts.csv --reset      # clean + load your real posts (add --imd file.csv for IMD rows)
python train_classifier.py                       # needs hazard labels that you have checked by hand
python export_dashboard.py                       # build the dashboard dataset
python -m unittest discover -s tests -v          # unit tests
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
npm test             # unit tests
npm run build && npm start     # production build
```
To refresh the data, re-run `python export_dashboard.py` in `weather_platform_v2/` and reload the page (the dashboard also re-reads the file every 10 seconds).

### 3. Live data
IMD calls need two things: an **API key** bound to the static public IP of the machine making the calls, and a
**login token** (JWT) from the IMD portal account, valid about 1 hour. Both are kept out of git.
```bash
cd weather_platform_v2
cp .env.example .env                      # then fill in IMD_API_KEY (from the portal, generated for this machine's IP)
python imd_client.py login                # account owner types the portal password (hidden, never saved)
#   ...or, if the owner is elsewhere: portal > API Test Console > "Generate Sample JWT From Session",
#   then add  IMD_JWT=eyJ...  to .env
python imd_client.py check                # says exactly what is wrong: key, token or IP (and shows the IP IMD sees)
python update_live.py                     # IMD + SACHET + USGS + news -> clean -> weather_live.db -> dashboard file
python feeds.py                           # optional: just fetch and show what SACHET, USGS and news give right now
```
SACHET, USGS and news need no key or setup. Without working IMD credentials, `update_live.py` still runs on those three.

**Automatic refresh (GitHub Actions).** [`.github/workflows/live-update.yml`](.github/workflows/live-update.yml) runs
`update_live.py --no-imd` on GitHub's servers every 30 minutes, free, and pushes the new data file to `main`, so Vercel
redeploys the working site and it never goes STALE. IMD is skipped there because GitHub has no IMD-registered IP; IMD
belongs on the AWS server below. Google News refuses GitHub's shared servers (HTTP 429), so there the news comes from the
newspapers' own feeds. Run it by hand or pause it from the repository's **Actions** tab. Because the bot
pushes to `main` every 30 minutes, run `git pull` before you push, and do not commit `indra-dataset.json` by hand.
Once the AWS server publishes to S3 and the site reads from there, disable this workflow so only one copy updates.
`update_live.py` overwrites `dashboard_prototype_2/public/data/indra-dataset.json`; commit and push it to update the hosted
dashboard (or let it upload to S3, below). Use `--offline` to rebuild from the last saved snapshots without fetching, and `--no-feeds` for IMD only.

### 4. Settings
All secrets and settings live outside git, in environment variables or a git-ignored `.env` file. The templates list every one:
[`weather_platform_v2/.env.example`](weather_platform_v2/.env.example) and [`dashboard_prototype_2/.env.example`](dashboard_prototype_2/.env.example).

| Setting | Where | Needed for |
|---|---|---|
| `IMD_API_KEY` | pipeline | Every IMD call. The key only works from the public IP it was generated for |
| `IMD_JWT` | pipeline | Optional: a token pasted in by hand (lasts about 1 hour) |
| `IMD_EMAIL`, `IMD_PASSWORD` | pipeline | Optional: unattended servers. When no valid token is left the client logs in by itself, saves only the token, and retries a rejected call once. The account owner sets these in the server's secret settings |
| `INDRA_S3_BUCKET`, `INDRA_S3_KEY`, `AWS_REGION` | pipeline | Optional: upload the dashboard file to S3 after each live update (`pip install boto3`; access from the server's IAM role) |
| `NEXT_PUBLIC_DATASET_URL` | dashboard (Vercel) | Optional: load the data from that URL (for example the S3 file) instead of the file bundled with the site |

### 5. Running it on AWS (fixed IP, refreshed automatically)
> **Status (29 Dec 2026):** the team's server is built in Sydney (`ap-southeast-2`; Mumbai could not be used): EC2
> `t3.micro`, Elastic IP, S3 bucket and IAM role. It logs in to IMD, but `current_wx` and `districtwarning` return HTTP 404
> there. Next: `git pull` on the server (its copy predates the SACHET / news feeds, which work without IMD), add the cron
> job, then point Vercel at S3 and pause the GitHub Actions workflow.

1. **Server with a fixed IP.** Launch a small EC2 instance (`ap-south-1` Mumbai if available, otherwise the nearest
   region; set `AWS_REGION` to match) and attach an **Elastic IP**, AWS's fixed public IP. On the IMD portal, generate an
   API key for that IP.
2. **Code and settings.** Clone this repository on the server, create the virtual environment
   (`pip install -r weather_platform_v2/requirements.txt`), and fill in `.env` from `.env.example`: `IMD_API_KEY`,
   `IMD_EMAIL`, `IMD_PASSWORD` (typed in by the account owner), `INDRA_S3_BUCKET` and `AWS_REGION`.
3. **S3 bucket for the data.** Give the instance an **IAM role** allowed to `s3:PutObject` on `<bucket>/data/indra-dataset.json`.
   Make that object publicly readable (bucket policy) and allow the dashboard's site to fetch it (bucket CORS: `GET` from
   `https://indra-dashboard-zeta.vercel.app`).
4. **Schedule.** Run the update every 30 minutes with cron, for example
   `*/30 * * * * cd /home/ubuntu/INDRA_SIH/weather_platform_v2 && .venv/bin/python update_live.py >> update.log 2>&1`
   (the S3 upload happens automatically when `INDRA_S3_BUCKET` is set).
5. **Point the dashboard at S3.** In Vercel, set `NEXT_PUBLIC_DATASET_URL` to the S3 URL that `update_live.py` prints, and
   redeploy once. From then on the site updates within a minute of each run, with no git commits.

If IMD is down or rejects the key, IP or login, the run carries on with SACHET, USGS and news. Only if every source fails
is nothing uploaded; the site then keeps the last good data and its badge turns **STALE DATA** after 3 hours.

**Only current data is shown.** A station reading older than 6 hours (two IMD report times) is dropped, temperature
reports count only for their own IMD day, warning days that are over are dropped, and `update_live.py` refuses to publish
a snapshot older than 6 hours. A quiet day publishes an empty, all-clear dataset instead of leaving old incidents up.
The dashboard judges freshness by when IMD observed the data (`dataAsOf`), not by when the page re-read the file: it says
**FRESH / LIVE** for data under 3 hours old, **STALE DATA** after that.

**What comes through today.** On 24 Dec 2026 the key, token and IP were accepted. `current_wx` (399 stations),
`cityforecastloc` and the station lists work; the official warning endpoints (`districtwarning` and others) return HTTP
500 from IMD. Live incidents therefore come from station observations, for example dense fog at eight stations in
Rajasthan, Punjab, Uttar Pradesh and Himachal Pradesh and hail at Mukteshwar on the first run. Their Yellow/Orange/Red
level is INDRA's estimate from IMD thresholds, not an IMD warning, and every alert says so. The warning path is built and
tested and is used automatically once IMD serves it.

#### Other live sources (no API key)
[`feeds.py`](weather_platform_v2/feeds.py) adds three free public feeds; `update_live.py` fetches them on every run.

| Source | What INDRA takes | Becomes |
|---|---|---|
| **NDMA SACHET** (national Common Alerting Protocol system) | Alerts still in force from state disaster authorities (SDMAs) and IMD centres: fog, thunderstorm and lightning, hail, avalanche, cold day, heavy snow, flood, cyclone ... | Official warnings. CAP severity Extreme / Severe / Moderate is shown as Red / Orange / Yellow |
| **USGS** earthquake feed | Earthquakes of magnitude 3+ with an epicentre in India in the last 24 hours | Official observations (level estimated from magnitude) |
| **News**: Google News searches plus six newspapers' own feeds (The Hindu, Indian Express, Hindustan Times, Times of India, NDTV, News18) | Disaster headlines about India from the last 24 hours (newspaper feeds filtered to headlines that name a hazard) | Public reports: cleaned, spam- and relevance-filtered, placed from the headline text, and linked to official records for the same state and hazard |

**First run (29 Dec 2026):** 100 SACHET alerts (17 in force, merged into 12 state/hazard warnings: avalanches in Ladakh and
J&K, very dense fog in Uttar Pradesh, hail in Uttarakhand ...), 188 headlines and no Indian earthquake above magnitude 3.
22 news reports on the J&K avalanches were **verified against the J&K SDMA's SACHET alert**; news-only events (an
Uttarakhand avalanche alert, Srinagar snowfall, a small earthquake in Vijayapura) show as *Detected*.

Each source is optional: if one fails or its snapshot is older than 6 hours it is left out and the others are still
published, so an IMD key problem no longer stops the dashboard updating. SACHET alert files are downloaded once and kept.

**Why not Instagram, X or other social media?** Both forbid automated scraping and block it (logins, rate limits,
CAPTCHAs); X's search API is paid and Instagram's hashtag search needs Meta's app review. Bluesky's and Reddit's search
now require an account, and GDELT refused our requests (HTTP 429), so none of them is used yet. News headlines are a
public, reliable stand-in that the existing post pipeline handles unchanged.

## Dashboard

[`dashboard_prototype_2/`](dashboard_prototype_2/) is the frontend: **Next.js, React, TypeScript and Tailwind CSS**.

Incidents built only from official records (no public reports linked) show their issuer (IMD, SACHET or USGS) instead of
an AI confidence score, and observation-based alerts state that their level is INDRA's estimate.

**Two versions, two websites.**

| Version | Website | Git branch | Updates |
|---|---|---|---|
| **Showcase** (for judges) | <https://indra-showcase.vercel.app> | `showcase` (frozen: the UI of `48cf95f` with the 60-incident sample data, labelled SAMPLE DATA) | Never by accident. Its Vercel project ignores every branch except `showcase` |
| **Working version** | <https://indra-dashboard-zeta.vercel.app> | `main` | Every push to `main` |

Do all development on `main` (or feature branches). Do not push to `showcase` unless you mean to change what judges
see: the `indra-showcase` project's production branch is `showcase`, so a push there goes live on the judges' site
within about a minute, and pushes to any other branch are ignored by that project.

**Working version:** <https://indra-dashboard-zeta.vercel.app>. Hosted on Vercel from the `dashboard_prototype_2/` folder and linked to this repository. The site serves the committed `public/data/indra-dataset.json` (until `NEXT_PUBLIC_DATASET_URL` points it at S3); to update it, run `update_live.py`, then commit and push. Vercel installs with `npm ci` (set in the project settings).

- **Home:** filter toolbar, a live intelligence map of India (markers coloured by IMD severity), an incident report panel that drills from state to district to incident, KPI cards, and a red/orange/yellow alert stream.
- **Analysis:** reports over time (1H to 1Y), incidents by type and state, reports by source, top incidents by confidence, and reliability figures.
- **Help and Privacy** pages, light/dark theme, and an accessible skip link.

Screenshots from the live run on 29 Dec 2026: the [full home page](docs/screenshots/dashboard_home.png), or these two views:

| Incident detail | Analysis |
|---|---|
| ![Incident detail: the J&K avalanche, 22 news reports verified against the J&K SDMA's SACHET alert](docs/screenshots/dashboard_incident_detail.png) | ![Analysis page](docs/screenshots/dashboard_analysis.png) |

### From pipeline to dashboard
`weather_platform_v2/export_dashboard.py` turns the cleaned database into `dashboard_prototype_2/public/data/indra-dataset.json` (schema 1.0.0, defined in `lib/types.ts`):

1. Every clean public post gets a hazard: the rule tag if a rule fired, otherwise the ML model's guess. Ground-truth columns are never used.
2. Posts with the same state and hazard are chained into one **incident** while no gap exceeds 6 hours.
3. An **official record** (IMD bulletin or observation, SACHET alert, USGS earthquake) for the same state and hazard inside that window *verifies* the incident: it sets the severity colour (Red, Orange, Yellow, Green) and, for IMD, supplies the reading (for example 48.2 C or 341 mm). A SACHET alert counts for as long as it is in force.
4. **Confidence** is the mean credibility of the supporting posts. Alerts are created only where an official source gives a severity. With `--imd-only` (live mode), official records that no report matched become incidents of their own.
5. The dashboard loads and validates the file. If it is missing, it shows an error and does **not** fall back to other data.

Options (`--max-incidents`, `--gap-hours`, `--window-hours`, `--no-model`) are described in the [pipeline README](weather_platform_v2/README.md).

The source consensus on incident cards is measured (High for 3+ independent platforms, Medium for 2, Low otherwise; "IMD only", "SACHET only" or "USGS only" for incidents with no public reports).

## Repository layout

| Path | What it is |
|---|---|
| [`weather_platform_v2/`](weather_platform_v2/) | **Current data pipeline.** Live IMD API client, SACHET / USGS / news feeds, cleaning pipeline, and the ML hazard classifier. Start here. |
| [`dashboard_prototype_2/`](dashboard_prototype_2/) | **Current dashboard** (Next.js): map, KPI cards, alerts and analysis. Reads the JSON exported by the pipeline. |
| [`Project Report/`](Project%20Report/) | PDF report of the data-pipeline and ML work. |

## What each file does

<details>
<summary><b>Data pipeline, in <code>weather_platform_v2/</code></b></summary>

| File | What it does |
|---|---|
| [`ingest.py`](weather_platform_v2/ingest.py) | Runs the whole pipeline, from raw files to database |
| [`processing.py`](weather_platform_v2/processing.py) | The steps themselves: parsing, checks, filters, duplicates, hazard rules and trust scores |
| [`lexicons.py`](weather_platform_v2/lexicons.py) | Hazards, Indian places, alternative spellings and keywords |
| [`db.py`](weather_platform_v2/db.py) | Lets the same code use SQLite or MySQL |
| [`hazard_model.py`](weather_platform_v2/hazard_model.py) | The text model |
| [`train_classifier.py`](weather_platform_v2/train_classifier.py) | Trains the model and compares it with the rules |
| [`export_dashboard.py`](weather_platform_v2/export_dashboard.py) | Groups posts into incidents and writes the dashboard's data file |
| [`imd_client.py`](weather_platform_v2/imd_client.py) | Talks to the IMD API: login token, key, fetching and saving raw responses, clear error messages |
| [`imd_live.py`](weather_platform_v2/imd_live.py) | Turns IMD warnings and hazardous station observations into rows the pipeline already cleans |
| [`feeds.py`](weather_platform_v2/feeds.py) | NDMA SACHET alerts, USGS earthquakes and news headlines: fetching (politely, raw copies kept) and converting |
| [`update_live.py`](weather_platform_v2/update_live.py) | One command for live data: fetch, clean, load, write the dashboard file |
| [`test_pipeline.py`](weather_platform_v2/tests/test_pipeline.py), [`test_export.py`](weather_platform_v2/tests/test_export.py), [`test_imd_live.py`](weather_platform_v2/tests/test_imd_live.py), [`test_feeds.py`](weather_platform_v2/tests/test_feeds.py) | 61 tests |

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
| [`Navigation.tsx`](dashboard_prototype_2/components/dashboard/Navigation.tsx), [`Topbar.tsx`](dashboard_prototype_2/components/dashboard/Topbar.tsx), [`Panel.tsx`](dashboard_prototype_2/components/dashboard/Panel.tsx), [`ThemeProvider.tsx`](dashboard_prototype_2/components/dashboard/ThemeProvider.tsx) | Page frame and themes |
| [`data-source.ts`](dashboard_prototype_2/lib/data-source.ts) | Loads the data file and converts it for the dashboard |
| [`types.ts`](dashboard_prototype_2/lib/types.ts) | The shape of the data |
| [`geo.ts`](dashboard_prototype_2/lib/geo.ts), [`boundaries.ts`](dashboard_prototype_2/lib/boundaries.ts) | Map positions and state borders |
| [`utils.ts`](dashboard_prototype_2/lib/utils.ts) | Time and formatting helpers |
| [`data.ts`](dashboard_prototype_2/lib/data.ts) | Filter options and the incident stages |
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
| Categorise | Rule-based multilingual tagger for 27 hazards, completed by the ML classifier. |
| Score | Corroboration count and a 0-1 credibility score per post. |
| Split | 70/15/15 train/val/test **by event**, so linked IMD and public rows never leak between splits. |
| Load | `imd_clean`, `public_clean`, `rejected_records` (with stage and reason), `pipeline_runs`. |

</details>

<details>
<summary><b>ML hazard classifier</b></summary>

[`weather_platform_v2/train_classifier.py`](weather_platform_v2/train_classifier.py) trains a text classifier that labels a post with one of the 27 hazards.

- **Model:** TF-IDF on words (1-2 grams) and characters (2-5 grams, so typos and Hinglish still match) feeding a logistic regression.
- **Training:** train split to fit, validation split to tune, test split scored once.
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
| Pipeline | Duplicate detection works within one batch only | Reposts arriving in a later run are not caught |
| Pipeline | Corrected IMD bulletins are not applied as updates; the first version wins | Corrections ignored |
| Pipeline | MySQL support is implemented but never tested against a live server | Unknown |
| IMD API | `districtwarning`, `state_district_rainfall_forecast`, `aws_data`, both nowcasts, the rainfall, basin, port and sea endpoints return HTTP 500 (IMD server side; tested 24 Dec 2026). `cyclonetrack` and `cyclonecou` return 403 (no access for this account); `cyclonewind` returns 404 | No official colour-coded warnings yet: live mode uses station observations (`current_wx`, `cityforecastloc`). The warning code path is ready and is used automatically once IMD serves it |
| IMD API | From the AWS server in Sydney (29 Dec 2026) `current_wx`, `cityforecast_mapping`, `aws_data_mapping`, `districtwarning` and `state_district_rainfall_forecast` return HTTP 404, while `cityforecastloc` and `aws_data` work with the same key and login | No IMD data from the server yet; probably on IMD's side (not confirmed) |
| Feeds | Google News sometimes refuses GitHub's shared servers (HTTP 429) and Indian Express sometimes refuses them (HTTP 403) | That feed is skipped for the run; the other news feeds still come through |
| IMD API | The login token (JWT) expires after about 1 hour and comes from a teammate's portal account | Unattended refresh needs `IMD_EMAIL` / `IMD_PASSWORD` on the server (automatic login is built but has not yet run against IMD); without them IMD data stops after an hour while SACHET, USGS and news keep updating |
| IMD API | The API key is bound to one static IP. The current key was made for a home IP, which changed on 28 Dec 2026, so it no longer works; Vercel has no fixed IP | No IMD data until a key is generated for a fixed IP (the planned AWS Elastic IP) |
| Feeds | An alert from an IMD centre that covers several states (for example IMD Chandigarh for Haryana and Punjab) is placed in the first state it names | That alert shows under one state only |
| Dashboard | News-only incidents have no official severity, and the dashboard shows them as "low" | A serious event reported only in the news looks minor until an official alert matches it |
| Dashboard | The map label of a selected incident can sit behind nearby markers | Label partly hidden where incidents cluster (north India) |
| IMD live | Stations IMD lists without a state or coordinates (on 24 Dec: Banasthali Vidyapeeth) are rejected and logged | A few observations lost |
| IMD live | Severity of observation-based incidents is INDRA's estimate from IMD thresholds, not an IMD warning colour | Said so in every alert; may differ from IMD's own warnings |
| IMD live | Cold and heat wave rules use departure from normal only; IMD's absolute plains/hills/coastal thresholds need station classes the data does not give | Some cold or heat waves can be missed |
| IMD live | The district-warning converter is built from IMD's documentation; a real `districtwarning` response has never been seen | Field formats may need adjusting when that endpoint starts working |

**Limitations**

- **Public reports are news headlines, not social-media posts.** Only the headline is used (Google News search feeds give
  no article text), and its place comes from names in the headline, so national round-ups ("fog grips north India") are
  dropped. Google News feeds are fine for a prototype; a production system should use publishers' feeds or a licensed
  news API. There is still no hand-labelled data to train the classifier on.
- **SACHET's feed is a web page, not documented XML.** INDRA reads the alert links from it; a layout change on SACHET's
  side would need a small fix. Many alerts cover several districts and stay state-wide, because the gazetteer is small.
- **The classifier only picks a hazard.** It does not decide whether a post is real; spam and relevance filters run first for that.
- **Model files are pickles.** Only load model files you trained yourself.
- **The hosted dashboard is only as current as the last live run.** It shows IMD data from the last time `update_live.py` was run on the registered machine and pushed; Vercel cannot call IMD itself. After 3 hours without a run, the dashboard says STALE DATA rather than pretending to be live.

## Progress log

| Date | What changed |
|---|---|
| 24 Sep - 28 Oct 2026 | First dashboard (Hriti) and IMD pipeline prototypes with sample data (Varsha) |
| 29 Oct 2026 | Pipeline review and fixes, realistic sample-data generator, ML hazard classifier, dashboard connected to the pipeline, first PDF report |
| 30 Oct - 1 Nov 2026 | Dashboard hosted on Vercel |
| 4 Nov 2026 | graphify knowledge graph added |
| 24 Dec 2026 | Live IMD API connected (key + login token); old sample records replaced by current IMD observations; dashboard says how old its data is |
| 27 Dec 2026 | Two websites: a frozen showcase for judges and a working site; quick dashboard fixes |
| 28 Dec 2026 | `main` became Varsha's live-only version (no simulated data); settings slots for unattended servers (automatic IMD login, S3 upload) and an AWS guide |
| 29 Dec 2026 | Free official alerts and news added (NDMA SACHET, USGS, Google News, six newspapers' feeds; 4 new hazard types). The site updates itself every 30 minutes via GitHub Actions. Four dashboard bugs fixed (state-wide incidents, donut chart, chart axis, average confidence and consensus). New screenshots, graph rebuilt. Team AWS server built in Sydney (IMD returns 404 there) |

Details of each change are in [`weather_platform_v2/CHANGELOG.md`](weather_platform_v2/CHANGELOG.md).

## Roadmap

- [ ] Collect and hand-label real posts; train and score the classifier
- [ ] Credibility model combining classifier output, corroboration, source trust and IMD match
- [x] Pipeline-to-dashboard export (JSON file)
- [ ] Replace the JSON file with a live API layer over the database
- [x] Live IMD ingestion (station observations via the IMD API)
- [ ] Official IMD district warnings (code ready; IMD's endpoint returns HTTP 500 for now)
- [x] Scheduled live updates without IMD (GitHub Actions, every 30 minutes)
- [ ] Run live updates with IMD on a server with a static IP (AWS server in Sydney built; IMD returns 404 there)
- [x] NDMA SACHET official alerts, USGS earthquakes and news headlines (no API keys)
- [ ] Social-media posts (Bluesky / Reddit need an account; Instagram and X need paid or approved API access)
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

