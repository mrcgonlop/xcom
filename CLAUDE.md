# Spain Paranormal-Ancient-Geological Map Project

## Development Kit Files
- **CLAUDE.md** (this file) — Project overview, schema, architecture
- **TODO.md** — Task graph with 34 tasks across 7 phases, dependencies, model routing
- **WEB_SPEC.md** — Full UI/UX spec: layout, colors, markers, popups, sidebar, responsive design
- **SOURCES.md** — Data source manifest with URLs, formats, scraping patterns, geocoding config
- **data/seed/spain_paranormal_seed.geojson** — 42 hand-curated paranormal entries (start here)

Read TODO.md first to understand task dependencies. Read WEB_SPEC.md before building any frontend.
Read SOURCES.md before writing any scraping scripts.

## Project Overview
Multi-layered interactive geospatial map of Spain exploring correlations between:
1. **Paranormal sightings** (UFOs, hauntings, anomalous phenomena)
2. **Ancient monuments** (3,000+ years old, or modern structures over ancient sacred sites)
3. **Geological features** (aquifers, mineral deposits, volcanic activity, crystal caves)

The goal is to identify possible spatial correlations — particularly ley line candidates — between these three layers.

## Data Schema
All data uses GeoJSON (WGS84 / EPSG:4326). See `spain_paranormal_seed.geojson` for the seed format.

### Feature Properties (all layers)
```json
{
  "id": "PREFIX-ES-NNN",       // e.g. UFO-ES-001, ANCH-ES-001, GEO-ES-001
  "name": "English name",
  "name_es": "Spanish name",
  "category": "subcategory_tag",
  "date": "ISO date or approximate",
  "date_precision": "day|month|year|decade|century|millennium",
  "description": "Detailed description",
  "confidence": "high|medium|low",
  "sources": [{ "title": "", "url": "", "type": "" }],
  "tags": ["searchable", "tags"]
}
```

### Layer 1: Paranormal (prefix: UFO-, PARA-, HAUNT-, CRYPT-)
Categories: `ufo_sighting`, `ufo_encounter`, `ufo_abduction`, `ufo_military`, `haunted_building`, `haunted_village`, `paranormal_phenomenon`, `cryptid_entity`

### Layer 2: Ancient Monuments (prefix: ANCH-)
Categories: `megalithic` (dolmens, menhirs, stone circles), `cave_site` (inhabited caves 3k+ yr), `fortified_settlement` (castros, oppida), `phoenician_carthaginian`, `roman_over_ancient` (Roman site over pre-Roman sacred site), `visigoth_over_ancient`, `christian_over_pagan` (church/monastery built on pre-Christian sacred site), `talayotic` (Balearic Islands)

### Layer 3: Geology (prefix: GEO-)
Categories: `aquifer`, `thermal_spring`, `volcanic_zone`, `crystal_formation`, `mineral_deposit`, `fault_line`, `magnetic_anomaly`, `cave_system`

## Phase 2: Scraping & Enrichment (Claude Code — Sonnet 4.6)

### Paranormal data sources to scrape
- **Spanish Air Force declassified files**: https://bibliotecavirtualdefensa.es (80 reports, 1962-1995)
- **Kaggle dataset**: https://www.kaggle.com/datasets/carlmcbrideellis/ufo-sightings-in-spain-1538-2023 (280 sightings with coords)
- **Fundación Anomalía**: https://www.fundacionanomalia.org
- **Internet Archive — Spanish UFO Files**: https://archive.org/details/SpanishUFOFiles

### Ancient monuments sources
- **Ministerio de Cultura — Bienes Inmuebles**: https://www.culturaydeporte.gob.es/bienes/buscarBienes.do
- **Megalithic Portal**: https://www.megalithic.co.uk (filter: Spain)
- **CSIC archaeological databases**
- **UNESCO World Heritage Sites in Spain** (filter for prehistoric)

