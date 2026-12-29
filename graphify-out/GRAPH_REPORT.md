# Graph Report - INDRA_SIH  (2026-12-29)

## Corpus Check
- 72 files · ~193,481 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 832 nodes · 1610 edges · 47 communities (37 shown, 10 thin omitted)
- Extraction: 95% EXTRACTED · 4% INFERRED · 0% AMBIGUOUS · INFERRED: 72 edges (avg confidence: 0.86)
- Token cost: 541,827 input · 0 output

## Community Hubs (Navigation)
- IMD Live Converter
- Text Cleaning and Lexicon
- IMD Client and News Fetch
- Project Docs and Deployment
- Incident Detail Screenshot
- Spam, Duplicates and Database
- Feeds Module (SACHET, USGS)
- Home Screenshot (Full Page)
- India Map Boundary Prep
- Dashboard Data Loading
- Map and Boundaries
- Home Page, Alerts and KPIs
- Analysis Screenshot
- Incident Report Panel
- TypeScript Config
- shadcn Component Config
- Package Manifest
- Help, Privacy, Navigation
- Dashboard Export
- Export and IMD Tests
- Analysis Page and Charts
- Filter Toolbar
- Classifier Training
- Live Update Orchestration
- Runtime Dependencies
- October Report: Dashboard
- October Report: Pipeline
- Old Incident Detail Screenshot
- SACHET Conversion and Tests
- Home Screenshot (Banner)
- Feed End-to-End Tests
- App Layout and Theme
- Dev Dependencies
- Feed Fetching
- Sources and Verification Docs
- ML Hazard Model
- Export Test Suite
- UI Button Primitive
- Spam and Relevance Tests
- Ingest Tests
- npm Scripts
- HazardModel Class
- Text Cleaning Tests
- Next.js Config
- pnpm Overrides
- PostCSS Config

## God Nodes (most connected - your core abstractions)
1. `INDRA Dashboard (Next.js on Vercel)` - 29 edges
2. `Data pipeline (landing to load)` - 22 edges
3. `convert_observations()` - 19 edges
4. `convert()` - 16 edges
5. `compilerOptions` - 16 edges
6. `Topbar()` - 15 edges
7. `react` - 15 edges
8. `run()` - 14 edges
9. `convert_sachet()` - 13 edges
10. `get()` - 13 edges

## Surprising Connections (you probably didn't know these)
- `11-step ingestion pipeline (v2)` --semantically_similar_to--> `Data pipeline (landing to load)`  [INFERRED] [semantically similar]
  weather_platform_v2/README.md → README.md
- `Known open items (MySQL, dedupe scope, IMD corrections)` --semantically_similar_to--> `Known bugs and limitations`  [INFERRED] [semantically similar]
  weather_platform_v2/CHANGELOG.md → README.md
- `indra-dataset.json (dashboard data file)` --conceptually_related_to--> `Pipeline-to-dashboard export (incident building)`  [INFERRED]
  dashboard_prototype_2/README.md → README.md
- `Source consensus (platform count)` --conceptually_related_to--> `AI Confidence Score`  [AMBIGUOUS]
  docs/screenshots/dashboard_incident_detail.png → Project Report/screenshots/dashboard_home.png
