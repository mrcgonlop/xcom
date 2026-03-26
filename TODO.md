# TODO — Spain Paranormal-Ancient-Geological Map

> Track progress by checking boxes. Tasks are ordered by dependency.
> Each task includes the recommended model and effort level for Claude Code.

---

## Phase 1: Project Setup
- [x] **1.1** Initialize project directory structure per CLAUDE.md spec
  - Model: Sonnet | Effort: low
  - Create all directories: data/seed, data/raw, data/processed, data/analysis, scripts, web, docs
  - Copy seed GeoJSON into data/seed/

- [x] **1.2** Initialize package.json and Python virtual environment
  - Model: Sonnet | Effort: low
  - Python deps: requests, beautifulsoup4, pandas, geopandas, shapely, geopy, numpy, scipy
  - JS deps (CDN, no npm needed): leaflet@1.9, leaflet.markercluster, leaflet-sidebar-v2

---

## Phase 2: Data Acquisition — Paranormal Layer
> Depends on: 1.1

- [x] **2.1** Ingest Kaggle UFO Spain dataset (280 records with coordinates)
  - Model: Sonnet | Effort: medium
  - Source: https://www.kaggle.com/datasets/carlmcbrideellis/ufo-sightings-in-spain-1538-2023
  - Download CSV, parse, map columns to our GeoJSON schema
  - Deduplicate against seed data (match on coordinates ±0.01° and date)
  - Output: data/raw/kaggle_ufo_spain.csv + data/processed/kaggle_ufo_enriched.geojson

- [x] **2.2** Parse Spanish Air Force declassified file index
  - Model: Sonnet | Effort: medium
  - Source: https://bibliotecavirtualdefensa.es/BVMDefensa/exp_ovni/
  - Extract: case ID, date, location name, summary, classification
  - Geocode location names using Nominatim (bias: Spain bbox)
  - Output: data/raw/airforce_index.json + data/processed/airforce_cases.geojson

- [x] **2.3** Scrape Fundación Anomalía case database
  - Model: Sonnet | Effort: medium
  - Source: https://www.fundacionanomalia.org
  - Respect robots.txt, rate-limit 1 req/sec
  - Output: data/raw/fundacion_anomalia.json

- [x] **2.4** Compile haunted locations master list
  - Model: Sonnet | Effort: medium
  - Merge data from seed file + additional web sources
  - Geocode any entries missing coordinates
  - Output: data/processed/haunted_locations.geojson

- [x] **2.5** Merge all paranormal data into unified layer
  - Model: Sonnet | Effort: medium
  - Deduplicate across all sources (spatial + temporal matching)
  - Assign confidence scores based on source quality
  - Validate all coordinates fall within Spain bbox (-18.2, 27.6, 4.4, 43.8)
  - Output: **data/processed/paranormal.geojson**
  - Acceptance: ≥200 unique features, all with valid coords and sources

---

## Phase 3: Data Acquisition — Ancient Monuments Layer
> Depends on: 1.1

- [x] **3.1** Scrape Megalithic Portal — Spain entries
  - Model: Sonnet | Effort: medium
  - Source: https://www.megalithic.co.uk (filter: country=Spain)
  - Extract: name, type (dolmen, menhir, stone circle, etc.), coordinates, estimated age
  - Output: data/raw/megalithic_portal_spain.json

- [x] **3.2** Query Ministerio de Cultura — Bienes Inmuebles database
  - Model: Sonnet | Effort: medium
  - Source: https://www.culturaydeporte.gob.es/bienes/buscarBienes.do
  - Filter: category=Zona Arqueológica, period=Prehistoric/Protohistoric
  - Output: data/raw/ministerio_cultura_arqueologico.json

- [x] **3.3** Compile churches/monasteries built on pre-Christian sacred sites
  - Model: **Opus** | Effort: **high** (requires judgment about what qualifies)
  - Research known examples: Santiago de Compostela (pre-Roman necropolis), Montserrat, Covadonga, Guadalupe, etc.
  - Must document the evidence that a pre-Christian site exists underneath
  - Output: data/raw/christian_over_pagan.json

