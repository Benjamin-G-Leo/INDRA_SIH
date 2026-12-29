# Graph Report - INDRA_SIH  (2026-12-29)

## Corpus Check
- 73 files · ~194,852 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 824 nodes · 1550 edges · 43 communities (37 shown, 6 thin omitted)
- Extraction: 96% EXTRACTED · 4% INFERRED · 0% AMBIGUOUS · INFERRED: 67 edges (avg confidence: 0.85)
- Token cost: 200,632 input · 0 output

## Community Hubs (Navigation)
- IMD Live Converter
- IMD API Client
- Live Update and Tests
- Docs, Deployment and Refresh
- Text Cleaning and Scoring
- Incident Detail Screenshot
- Feeds Module
- Spam, Duplicates and Database
- Home Screenshot (Full Page)
- India Map Boundary Prep
- Layout, Help and Navigation
- Dashboard Data Loading
- Map and Boundaries
- Analysis Screenshot
- TypeScript Config
- shadcn Component Config
- Incident Report Panel
- Home Page, Alerts and KPIs
- Dashboard Export
- CAP Alert Parsing
- SACHET Conversion and Tests
- Package Manifest
- Analysis Page and Charts
- Filter Toolbar
- Classifier Training
- Runtime Dependencies
- October Report: Dashboard
- October Report: Pipeline
- Old Incident Detail Screenshot
- Home Screenshot (Banner)
- Dev Dependencies
- Freshness and Source Helpers
- ML Hazard Model
- News Conversion and Tests
- UI Button Primitive
- Feed Fetch Tests
- Ingest Tests
- npm Scripts
- Near-duplicate Detection
- Next.js Config
- pnpm Overrides
- PostCSS Config

## God Nodes (most connected - your core abstractions)
1. `convert_observations()` - 19 edges
2. `convert()` - 16 edges
3. `compilerOptions` - 16 edges
4. `Topbar()` - 15 edges
5. `react` - 15 edges
6. `run()` - 14 edges
7. `get()` - 13 edges
8. `convert_news()` - 13 edges
9. `Client` - 12 edges
10. `Database` - 12 edges

## Surprising Connections (you probably didn't know these)
- `NDMA SACHET Alerts` --shares_data_with--> `Incident chaining and official verification`  [EXTRACTED]
  docs/screenshots/dashboard_analysis.png → README.md
- `NEXT_PUBLIC_DATASET_URL override` --conceptually_related_to--> `AWS deployment (EC2, Elastic IP, S3, IAM role, cron)`  [INFERRED]
  dashboard_prototype_2/README.md → README.md
- `boto3 (S3 upload)` --conceptually_related_to--> `AWS deployment (EC2, Elastic IP, S3, IAM role, cron)`  [INFERRED]
  weather_platform_v2/requirements.txt → README.md
- `Source consensus (platform count)` --conceptually_related_to--> `AI Confidence Score`  [AMBIGUOUS]
  docs/screenshots/dashboard_incident_detail.png → Project Report/screenshots/dashboard_home.png
