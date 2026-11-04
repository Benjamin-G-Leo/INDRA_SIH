# Graph Report - INDRA_SIH  (2026-11-04)

## Corpus Check
- 120 files · ~276,800 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 23 file(s) not represented in the graph (top: .csv 16, (none) 2, .db 2)

## Summary
- 810 nodes · 1462 edges · 55 communities (24 shown, 31 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 9 edges (avg confidence: 0.88)
- Token cost: 97,341 input · 0 output

## Community Hubs (Navigation)
- Dashboard Pages & Components
- Data Generator (v1)
- Ingest Pipeline (v1)
- Debug Scripts (JS)
- Processing & Hazard Rules (v1)
- Processing & Hazard Rules (v2)
- Database Layer
- ML Classifier & Dashboard Export
- Dashboard Docs & Data Contract
- Processing (Nested Copy)
- Help Page & Layout
- Map & Boundaries
- Boundary Prep Scripts
- Dashboard Data Source
- package.json
- tsconfig
- components.json (shadcn)
- Runtime Dependencies
- Dev Dependencies
- Place Lookup (Geo)
- Parsing & Text Tests
- Dashboard Export Tests
- IMD Parsing
- Button Component
- Spam & Relevance Tests
- Ingest Tests
- Spam & Relevance Tests (copy)
- Ingest Tests (copy)
- Spam & Relevance Tests (copy 2)
- Ingest Tests (copy 2)
- npm Scripts
- Lexicons (v1)
- Text Tests
- Lexicons (v2)
- Lexicons (Nested Copy)
- Text Tests (copy)
- Geography Tests
- Geography Tests (copy)
- Geography Tests (copy 2)
- Next Config
- pnpm Overrides
- PostCSS Config
- Parsing Tests
- Parsing Tests (copy)

## God Nodes (most connected - your core abstractions)
1. `compilerOptions` - 16 edges
2. `Topbar()` - 15 edges
3. `react` - 15 edges
4. `StaticPrototypeDataSource` - 14 edges
5. `Incident` - 11 edges
6. `Database` - 10 edges
7. `Database` - 10 edges
8. `Database` - 10 edges
9. `INDRA National Disaster Risk Analysis Platform` - 10 edges
10. `AnalysisView()` - 9 edges

## Surprising Connections (you probably didn't know these)
- `11-step ingestion pipeline (v2)` --semantically_similar_to--> `Data pipeline (landing to load)`  [INFERRED] [semantically similar]
  weather_platform_v2/README.md → README.md
- `Incident confidence formula (mean credibility)` --semantically_similar_to--> `Pipeline-to-dashboard export (incident building)`  [INFERRED] [semantically similar]
  dashboard_prototype_2/test-data/README.md → README.md
- `weather_platform_v2 CHANGELOG (Pass 1-3)` --conceptually_related_to--> `weather_platform CHANGELOG (Pass 1-2)`  [INFERRED]
  weather_platform_v2/CHANGELOG.md → weather_platform/CHANGELOG.md
- `weather_platform/weather_platform CHANGELOG (nested copy)` --semantically_similar_to--> `weather_platform CHANGELOG (Pass 1-2)`  [INFERRED] [semantically similar]
  weather_platform/weather_platform/CHANGELOG.md → weather_platform/CHANGELOG.md
- `India Weather and Disaster Platform v2 README` --conceptually_related_to--> `India Weather and Disaster Platform v1 (dataset + ingestion layer)`  [INFERRED]
  weather_platform_v2/README.md → weather_platform/README.md

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Pipeline to classifier to dashboard export flow** — readme_data_pipeline, readme_ml_hazard_classifier, readme_pipeline_to_dashboard_export, readme_dashboard [EXTRACTED 1.00]
- **v2 pipeline scripts (train, export, ingest)** — weather_platform_v2_train_classifier, weather_platform_v2_export_dashboard, weather_platform_v2_readme_ingestion_pipeline [INFERRED 0.85]

## Communities (55 total, 31 thin omitted)

### Community 0 - "Dashboard Pages & Components"
Cohesion: 0.05
Nodes (68): AnalysisPage(), HomePage(), AlertSystem(), AnalysisView(), countBy(), Range, RANGES, Bars() (+60 more)

### Community 1 - "Data Generator (v1)"
Cohesion: 0.07
Nodes (54): build_imd(), build_public(), centre_for(), fmt_metric(), fmt_ts(), imd_row(), jit(), make_dup() (+46 more)

### Community 2 - "Ingest Pipeline (v1)"
Cohesion: 0.08
Nodes (25): drop_id_conflicts(), evaluate(), export(), land_raw(), read_csv(), run(), show(), split_for() (+17 more)

### Community 3 - "Debug Scripts (JS)"
Cohesion: 0.05
Nodes (31): c, fs, lines, c, fs, lines, computeExpectedConfidence(), errors (+23 more)

### Community 4 - "Processing & Hazard Rules (v1)"
Cohesion: 0.08
Nodes (22): classify_hazard(), _consistent(), corroborate(), dedupe_imd(), dedupe_public(), detect_language(), find_place(), _jaccard() (+14 more)

### Community 5 - "Processing & Hazard Rules (v2)"
Cohesion: 0.08
Nodes (22): classify_hazard(), _consistent(), corroborate(), dedupe_imd(), dedupe_public(), detect_language(), find_place(), _jaccard() (+14 more)

### Community 6 - "Database Layer"
Cohesion: 0.08
Nodes (3): Database, Database, Database

### Community 7 - "ML Classifier & Dashboard Export"
Cohesion: 0.10
Nodes (16): build(), cluster(), iso(), load_posts(), main(), parse_dt(), reading(), season() (+8 more)

### Community 8 - "Dashboard Docs & Data Contract"
Cohesion: 0.08
Nodes (32): Next.js agent rules (read bundled docs before coding), dashboard CLAUDE.md (imports AGENTS.md), INDRA Dashboard README, indra-dataset.json (dashboard data file), NEXT_PUBLIC_DATASET_URL override, Dashboard tech stack (Next.js, React, TypeScript, Tailwind), Incident confidence formula (mean credibility), IMD observation count discrepancy (201 vs 200) (+24 more)

### Community 9 - "Processing (Nested Copy)"
Cohesion: 0.11
Nodes (14): clean_text(), clean_text(), classify_hazard(), clean_text(), corroborate(), dedupe_imd(), dedupe_public(), detect_language() (+6 more)

### Community 10 - "Help Page & Layout"
Cohesion: 0.13
Nodes (18): HelpPage(), sections, metadata, RootLayout(), viewport, NotFound(), PrivacyPage(), Navigation() (+10 more)

### Community 11 - "Map & Boundaries"
Cohesion: 0.16
Nodes (23): IntelligenceMap(), asBoundaryGeometry(), BoundaryCollection, BoundaryFeature, BoundaryGeometry, extentFromBoundaries(), INDIA_BOUNDARY_DATASET, LoadedBoundaries (+15 more)

### Community 12 - "Boundary Prep Scripts"
Cohesion: 0.15
Nodes (20): feature_name(), fold(), geom_contains(), main(), perpendicular_distance(), pip_ok(), polygon_contains(), ring_contains() (+12 more)

### Community 13 - "Dashboard Data Source"
Cohesion: 0.13
Nodes (5): IncidentDataSource, StaticPrototypeDataSource, CanonicalAlert, CanonicalIncident, PrototypeDataset

### Community 15 - "package.json"
Cohesion: 0.11
Nodes (18): name, private, version, clsx, jsdom, postcss, react-dom, shadcn (+10 more)

### Community 16 - "tsconfig"
Cohesion: 0.11
Nodes (18): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+10 more)