- [x] **3.4** Compile Talayotic sites (Balearic Islands)
  - Model: Sonnet | Effort: medium
  - Key sites: Talati de Dalt, Trepucó, Torre d'en Galmés, Naveta des Tudons
  - Source: Consell Insular de Menorca heritage database
  - Output: data/raw/talayotic_sites.json

- [x] **3.5** Merge all ancient monuments into unified layer
  - Model: Sonnet | Effort: medium
  - Filter: only sites ≥3000 years old OR documented pre-existing sacred site
  - Output: **data/processed/ancient_monuments.geojson**
  - Acceptance: ≥100 unique features

---

## Phase 4: Data Acquisition — Geological Layer
> Depends on: 1.1

- [x] **4.1** Extract IGME aquifer boundaries and major aquifer points
  - Model: Sonnet | Effort: medium
  - Source: https://www.igme.es/Hidrogeologia/
  - Focus on major aquifer systems: Guadalquivir, Duero, Ebro, Mancha aquifer
  - Output: data/raw/igme_aquifers.geojson (polygons or representative points)

- [x] **4.2** Compile volcanic zones
  - Model: Sonnet | Effort: medium
  - Canary Islands (all islands — active volcanism), Olot volcanic zone (Catalonia), Campo de Calatrava (Ciudad Real), Cabo de Gata (Almería)
  - Include recent eruptions: La Palma/Cumbre Vieja 2021
  - Output: data/raw/volcanic_zones.geojson

- [x] **4.3** Compile notable mineral/crystal sites
  - Model: Sonnet | Effort: medium
  - Geoda de Pulpí (Almería) — giant gypsum crystals
  - Almadén mercury mines (Ciudad Real) — UNESCO
  - Riotinto mines (Huelva) — ancient copper/sulfur
  - Las Médulas (León) — Roman gold mines
  - Atapuerca caves (Burgos) — geological + archaeological
  - Output: data/raw/mineral_sites.geojson

- [x] **4.4** Extract thermal/mineral spring locations
  - Model: Sonnet | Effort: medium
  - Spain has 100+ documented balnearios (thermal springs)
  - Source: Asociación Nacional de Estaciones Termales
  - Output: data/raw/thermal_springs.geojson

- [x] **4.5** Compile fault lines and seismic zones
  - Model: Sonnet | Effort: medium
  - Source: IGN seismic hazard maps
  - Major faults: Carboneras, Alhama de Murcia, Plasencia, etc.
  - Output: data/raw/fault_lines.geojson (LineString features)

- [x] **4.6** Merge all geological data into unified layer
  - Model: Sonnet | Effort: medium
  - Output: **data/processed/geology.geojson**
  - Acceptance: ≥80 unique features across all subcategories

---

## Phase 5: Interactive Map — Web View
> Depends on: 2.5, 3.5, 4.6 (can start scaffolding at 1.1)

- [x] **5.1** Scaffold HTML/CSS/JS structure
  - Model: Sonnet | Effort: medium
  - See WEB_SPEC.md for full UI specification
  - Single-page app, no build step, CDN dependencies only
  - Output: web/index.html, web/css/style.css, web/js/map.js

- [x] **5.2** Implement base map with tile layer selection
  - Model: Sonnet | Effort: low
  - Base layers: OpenStreetMap, Esri Satellite, CartoDB Dark Matter
  - Center on Spain: [40.0, -3.7], zoom 6

- [x] **5.3** Implement GeoJSON layer loading and layer toggle
  - Model: Sonnet | Effort: medium
  - Load all three processed GeoJSON files
  - Layer control with checkboxes for each major category
  - Custom marker icons per category (see WEB_SPEC.md color scheme)

- [x] **5.4** Implement marker popups with source links
  - Model: Sonnet | Effort: medium
  - Popup shows: name, date, description (truncated), confidence badge, source links
  - Source links open in new tab
  - Confidence shown as colored badge (green/yellow/red)

- [x] **5.5** Implement sidebar with filters
  - Model: Sonnet | Effort: medium
  - Filter by: subcategory checkboxes, confidence level, date range slider
  - Search box (filters by name or description text)
  - Feature count display per active filter

- [x] **5.6** Implement marker clustering
  - Model: Sonnet | Effort: low
  - Use Leaflet.markercluster
  - Cluster by layer (paranormal clusters separate from geological)
  - Spiderfied click expansion