- `Filter Bar (State, District, Event type, Severity, Reset)` --conceptually_related_to--> `Live Incident Intelligence Map (India)`  [INFERRED]
  docs/screenshots/dashboard_home.png → Project Report/screenshots/dashboard_home.png

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Official records used to verify news reports** — docs_screenshots_dashboard_analysis_official_verification, docs_screenshots_dashboard_analysis_imd, docs_screenshots_dashboard_analysis_ndma_sachet, docs_screenshots_dashboard_analysis_usgs_earthquakes, docs_screenshots_dashboard_analysis_news_portal [EXTRACTED 1.00]
- **Incident construction and verification** — project_report_indra_session_report_hybrid_rules_plus_model_labelling, project_report_indra_session_report_incident_grouping, project_report_indra_session_report_imd_verification_of_incidents, project_report_indra_session_report_incident_confidence_score [EXTRACTED 1.00]
- **Synthetic data to dashboard pipeline** — project_report_indra_session_report_generate_dataset_py, weather_platform_v2_ingest, weather_platform_v2_train_classifier, weather_platform_v2_export_dashboard, project_report_indra_session_report_indra_dataset_json, project_report_indra_session_report_dashboard_prototype_2 [EXTRACTED 1.00]
- **Post cleaning and tagging stages** — project_report_indra_session_report_spam_filter, project_report_indra_session_report_irrelevant_post_filter, project_report_indra_session_report_duplicate_removal, project_report_indra_session_report_rule_based_hazard_tagger, project_report_indra_session_report_post_credibility_scoring, project_report_indra_session_report_train_val_test_split_by_event [EXTRACTED 1.00]
- **Distinct Trust Metrics** — project_report_screenshots_dashboard_analysis_imd_verification, project_report_screenshots_dashboard_analysis_reliability_index, project_report_screenshots_dashboard_analysis_ai_confidence [EXTRACTED 1.00]
- **Trust signals: source attribution, confidence, freshness** — docs_screenshots_dashboard_home_sachet, docs_screenshots_dashboard_home_ai_confidence, docs_screenshots_dashboard_home_freshness [INFERRED 0.75]
- **Separate trust metrics shown to users** — docs_screenshots_dashboard_analysis_reliability_index, docs_screenshots_dashboard_analysis_ai_confidence, docs_screenshots_dashboard_analysis_metric_distinction, docs_screenshots_dashboard_analysis_reliability_panel [INFERRED 0.85]
- **Coordinated incident overview: filters, map, state list, KPIs** — docs_screenshots_dashboard_home_filters, project_report_screenshots_dashboard_home_incident_map, docs_screenshots_dashboard_home_state_list, docs_screenshots_dashboard_home_kpi_cards [INFERRED 0.85]
- **Map plus detail master-detail layout** — project_report_screenshots_dashboard_analysis_filter_bar, docs_screenshots_dashboard_incident_detail_geomap, docs_screenshots_dashboard_incident_detail_incident_report [INFERRED 0.85]
- **Situational awareness layout: map, state rollup, KPIs, alert stream** — docs_screenshots_dashboard_incident_map, docs_screenshots_dashboard_incident_report_panel, docs_screenshots_dashboard_kpi_cards, docs_screenshots_dashboard_alert_system [INFERRED 0.85]
- **Ingestion to AI Processing Pipeline** — project_report_screenshots_dashboard_analysis_data_ingestion, project_report_screenshots_dashboard_analysis_kafka_stream, project_report_screenshots_dashboard_analysis_postgresql, project_report_screenshots_dashboard_analysis_ai_processing [INFERRED 0.85]
- **Alert Trust Signals (IMD verification, AI confidence, evidence tag)** — project_report_screenshots_dashboard_home_imd_bulletin_verification, project_report_screenshots_dashboard_home_ai_confidence_score, project_report_screenshots_dashboard_home_synthetic_pipeline_imd_evidence [INFERRED 0.85]
- **Filter, map and detail panel drill-down flow** — project_report_screenshots_dashboard_incident_detail_filter_bar, project_report_screenshots_dashboard_incident_detail_incident_map, project_report_screenshots_dashboard_incident_detail_incident_detail_panel [INFERRED 0.85]
- **Per-incident trust signals** — project_report_screenshots_dashboard_home_ai_confidence_score, docs_screenshots_dashboard_incident_detail_reports_analyzed, docs_screenshots_dashboard_incident_detail_source_consensus, docs_screenshots_dashboard_incident_detail_source_attribution [INFERRED 0.95]
- **Live data sources verified into incidents** — readme_imd_api, docs_screenshots_dashboard_analysis_ndma_sachet, readme_usgs_feed, readme_news_headlines, readme_incident_verification [EXTRACTED 1.00]
- **Scheduled refresh and publish flow** — _github_workflows_live_update_workflow, weather_platform_v2_update_live, _github_workflows_live_update_data_push, readme_indra_dataset, readme_vercel [EXTRACTED 1.00]