- `Filter Bar (State, District, Event type, Severity, Reset)` --conceptually_related_to--> `Live Incident Intelligence Map (India)`  [INFERRED]
  docs/screenshots/dashboard_home.png → Project Report/screenshots/dashboard_home.png

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Incident construction and verification** — project_report_indra_session_report_hybrid_rules_plus_model_labelling, project_report_indra_session_report_incident_grouping, project_report_indra_session_report_imd_verification_of_incidents, project_report_indra_session_report_incident_confidence_score [EXTRACTED 1.00]
- **Synthetic data to dashboard pipeline** — project_report_indra_session_report_generate_dataset_py, weather_platform_v2_ingest, weather_platform_v2_train_classifier, weather_platform_v2_export_dashboard, project_report_indra_session_report_indra_dataset_json, project_report_indra_session_report_dashboard_prototype_2 [EXTRACTED 1.00]
- **Post cleaning and tagging stages** — project_report_indra_session_report_spam_filter, project_report_indra_session_report_irrelevant_post_filter, project_report_indra_session_report_duplicate_removal, project_report_indra_session_report_rule_based_hazard_tagger, project_report_indra_session_report_post_credibility_scoring, project_report_indra_session_report_train_val_test_split_by_event [EXTRACTED 1.00]
- **Distinct Trust Metrics** — project_report_screenshots_dashboard_analysis_imd_verification, project_report_screenshots_dashboard_analysis_reliability_index, project_report_screenshots_dashboard_analysis_ai_confidence [EXTRACTED 1.00]
- **Ingestion to AI Processing Pipeline** — project_report_screenshots_dashboard_analysis_data_ingestion, project_report_screenshots_dashboard_analysis_kafka_stream, project_report_screenshots_dashboard_analysis_postgresql, project_report_screenshots_dashboard_analysis_ai_processing [INFERRED 0.85]
- **Alert Trust Signals (IMD verification, AI confidence, evidence tag)** — project_report_screenshots_dashboard_home_imd_bulletin_verification, project_report_screenshots_dashboard_home_ai_confidence_score, project_report_screenshots_dashboard_home_synthetic_pipeline_imd_evidence [INFERRED 0.85]
- **Filter, map and detail panel drill-down flow** — project_report_screenshots_dashboard_incident_detail_filter_bar, project_report_screenshots_dashboard_incident_detail_incident_map, project_report_screenshots_dashboard_incident_detail_incident_detail_panel [INFERRED 0.85]
- **Live data sources feeding the pipeline** — readme_imd_api, readme_ndma_sachet, readme_usgs_feed, readme_google_news_feed [EXTRACTED 1.00]
- **Filter, classify, score and verify flow** — readme_spam_relevance_dedupe, readme_hybrid_rules_model, readme_credibility_score, readme_incident_verification [EXTRACTED 1.00]
- **AWS refresh and publish flow** — readme_aws_deployment, readme_imd_api, readme_dashboard [INFERRED 0.85]
- **Situational awareness layout: map, state rollup, KPIs, alert stream** — docs_screenshots_dashboard_incident_map, docs_screenshots_dashboard_incident_report_panel, docs_screenshots_dashboard_kpi_cards, docs_screenshots_dashboard_alert_system [INFERRED 0.85]
- **Official records used to verify news reports** — docs_screenshots_dashboard_analysis_official_verification, docs_screenshots_dashboard_analysis_imd, docs_screenshots_dashboard_analysis_ndma_sachet, docs_screenshots_dashboard_analysis_usgs_earthquakes, docs_screenshots_dashboard_analysis_news_portal [EXTRACTED 1.00]
- **Separate trust metrics shown to users** — docs_screenshots_dashboard_analysis_reliability_index, docs_screenshots_dashboard_analysis_ai_confidence, docs_screenshots_dashboard_analysis_metric_distinction, docs_screenshots_dashboard_analysis_reliability_panel [INFERRED 0.85]
- **Coordinated incident overview: filters, map, state list, KPIs** — docs_screenshots_dashboard_home_filters, project_report_screenshots_dashboard_home_incident_map, docs_screenshots_dashboard_home_state_list, docs_screenshots_dashboard_home_kpi_cards [INFERRED 0.85]
- **Trust signals: source attribution, confidence, freshness** — docs_screenshots_dashboard_home_sachet, docs_screenshots_dashboard_home_ai_confidence, docs_screenshots_dashboard_home_freshness [INFERRED 0.75]
- **Per-incident trust signals** — project_report_screenshots_dashboard_home_ai_confidence_score, docs_screenshots_dashboard_incident_detail_reports_analyzed, docs_screenshots_dashboard_incident_detail_source_consensus, docs_screenshots_dashboard_incident_detail_source_attribution [INFERRED 0.95]
- **Map plus detail master-detail layout** — project_report_screenshots_dashboard_analysis_filter_bar, docs_screenshots_dashboard_incident_detail_geomap, docs_screenshots_dashboard_incident_detail_incident_report [INFERRED 0.85]

## Communities (47 total, 10 thin omitted)