### Community 17 - "components.json (shadcn)"
Cohesion: 0.11
Nodes (17): aliases, components, hooks, lib, ui, utils, iconLibrary, rsc (+9 more)

### Community 18 - "Runtime Dependencies"
Cohesion: 0.15
Nodes (13): dependencies, @base-ui/react, class-variance-authority, clsx, lucide-react, next, react, react-dom (+5 more)

### Community 19 - "Dev Dependencies"
Cohesion: 0.18
Nodes (11): devDependencies, jsdom, postcss, tailwindcss, @tailwindcss/postcss, @testing-library/react, @types/node, @types/react (+3 more)

### Community 20 - "Place Lookup (Geo)"
Cohesion: 0.28
Nodes (7): find_place(), _k(), norm_district(), norm_state(), resolve_geo(), to_float(), valid_coord()

### Community 23 - "IMD Parsing"
Cohesion: 0.29
Nodes (4): _consistent(), parse_imd(), parse_number(), Reject

### Community 24 - "Button Component"
Cohesion: 0.47
Nodes (5): Button(), buttonVariants, cn(), @base-ui/react, class-variance-authority

### Community 31 - "npm Scripts"
Cohesion: 0.40
Nodes (5): scripts, build, dev, start, test

### Community 42 - "pnpm Overrides"
Cohesion: 0.67
Nodes (3): hono, pnpm, overrides

## Knowledge Gaps
- **23 isolated node(s):** `@svg-maps/india`, `react-dom`, `shadcn`, `tw-animate-css`, `@tailwindcss/postcss` (+18 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 333 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **31 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `India Weather and Disaster Platform v2 README` connect `Dashboard Docs & Data Contract` to `ML Classifier & Dashboard Export`?**
  _High betweenness centrality (0.034) - this node is a cross-community bridge._
- **What connects `@svg-maps/india`, `react-dom`, `shadcn` to the rest of the system?**
  _23 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Dashboard Pages & Components` be split into smaller, more focused modules?**
  _Cohesion score 0.050331731869137496 - nodes in this community are weakly interconnected._
- **Why does `react` connect `Dashboard Pages & Components` to `Help Page & Layout`, `Map & Boundaries`, `package.json`?**
  _High betweenness centrality (0.020) - this node is a cross-community bridge._
- **Should `Data Generator (v1)` be split into smaller, more focused modules?**
  _Cohesion score 0.07316118935837246 - nodes in this community are weakly interconnected._
- **Should `Ingest Pipeline (v1)` be split into smaller, more focused modules?**
  _Cohesion score 0.08140610545790934 - nodes in this community are weakly interconnected._
- **Should `Debug Scripts (JS)` be split into smaller, more focused modules?**
  _Cohesion score 0.04878048780487805 - nodes in this community are weakly interconnected._