## Communities (43 total, 6 thin omitted)

### Community 0 - "IMD Live Converter"
Cohesion: 0.05
Nodes (26): aws_master(), codes(), colour_of(), convert(), convert_all(), convert_observations(), field(), issue_time() (+18 more)

### Community 1 - "IMD API Client"
Cohesion: 0.08
Nodes (18): api_key(), auto_login(), credentials(), explain(), fetch(), get(), IMDError, jwt_expiry() (+10 more)

### Community 2 - "Live Update and Tests"
Cohesion: 0.06
Nodes (10): ExportTest, UpdateOptions, Filters, Geography, Parsing, pub(), Text, main() (+2 more)

### Community 3 - "Docs, Deployment and Refresh"
Cohesion: 0.05
Nodes (31): Bot commit and push of dataset to main, SACHET CAP file cache, Live data update GitHub Actions workflow, Next.js agent rules (read bundled docs before coding), dashboard CLAUDE.md (imports AGENTS.md), INDRA Dashboard README, indra-dataset.json (dashboard data file), NEXT_PUBLIC_DATASET_URL override (+23 more)

### Community 4 - "Text Cleaning and Scoring"
Cohesion: 0.09
Nodes (21): normalize_hazard(), classify_hazard(), clean_text(), _consistent(), corroborate(), dedupe_imd(), detect_language(), find_place() (+13 more)

### Community 5 - "Incident Detail Screenshot"
Cohesion: 0.10
Nodes (34): Avalanche incident card (Jammu and Kashmir, High), Current reading shown as Not reported, Data freshness indicator (FRESH / LIVE), Live incident intelligence map, Selected incident report panel, Home, Analysis, Help, Privacy Policy navigation, Reports analyzed count, Severity colour legend (Critical, High, Moderate, Low) (+26 more)

### Community 6 - "Feeds Module"
Cohesion: 0.11
Nodes (16): alert_ids(), convert_all(), convert_usgs(), fetch_all(), fetch_news(), fetch_sachet(), fetch_usgs(), ist() (+8 more)

### Community 7 - "Spam, Duplicates and Database"
Cohesion: 0.12
Nodes (9): Duplicate removal, Spam filter, Database, drop_id_conflicts(), export(), land_raw(), read_csv(), run() (+1 more)

### Community 8 - "Home Screenshot (Full Page)"
Cohesion: 0.10
Nodes (28): AI Confidence and Evidence Attribution, Alert System Stream (official alerts, IMD colour scale), Filter Bar (State, District, Event type, Severity, Reset), Fog Red Warning, Uttar Pradesh, Data Freshness Indicators (FRESH, LIVE, ONLINE), INDRA Header: National Disaster and Risk Analytics, IMD Red/Orange/Yellow Alert Tabs, KPI Cards (total reports, active, critical alerts, high-confidence) (+20 more)

### Community 9 - "India Map Boundary Prep"
Cohesion: 0.14
Nodes (20): feature_name(), fold(), geom_contains(), main(), perpendicular_distance(), pip_ok(), polygon_contains(), ring_contains() (+12 more)

### Community 10 - "Layout, Help and Navigation"
Cohesion: 0.13
Nodes (18): HelpPage(), sections, metadata, RootLayout(), viewport, NotFound(), PrivacyPage(), Navigation() (+10 more)

### Community 11 - "Dashboard Data Loading"
Cohesion: 0.13
Nodes (23): buildIdMap(), FilterContext, FilterContextValue, FilterProvider(), NO_INCIDENTS, useFilters(), adaptAlertToDashboard(), adaptIncidentToDashboard() (+15 more)

### Community 12 - "Map and Boundaries"
Cohesion: 0.17
Nodes (22): IntelligenceMap(), asBoundaryGeometry(), BoundaryCollection, BoundaryFeature, BoundaryGeometry, extentFromBoundaries(), INDIA_BOUNDARY_DATASET, LoadedBoundaries (+14 more)