### Geological sources
- **IGME (Instituto Geológico y Minero de España)**: https://www.igme.es
  - Aquifer maps: https://www.igme.es/Hidrogeologia/
  - Mineral deposits inventory
- **IGN (Instituto Geográfico Nacional)**: Volcanic zones, seismic data
- **Geode de Pulpí** (crystal cave): specific coords needed
- Canary Islands volcanic data, Campo de Calatrava, Olot volcanic zone

### Scraping approach
```python
# Use requests + BeautifulSoup for HTML sources
# Use pandas for CSV/tabular data (Kaggle)
# Use geopy.geocoders.Nominatim for geocoding place names
# Rate-limit all requests (1 req/sec for public APIs)
# Store raw scraped data in data/raw/
# Store processed GeoJSON in data/processed/
```

### Geocoding pipeline
1. Extract place names from scraped text
2. Geocode with Nominatim (OpenStreetMap), bias to Spain bbox
3. Cross-reference with known coordinates in seed data
4. Manual review for ambiguous matches
5. Assign confidence score based on geocoding quality

## Phase 3: Analysis & Ley Lines (Claude Code — Opus 4.6, /effort high)

### Ley line detection algorithm
1. **Point extraction**: Flatten all three layers into a single point set with category tags
2. **Collinearity test**: For every pair of high-confidence ancient sites, check if other points (from any layer) fall within a tolerance band (e.g., ±500m) of the line connecting them
3. **Statistical significance**: Compare against Monte Carlo simulation with random point placement (same density, same geographic distribution) to establish baseline
4. **Scoring**: Rank line candidates by:
   - Number of aligned points
   - Diversity of layers represented (paranormal + ancient + geological = highest)
   - Statistical deviation from random expectation
   - Historical significance of anchor points
5. **Output**: GeoJSON LineString features for significant alignments

### Spatial analysis tools
```python
# shapely — geometric operations
# scipy.spatial — nearest neighbor, distance matrices
# numpy — linear algebra for collinearity
# geopandas — spatial joins
# pyproj — coordinate transformations
```

## Phase 4: Interactive Map (Claude Code — Sonnet 4.6)

### Tech stack
- **Leaflet.js** or **Mapbox GL JS** for map rendering
- **GeoJSON** as the native data format
- Toggle layers on/off per category
- Click markers for popup with description + source links
- Filter by confidence level, date range, subcategory
- Ley line overlay toggle (from Phase 3 output)
- Heatmap mode for density visualization
- Search by name or location

### Hosting
- Static site (GitHub Pages or Netlify)
- No backend needed — all data in GeoJSON files

## File Structure
```
project/
├── CLAUDE.md                          # This file
├── data/
│   ├── seed/
│   │   └── spain_paranormal_seed.geojson
│   ├── raw/                           # Scraped data
│   ├── processed/                     # Cleaned GeoJSON per layer
│   │   ├── paranormal.geojson
│   │   ├── ancient_monuments.geojson
│   │   └── geology.geojson
│   └── analysis/
│       └── ley_lines.geojson
├── scripts/
│   ├── scrape_*.py                    # Scraping scripts
│   ├── geocode.py                     # Geocoding pipeline
│   ├── analyze_alignments.py          # Ley line detection
│   └── generate_heatmap.py
├── web/
│   ├── index.html
│   ├── map.js
│   └── style.css
└── docs/
    └── sources.md                     # Source documentation
```

## Model Routing Guide
| Task | Model | Effort | Why |
|------|-------|--------|-----|
| Scraping scripts | Sonnet 4.6 | medium | Routine coding |
| Geocoding pipeline | Sonnet 4.6 | medium | Standard data processing |
| Ley line algorithm | **Opus 4.6** | **high** | Complex spatial reasoning |
| Statistical analysis | **Opus 4.6** | **high** | Mathematical rigor needed |
| Map frontend | Sonnet 4.6 | medium | Standard web dev |
| Data curation decisions | **Opus 4.6** | **high** | Judgment calls on sources |