- [x] **5.7** Implement heatmap toggle
  - Model: Sonnet | Effort: medium
  - Use Leaflet.heat
  - Toggle between marker view and heatmap view per layer
  - Useful for seeing density patterns

- [x] **5.8** Implement ley line overlay (placeholder until Phase 6)
  - Model: Sonnet | Effort: low
  - Load ley_lines.geojson if present
  - Render as dashed LineString with label
  - Toggle on/off independently

- [x] **5.9** Mobile responsiveness and polish
  - Model: Sonnet | Effort: medium
  - Collapsible sidebar on mobile
  - Touch-friendly marker interactions
  - Test at 375px, 768px, 1024px, 1440px widths

- [x] **5.10** Add statistics dashboard panel
  - Model: Sonnet | Effort: medium
  - Summary counts per layer and category
  - Quick stats: oldest entry, most recent, geographic spread
  - Optional: mini chart showing temporal distribution

---

## Phase 6: Spatial Analysis — Ley Line Detection
> Depends on: 2.5, 3.5, 4.6

- [x] **6.1** Implement collinearity testing algorithm
  - Model: **Opus** | Effort: **high**
  - See CLAUDE.md Phase 3 spec for algorithm details
  - Input: all three processed GeoJSON files
  - Parameters: tolerance band (default ±500m), min points per line (default 3)
  - Output: candidate alignments as GeoJSON LineStrings with metadata

- [x] **6.2** Implement Monte Carlo significance testing
  - Model: **Opus** | Effort: **high**
  - Generate N=10,000 random point sets matching real data density
  - For each random set, run same collinearity test
  - Calculate p-value for each real alignment
  - Output: significance scores appended to ley_lines.geojson

- [x] **6.3** Generate ley line report
  - Model: **Opus** | Effort: **high**
  - Rank all significant alignments
  - For each: list aligned points, layers represented, p-value, direction/bearing
  - Output: **data/analysis/ley_lines.geojson** + docs/ley_line_report.md

---

## Phase 7: Documentation & Deployment
> Depends on: 5.9, 6.3

- [x] **7.1** Write sources.md documentation
  - Model: Sonnet | Effort: medium
  - Full bibliography of all sources used, organized by layer
  - Note limitations and data quality caveats

- [x] **7.2** Create README.md for the project
  - Model: Sonnet | Effort: low

- [x] **7.3** Deploy to GitHub Pages
  - Model: Sonnet | Effort: low
  - Create .github/workflows/deploy.yml if using Actions
  - Or simple gh-pages branch push

---

## Progress Summary
| Phase | Tasks | Complete | Status |
|-------|-------|----------|--------|
| 1. Setup | 2 | 2 | **Complete** |
| 2. Paranormal data | 5 | 5 | **Complete** |
| 3. Ancient monuments | 5 | 5 | **Complete** |
| 4. Geology | 6 | 6 | **Complete** |
| 5. Web map | 10 | 10 | **Complete** |
| 6. Ley lines | 3 | 3 | **Complete** |
| 7. Deploy | 3 | 3 | **Complete** |
| 8. Expanded paranormal | 8 | 8 | **Complete** |
| 9. Abandoned + enrichment | 11 | 11 | **Complete** |
| **Total** | **53** | **53** | **100%** |

---

## Phase 8: Expanded Paranormal Data (Session 2)