### Community 0 - "IMD Live Converter"
Cohesion: 0.05
Nodes (25): aws_master(), codes(), colour_of(), convert(), convert_all(), convert_observations(), field(), lookups() (+17 more)

### Community 1 - "Text Cleaning and Lexicon"
Cohesion: 0.07
Nodes (28): Irrelevant-post filter, issue_time(), _hk(), normalize_hazard(), classify_hazard(), clean_text(), _consistent(), corroborate() (+20 more)

### Community 2 - "IMD Client and News Fetch"
Cohesion: 0.08
Nodes (18): fetch_news(), api_key(), auto_login(), credentials(), explain(), fetch(), get(), IMDError (+10 more)

### Community 3 - "Project Docs and Deployment"
Cohesion: 0.05
Nodes (37): Next.js agent rules (read bundled docs before coding), dashboard CLAUDE.md (imports AGENTS.md), INDRA Dashboard README, indra-dataset.json (dashboard data file), NEXT_PUBLIC_DATASET_URL override, Dashboard tech stack (Next.js, React, TypeScript, Tailwind), AWS deployment plan (EC2 Elastic IP, S3, cron), Google News headline feeds (public reports) (+29 more)

### Community 4 - "Incident Detail Screenshot"
Cohesion: 0.10
Nodes (34): Avalanche incident card (Jammu and Kashmir, High), Current reading shown as Not reported, Data freshness indicator (FRESH / LIVE), Live incident intelligence map, Selected incident report panel, Home, Analysis, Help, Privacy Policy navigation, Reports analyzed count, Severity colour legend (Critical, High, Moderate, Low) (+26 more)

### Community 5 - "Spam, Duplicates and Database"
Cohesion: 0.11
Nodes (10): Duplicate removal, Spam filter, Database, convert_news(), drop_id_conflicts(), export(), land_raw(), read_csv() (+2 more)

### Community 6 - "Feeds Module (SACHET, USGS)"
Cohesion: 0.10
Nodes (13): cap_time(), convert_usgs(), districts_named(), hazard_of(), issuer_name(), ist(), nearest_place(), newest() (+5 more)

### Community 7 - "Home Screenshot (Full Page)"
Cohesion: 0.10
Nodes (28): AI Confidence and Evidence Attribution, Alert System Stream (official alerts, IMD colour scale), Filter Bar (State, District, Event type, Severity, Reset), Fog Red Warning, Uttar Pradesh, Data Freshness Indicators (FRESH, LIVE, ONLINE), INDRA Header: National Disaster and Risk Analytics, IMD Red/Orange/Yellow Alert Tabs, KPI Cards (total reports, active, critical alerts, high-confidence) (+20 more)

### Community 8 - "India Map Boundary Prep"
Cohesion: 0.14
Nodes (20): feature_name(), fold(), geom_contains(), main(), perpendicular_distance(), pip_ok(), polygon_contains(), ring_contains() (+12 more)

### Community 9 - "Dashboard Data Loading"
Cohesion: 0.13
Nodes (23): buildIdMap(), FilterContext, FilterContextValue, FilterProvider(), NO_INCIDENTS, useFilters(), adaptAlertToDashboard(), adaptIncidentToDashboard() (+15 more)

### Community 10 - "Map and Boundaries"
Cohesion: 0.17
Nodes (22): IntelligenceMap(), asBoundaryGeometry(), BoundaryCollection, BoundaryFeature, BoundaryGeometry, extentFromBoundaries(), INDIA_BOUNDARY_DATASET, LoadedBoundaries (+14 more)

### Community 11 - "Home Page, Alerts and KPIs"
Cohesion: 0.21
Nodes (17): HomePage(), AlertSystem(), kpis(), KPISection(), Stat(), LiveIntelligence(), Panel(), computeDataFreshness() (+9 more)

### Community 12 - "Analysis Screenshot"
Cohesion: 0.12
Nodes (20): AI Classification Distribution (Avalanche 31, Heavy Snowfall 16, Fog 7), AI Confidence (classification certainty, avg 84%), AI Risk Intelligence Panel (event, state, severity, report count, confidence), Dataset Summary (16 incidents, 58 public reports, 1 critical, 84% avg confidence), AI Event Classification, Global Filters: State, District, Event type, Severity, IMD, Incidents by State (Uttarakhand 5, Jammu and Kashmir 2) (+12 more)