### Community 13 - "Analysis Screenshot"
Cohesion: 0.12
Nodes (20): AI Classification Distribution (Avalanche 31, Heavy Snowfall 16, Fog 7), AI Confidence (classification certainty, avg 84%), AI Risk Intelligence Panel (event, state, severity, report count, confidence), Dataset Summary (16 incidents, 58 public reports, 1 critical, 84% avg confidence), AI Event Classification, Global Filters: State, District, Event type, Severity, IMD, Incidents by State (Uttarakhand 5, Jammu and Kashmir 2) (+12 more)

### Community 14 - "TypeScript Config"
Cohesion: 0.11
Nodes (18): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+10 more)

### Community 15 - "shadcn Component Config"
Cohesion: 0.11
Nodes (17): aliases, components, hooks, lib, ui, utils, iconLibrary, rsc (+9 more)

### Community 16 - "Incident Report Panel"
Cohesion: 0.14
Nodes (11): FilterState, testIncidents, districtOf(), SelectedIncidentReport(), SEVERITY_COLORS, SEVERITY_RANK, SeverityLevel, STATEWIDE (+3 more)

### Community 17 - "Home Page, Alerts and KPIs"
Cohesion: 0.30
Nodes (12): HomePage(), AlertSystem(), kpis(), KPISection(), Stat(), LiveIntelligence(), Panel(), Incident (+4 more)

### Community 18 - "Dashboard Export"
Cohesion: 0.24
Nodes (12): Incident grouping, build(), cluster(), imd_only_incidents(), imd_source_record(), iso(), issuer(), main() (+4 more)

### Community 19 - "CAP Alert Parsing"
Cohesion: 0.15
Nodes (8): Irrelevant-post filter, cap_time(), districts_named(), hazard_of(), issuer_name(), parse_alert(), place_of(), _hk()

### Community 20 - "SACHET Conversion and Tests"
Cohesion: 0.17
Nodes (5): convert_sachet(), cap(), EndToEnd, Sachet, sachet_dir()

### Community 21 - "Package Manifest"
Cohesion: 0.12
Nodes (15): name, private, version, jsdom, postcss, react-dom, shadcn, @svg-maps/india (+7 more)

### Community 22 - "Analysis Page and Charts"
Cohesion: 0.24
Nodes (10): AnalysisPage(), AnalysisView(), countBy(), Range, RANGES, Bars(), Donut(), useSharedFilters() (+2 more)

### Community 23 - "Filter Toolbar"
Cohesion: 0.17
Nodes (10): AdminState, defaultFilters, findJsonState(), getDistrictOptions(), STATE_NAME_MAP, SearchableSelect(), filterOptions, lifecycle (+2 more)

### Community 24 - "Classifier Training"
Cohesion: 0.18
Nodes (9): hand_labeled.csv hand-written test set, SQLite or MySQL database, Train/val/test split by event, load_posts(), load_model(), load_split(), main(), predict() (+1 more)

### Community 25 - "Runtime Dependencies"
Cohesion: 0.15
Nodes (13): dependencies, @base-ui/react, class-variance-authority, clsx, lucide-react, next, react, react-dom (+5 more)

### Community 26 - "October Report: Dashboard"
Cohesion: 0.22
Nodes (13): Dashboard data reload and validation, dashboard_prototype_1, dashboard_prototype_2, indra-dataset.json, INDRA Disaster Risk Analysis Platform, INDRA Session Report, Nine dashboard bug fixes, Planned live API route over database (+5 more)

### Community 27 - "October Report: Pipeline"
Cohesion: 0.15
Nodes (11): generate_dataset.py, IMD bulletins, IMD verification of incidents, Incident confidence score, Pickle model files, Planned live feed ingestion, Planned report credibility score, Post credibility scoring (+3 more)