- [x] **8.1** Compile Santa Compaña / ghost procession data (16 entries across Galicia + variants)
- [x] **8.2** Compile ball lightning (rayos en bola) reports (12 documented cases)
- [x] **8.3** Compile anomalous electrical phenomena (12 entries: earthquake lights, St. Elmo's fire, piezoelectric)
- [x] **8.4** Compile UFO close encounters with entities / CE-3 (20 cases, 1953-1980)
- [x] **8.5** Compile ghost apparition reports at historic sites (14 entries)
- [x] **8.6** Merge expanded data into paranormal.geojson (276 → 350 features)
- [x] **8.7** Re-run ley line analysis with 606-point dataset (new top findings)
- [x] **8.8** Update documentation (README, sources.md)

## Phase 9: Abandoned & Military Layer + Source Enrichment (Session 2)

- [x] **9.1** Enrich ball lightning, earthquake lights, Santa Compaña entries with multi-source references
- [x] **9.2** Compile abandoned buildings (10 entries: sanatoriums, stations, factories, estates)
- [x] **9.3** Compile ghost villages / España vacía (8 entries: Belchite, Granadilla, Ochate, Aceredo, etc.)
- [x] **9.4** Compile Civil War fortifications (7 entries: Ebro, Brunete, Jarama, Línea P, air raid shelters)
- [x] **9.5** Compile military bases (6 entries: Torrejón, Rota, Morón, Talavera la Real, etc.)
- [x] **9.6** Compile underground facilities (6 entries: Barcelona shelters, metro ghost stations, tunnels)
- [x] **9.7** Compile abandoned mines (8 entries: Riotinto, Almadén, Mazarrón, Pulpí geode, etc.)
- [x] **9.8** Update web frontend with 4th layer (red color scheme, icons, sidebar, CSS)
- [x] **9.9** Update deploy workflow for new GeoJSON
- [x] **9.10** Re-run ley line analysis with 4-layer dataset (651 points)
- [x] **9.11** Update documentation (README, sources.md, TODO.md)

---

## Wishlist — Future Sessions: Data Expansion & New Sources

> Ideas for deepening the catalogue, improving data quality, and adding new dimensions.
> Prioritized roughly by impact vs effort.

### HIGH PRIORITY — Untapped Paranormal Sources & Scraping Opportunities

- [ ] **W-HP01** Scrape **NUFORC databank** directly (nuforc.org/ndx/?id=loc) — browsable by country/location, can scrape Spain entries with dates, descriptions, and shape classifications. The raw HTML index pages are scrapable with BeautifulSoup. Expect 100-200 additional reports not in the Kaggle subset
  - URL: https://nuforc.org/databank/
  - Scraping: HTML tables, one page per state/country, paginated

- [ ] **W-HP02** Query the **MUFON API via RapidAPI** — returns MUFON database results including recent sightings with search/filter capability. Free tier available. MUFON has shared its European data with EuroUFO, including ~3,559 reports from 29 European countries (2019-2024)
  - API: https://rapidapi.com/jamesalester/api/ufo-sightings
  - Also: **UFO Aficionado API** — 88,000 reports, also on RapidAPI
  - Filter for Spain/Iberian peninsula coordinates

- [ ] **W-HP03** Scrape the new **Euro UFO Index** (euroufo.net + uapcheck.com) — a joint pilot project cataloguing 3,000+ reports from 43 nations with date, location, and sighting type, linking to original source organizations. Recently launched, actively growing toward 5,000 entries
  - URL: https://www.euroufo.net/
  - URL: https://www.uapcheck.com/
  - Focus: modern sightings (2019-2024) which are underrepresented in our current dataset

- [ ] **W-HP04** Contact **CEI (Centre d'Estudis Interplanetaris, Barcelona)** for access to the **CATIB archives** — Spain's oldest UFO research organization (founded 1958 by Antonio Ribera), maintains extensive report archives from the entire Iberian peninsula. Their publications include *Stendek* and *Papers d'OVNI*. The AFU (Archives for the Unexplained, Sweden) has digitized copies
  - URL: https://www.el-cei.org/
  - AFU archive: https://www.afu.se/centro-de-estudios-interplanetarios-cei-collections/
  - Particularly rich for **Catalonia** region where our dataset is thinner

- [ ] **W-HP05** Access **Project CUCO** data — Spain's national systematic UFO data collection program since 2002, extends beyond CEI's Catalonia focus to cover all of Spain. Recently integrated into EuroUFO barometer
  - Contact via LinkedIn: https://www.linkedin.com/company/proyecto-cuco/
  - Could yield hundreds of standardized post-2002 reports

- [ ] **W-HP06** Scrape the **Spanish-language Wikipedia** article on UFO sightings — `es.wikipedia.org/wiki/Avistamientos_de_ovnis_en_España` has significantly MORE cases than the English version we already used, including regional incidents not covered in English sources
  - URL: https://es.wikipedia.org/wiki/Avistamientos_de_ovnis_en_Espa%C3%B1a

- [ ] **W-HP07** Scrape **FOTOCAT blog** (fotocat.blogspot.com) by Vicente-Juan Ballester Olmos — 13,000+ photographic UFO cases worldwide, with Spain entries catalogued through 2008. The database is an Excel spreadsheet with 26 data columns (date, time, location, province, country, explanation, photographer, references). Not yet public in full, but blog posts contain case details and the author shares regional catalogues with researchers on request
  - Blog: https://fotocat.blogspot.com/
  - Contact: ballesterolmos@yahoo.es
  - Overview PDF: https://archive.org/download/fcproject/fcproject.pdf

- [ ] **W-HP08** Mine **Cuarto Milenio / Iker Jimenez** case archives — Spain's most-watched paranormal TV show (2005-present, 900+ episodes) has investigated hundreds of Spanish cases. Episode guides and case summaries are available on fan wikis, the show's website, and YouTube descriptions. Each episode typically covers 2-3 specific Spanish locations with names and dates
  - Approach: scrape episode lists, extract Spanish location names, geocode

- [ ] **W-HP09** Scrape **Grupo Hepta** case database — Spain's most respected paranormal investigation team, founded by Sol Blanco-Soler. Published extensively on haunted houses, poltergeist phenomena, and psicofonias (EVP recordings). Their cases include specific addresses and investigation dates
  - Reference: "Casas encantadas, tesoros y niños perdidos" (published case files)
  - URL: www.grupohepta.com

- [ ] **W-HP10** Query **data.world UFO datasets** — multiple curated UFO sighting datasets available for download, some with European/global coverage and lat/lon coordinates
  - URL: https://data.world/datasets/ufo
  - Also: https://data.world/timothyrenner/ufo-sightings

- [ ] **W-HP11** Scrape **Spanish newspaper digital archives** for historical paranormal reports — El Pais (elpais.com), El Mundo (elmundo.es), ABC (abc.es), and La Vanguardia (lavanguardia.com) all have searchable digital archives. Search terms: "ovni", "fenomeno paranormal", "casa encantada", "aparicion", "luces extranas"
  - High-value for: 1970s-1990s reports with specific dates and locations
  - ABC Hemeroteca (abc.es/hemeroteca) goes back to 1903

- [ ] **W-HP12** Scrape **SEIFE (Sociedad Espanola de Investigaciones de Fenomenos Extraños)** — national non-profit dedicated to paranormal research including haunted houses, poltergeist phenomena, disappearances, and unsolved cases. Maintains case archives
  - Investigate their web presence for case listings

- [ ] **W-HP13** Compile **psicofonias (EVP) recording locations** — Spain has a strong EVP research tradition. Known hotspots with documented recordings: Belchite, Cortijo Jurado, Castillo de Cardona, Hospital del Torax, Cementerio de Comillas. Could add location-specific EVP evidence metadata to existing haunted entries and discover new sites

- [ ] **W-HP14** Scrape **GEIPAN** (French UFO office, geipan.fr) for Pyrenean border-region cases — France's official government UAP investigation body publishes a public database with coordinates. Filter for cases near the Spanish border (Pyrenees, Basque Country, Catalonia)
  - URL: https://www.geipan.fr/
  - Their database is structured and scrapable

- [ ] **W-HP15** Access **Spanish military UFO research beyond Air Force** — the Spanish Navy (Armada) also investigated USOs (Unidentified Submerged Objects) particularly around the Strait of Gibraltar and Canary Islands. Less well-documented than Air Force files but referenced in J.J. Benitez's publications

### Paranormal Layer — Additional Expansions

- [ ] **W-P01** Download the actual Kaggle CSV via `kaggle` CLI (requires API key) and cross-reference our 84 compiled entries against the full 280-record dataset — expect ~150 new unique sightings with precise coordinates
- [ ] **W-P02** Parse the actual **Internet Archive OCR text** of Air Force expedientes — the `.chocr.html.gz` files contain witness descriptions, investigator conclusions, and detailed location data that could enrich our 75 entries
  - URL: https://archive.org/details/SpanishUFOFiles (individual file downloads)
- [ ] **W-P03** Add **crop circle reports** from Spain (Andalucia wheat fields, Castilla y Leon) — a category not yet represented

### Ancient Monuments Expansion

- [ ] **W-A01** Query **Wikidata SPARQL endpoint** for all archaeological sites in Spain with coordinates — could yield 500+ new entries with structured metadata
  - Query: `?item wdt:P17 wd:Q29; wdt:P31/wdt:P279* wd:Q839954; wdt:P625 ?coords`
- [ ] **W-A02** Scrape **Megalithic Portal** programmatically (500+ entries for Spain) — we have ~50 from manual compilation, this would 10x the megalithic layer
- [ ] **W-A03** Add **Iberian Rock Art of the Mediterranean Arc** sites — UNESCO serial property with 758 sites across eastern Spain, mostly with published coordinates
- [ ] **W-A04** Compile **Guanche aboriginal sites** in the Canary Islands — currently underrepresented with only 6 entries; at least 30-40 documented sites exist (Cueva Pintada, Cenobio de Valerón, Roque Bentayga, etc.)
- [ ] **W-A05** Add **Roman road network** as LineString features — the Via Augusta, Via de la Plata, and other routes often follow pre-Roman sacred alignments and could be significant for ley line analysis
- [ ] **W-A06** Query **Pleiades gazetteer** (pleiades.stoa.org) for ancient place data in Hispania — academic-quality classical archaeology coordinates

### Geology Expansion

- [ ] **W-G01** Download **IGME WFS/WMS layers** directly — aquifer polygons, fault line geometries, and geological unit boundaries as proper vector data instead of representative points
  - Viewer: https://info.igme.es/visor/
- [ ] **W-G02** Add **seismic event history** from IGN — earthquakes >3.0 magnitude as point features with date/magnitude, to correlate with paranormal sighting dates
- [ ] **W-G03** Compile **abandoned mines** database — Spain has thousands of historical mines (many with legends/paranormal associations); IGME maintains a catalogue
- [ ] **W-G04** Add **karst landscape boundaries** — many paranormal hotspots and ancient sites sit on karst geology; IGME publishes karst zone maps
- [ ] **W-G05** Download **geomagnetic field data** from IGME at higher resolution — our 7 magnetic anomaly points are representative but the actual anomaly map could reveal fine-grained correlations

### Analysis Enhancements

- [ ] **W-X01** Implement **temporal correlation analysis** — do paranormal sighting dates cluster around seismic events, volcanic activity, or geomagnetic storms?
- [ ] **W-X02** Add **nearest-neighbor analysis** — for each paranormal site, compute distance to nearest ancient monument and nearest geological feature; compare against random expectation
- [ ] **W-X03** Implement **kernel density estimation** per layer and compute **spatial cross-correlation** — are paranormal hotspots statistically closer to geological features than expected?
- [ ] **W-X04** Re-run ley line analysis with **expanded dataset** — more points should yield tighter, more significant alignments
- [ ] **W-X05** Add **bearing/orientation analysis** — do ley line candidates cluster around specific compass bearings? (e.g., solstice sunrise/sunset directions)
- [ ] **W-X06** Generate **Voronoi tessellation** of ancient sites to identify "sacred geometry" patterns

### Web Map Enhancements

- [ ] **W-M01** Add **timeline slider** with animation — scrub through centuries and watch sightings appear chronologically
- [ ] **W-M02** Implement **proximity highlight** — click a feature and highlight all other features within a configurable radius
- [ ] **W-M03** Add **export functionality** — download filtered data as GeoJSON or CSV
- [ ] **W-M04** Implement **compare mode** — split screen showing two different layer combinations side by side
- [ ] **W-M05** Add **photo/image gallery** for sites with available imagery (cave paintings, dolmen photos, etc.)
- [ ] **W-M06** Implement **route planner** — generate a driving/walking route connecting selected sites (mystery tourism itinerary)

### Data Quality

- [ ] **W-Q01** Audit all coordinates against satellite imagery — flag any that land in the sea or clearly wrong locations
- [ ] **W-Q02** Cross-reference duplicate detection between paranormal and ancient layers — some entries appear in both (e.g., cave sites with both archaeological and paranormal significance)
- [ ] **W-Q03** Add **Portuguese border region** data — many alignments and geological features cross the Spain-Portugal border; extending the dataset to western Iberia would strengthen the analysis
- [ ] **W-Q04** Verify all source URLs are still live — replace dead links with archive.org snapshots