### Community 13 - "Incident Report Panel"
Cohesion: 0.14
Nodes (12): FilterState, testIncidents, districtOf(), SelectedIncidentReport(), SEVERITY_COLORS, SEVERITY_RANK, SeverityLevel, STATEWIDE (+4 more)

### Community 14 - "TypeScript Config"
Cohesion: 0.11
Nodes (18): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+10 more)

### Community 15 - "shadcn Component Config"
Cohesion: 0.11
Nodes (17): aliases, components, hooks, lib, ui, utils, iconLibrary, rsc (+9 more)

### Community 16 - "Package Manifest"
Cohesion: 0.11
Nodes (17): name, private, version, clsx, jsdom, postcss, react-dom, shadcn (+9 more)

### Community 17 - "Help, Privacy, Navigation"
Cohesion: 0.24
Nodes (12): HelpPage(), sections, NotFound(), PrivacyPage(), Navigation(), useTheme(), FreshnessDot(), Topbar() (+4 more)

### Community 18 - "Dashboard Export"
Cohesion: 0.24
Nodes (12): Incident grouping, build(), cluster(), imd_only_incidents(), imd_source_record(), iso(), issuer(), main() (+4 more)

### Community 20 - "Analysis Page and Charts"
Cohesion: 0.24
Nodes (10): AnalysisPage(), AnalysisView(), countBy(), Range, RANGES, Bars(), Donut(), useSharedFilters() (+2 more)

### Community 21 - "Filter Toolbar"
Cohesion: 0.17
Nodes (10): AdminState, defaultFilters, findJsonState(), getDistrictOptions(), STATE_NAME_MAP, SearchableSelect(), filterOptions, lifecycle (+2 more)

### Community 22 - "Classifier Training"
Cohesion: 0.18
Nodes (9): hand_labeled.csv hand-written test set, SQLite or MySQL database, Train/val/test split by event, load_posts(), load_model(), load_split(), main(), predict() (+1 more)

### Community 23 - "Live Update Orchestration"
Cohesion: 0.20
Nodes (6): convert_all(), main(), snapshot_time(), main(), run(), upload_s3()

### Community 24 - "Runtime Dependencies"
Cohesion: 0.15
Nodes (13): dependencies, @base-ui/react, class-variance-authority, clsx, lucide-react, next, react, react-dom (+5 more)

### Community 25 - "October Report: Dashboard"
Cohesion: 0.22
Nodes (13): Dashboard data reload and validation, dashboard_prototype_1, dashboard_prototype_2, indra-dataset.json, INDRA Disaster Risk Analysis Platform, INDRA Session Report, Nine dashboard bug fixes, Planned live API route over database (+5 more)

### Community 26 - "October Report: Pipeline"
Cohesion: 0.15
Nodes (11): generate_dataset.py, IMD bulletins, IMD verification of incidents, Incident confidence score, Pickle model files, Planned live feed ingestion, Planned report credibility score, Post credibility scoring (+3 more)

### Community 27 - "Old Incident Detail Screenshot"
Cohesion: 0.18
Nodes (13): AI Intelligence Block (Confidence, Reports Analyzed, Source Consensus), Current Reading Metric, INDRA Dashboard Incident Detail View, Filter Bar (State, District, Event Type, Severity, Reset), FRESH / LIVE Data Freshness Indicator, Header Status Bar (IST Time, Last Updated, Online, Theme, Refresh), Stacked District Incident Card (Gurugram: Cold Wave, Dust-Raising Winds), Incident Detail Panel (Selected Incident Report) (+5 more)

### Community 28 - "SACHET Conversion and Tests"
Cohesion: 0.21
Nodes (3): convert_sachet(), Sachet, sachet_dir()