### Community 28 - "Old Incident Detail Screenshot"
Cohesion: 0.18
Nodes (13): AI Intelligence Block (Confidence, Reports Analyzed, Source Consensus), Current Reading Metric, INDRA Dashboard Incident Detail View, Filter Bar (State, District, Event Type, Severity, Reset), FRESH / LIVE Data Freshness Indicator, Header Status Bar (IST Time, Last Updated, Online, Theme, Refresh), Stacked District Incident Card (Gurugram: Cold Wave, Dust-Raising Winds), Incident Detail Panel (Selected Incident Report) (+5 more)

### Community 29 - "Home Screenshot (Banner)"
Cohesion: 0.26
Nodes (12): Alert System (official alerts, Red/Orange/Yellow tabs), Data Freshness Indicators (FRESH, LIVE, ONLINE), Filter Bar (State, District, Event type, Severity), Header Nav and Status Bar (IST time, last updated, online, refresh), High-confidence Incidents (75%+), INDRA Dashboard Home View, IMD Colour Scale, Live Incident Intelligence Map (+4 more)

### Community 30 - "Dev Dependencies"
Cohesion: 0.18
Nodes (11): devDependencies, jsdom, postcss, tailwindcss, @tailwindcss/postcss, @testing-library/react, @types/node, @types/react (+3 more)

### Community 31 - "Freshness and Source Helpers"
Cohesion: 0.31
Nodes (8): computeFreshness(), DATA_STALE_AFTER_MS, formatTimestamp(), isImdOnly(), OFFICIAL_SOURCES, officialIssuer(), clsx, tailwind-merge

### Community 33 - "News Conversion and Tests"
Cohesion: 0.31
Nodes (4): convert_news(), split_for(), NewsAndQuakes, write()

### Community 34 - "UI Button Primitive"
Cohesion: 0.47
Nodes (5): Button(), buttonVariants, cn(), @base-ui/react, class-variance-authority

### Community 37 - "npm Scripts"
Cohesion: 0.40
Nodes (5): scripts, build, dev, start, test

### Community 39 - "Near-duplicate Detection"
Cohesion: 0.50
Nodes (3): dedupe_public(), _jaccard(), _tri()

### Community 41 - "pnpm Overrides"
Cohesion: 0.67
Nodes (3): hono, pnpm, overrides

## Ambiguous Edges - Review These
- `Source consensus (platform count)` → `AI Confidence Score`  [AMBIGUOUS]
  docs/screenshots/dashboard_incident_detail.png · relation: conceptually_related_to

## Knowledge Gaps
- **64 isolated node(s):** `jsdom`, `postcss`, `react-dom`, `shadcn`, `@svg-maps/india` (+59 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 306 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **6 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `NDMA SACHET Alerts` connect `Analysis Screenshot` to `Docs, Deployment and Refresh`, `Feeds Module`?**
  _High betweenness centrality (0.029) - this node is a cross-community bridge._
- **What connects `jsdom`, `postcss`, `react-dom` to the rest of the system?**
  _64 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `IMD Live Converter` be split into smaller, more focused modules?**
  _Cohesion score 0.0525879917184265 - nodes in this community are weakly interconnected._
- **Should `IMD API Client` be split into smaller, more focused modules?**
  _Cohesion score 0.07607843137254902 - nodes in this community are weakly interconnected._
- **Should `Live Update and Tests` be split into smaller, more focused modules?**
  _Cohesion score 0.05877551020408163 - nodes in this community are weakly interconnected._
- **Should `Docs, Deployment and Refresh` be split into smaller, more focused modules?**
  _Cohesion score 0.052564102564102565 - nodes in this community are weakly interconnected._

### Low-confidence Hints
_AMBIGUOUS edges — the extractor was unsure. Verify before acting on these._

- **What is the exact relationship between `Source consensus (platform count)` and `AI Confidence Score`?**
  _Edge tagged AMBIGUOUS (relation: conceptually_related_to) - confidence is low._