### Community 29 - "Home Screenshot (Banner)"
Cohesion: 0.26
Nodes (12): Alert System (official alerts, Red/Orange/Yellow tabs), Data Freshness Indicators (FRESH, LIVE, ONLINE), Filter Bar (State, District, Event type, Severity), Header Nav and Status Bar (IST time, last updated, online, refresh), High-confidence Incidents (75%+), INDRA Dashboard Home View, IMD Colour Scale, Live Incident Intelligence Map (+4 more)

### Community 30 - "Feed End-to-End Tests"
Cohesion: 0.29
Nodes (5): write(), cap(), EndToEnd, NewsAndQuakes, write()

### Community 31 - "App Layout and Theme"
Cohesion: 0.22
Nodes (8): metadata, RootLayout(), viewport, Theme, ThemeContext, ThemeContextValue, ThemeProvider(), @vercel/analytics

### Community 32 - "Dev Dependencies"
Cohesion: 0.18
Nodes (11): devDependencies, jsdom, postcss, tailwindcss, @tailwindcss/postcss, @testing-library/react, @types/node, @types/react (+3 more)

### Community 33 - "Feed Fetching"
Cohesion: 0.22
Nodes (6): alert_ids(), fetch_all(), fetch_sachet(), fetch_usgs(), save(), Fetch

### Community 34 - "Sources and Verification Docs"
Cohesion: 0.28
Nodes (6): Data pipeline (landing to load), IMD API (key + JWT, IP-bound), NDMA SACHET CAP alerts, Pipeline-to-dashboard export (incident building), Settings via environment variables / git-ignored .env, USGS earthquake feed

### Community 37 - "UI Button Primitive"
Cohesion: 0.47
Nodes (5): Button(), buttonVariants, cn(), @base-ui/react, class-variance-authority

### Community 40 - "npm Scripts"
Cohesion: 0.40
Nodes (5): scripts, build, dev, start, test

### Community 45 - "pnpm Overrides"
Cohesion: 0.67
Nodes (3): hono, pnpm, overrides

## Ambiguous Edges - Review These
- `AI Confidence Score` → `Source consensus (platform count)`  [AMBIGUOUS]
  docs/screenshots/dashboard_incident_detail.png · relation: conceptually_related_to

## Knowledge Gaps
- **65 isolated node(s):** `jsdom`, `postcss`, `react-dom`, `shadcn`, `@svg-maps/india` (+60 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 303 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **10 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `INDRA Dashboard (Next.js on Vercel)` connect `Help, Privacy, Navigation` to `Sources and Verification Docs`, `Project Docs and Deployment`, `Dashboard Data Loading`, `Map and Boundaries`, `Home Page, Alerts and KPIs`, `Incident Report Panel`, `Analysis Page and Charts`, `Filter Toolbar`, `App Layout and Theme`?**
  _High betweenness centrality (0.291) - this node is a cross-community bridge._
- **What connects `jsdom`, `postcss`, `react-dom` to the rest of the system?**
  _65 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `IMD Live Converter` be split into smaller, more focused modules?**
  _Cohesion score 0.05443371378402107 - nodes in this community are weakly interconnected._
- **Why does `Data pipeline (landing to load)` connect `Sources and Verification Docs` to `Text Cleaning and Lexicon`, `ML Hazard Model`, `Project Docs and Deployment`, `Spam, Duplicates and Database`, `Export and IMD Tests`, `Live Update Orchestration`, `Feed End-to-End Tests`?**
  _High betweenness centrality (0.155) - this node is a cross-community bridge._
- **Should `Text Cleaning and Lexicon` be split into smaller, more focused modules?**
  _Cohesion score 0.06857142857142857 - nodes in this community are weakly interconnected._
- **Why does `Pipeline-to-dashboard export (incident building)` connect `Sources and Verification Docs` to `Help, Privacy, Navigation`, `Dashboard Export`, `Project Docs and Deployment`?**
  _High betweenness centrality (0.134) - this node is a cross-community bridge._

### Low-confidence Hints
_AMBIGUOUS edges — the extractor was unsure. Verify before acting on these._

- **What is the exact relationship between `AI Confidence Score` and `Source consensus (platform count)`?**
  _Edge tagged AMBIGUOUS (relation: conceptually_related_to) - confidence is low._