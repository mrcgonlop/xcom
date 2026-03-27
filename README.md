# Spain Paranormal-Ancient-Geological Map

Interactive geospatial map exploring correlations between paranormal sightings, ancient monuments, and geological features across Spain — including statistically tested ley line candidates.

## Live Map

Open `web/index.html` in a browser (requires a local HTTP server for data loading):

```bash
python -m http.server 8080
# Then open http://localhost:8080/web/
```

Or deploy to any static hosting (GitHub Pages, Netlify, etc.).

## Data Layers

| Layer | Features | Categories |
|-------|----------|------------|
| **Paranormal** | 551 | UFO sightings, military encounters, haunted buildings, ghost processions (Santa Compaña), ball lightning, earthquake lights, cryptid entities, anomalous phenomena, GEIPAN French border cases (183) |
| **Ancient Monuments** | 1,920 | Megalithic sites (dolmens, menhirs, megaliths, talayots), cave/rock art, hillforts/castros, oppida, Phoenician ruins, churches over pagan sites |
| **Geology** | 101 | Aquifers, thermal springs, volcanic zones, mineral deposits, fault lines, cave systems |
| **Abandoned & Military** | 45 | Ghost villages, Civil War bunkers, military bases, underground tunnels, abandoned mines, derelict buildings |
| **Ley Lines** | 30 | Statistically significant spatial alignments across all four layers |

**Total: 2,617 geolocated features + 30 ley line candidates**

## Features

- Dark-themed interactive Leaflet.js map with 4 base layers
- Color-coded markers per category with custom icons
- Marker clustering per layer
- Rich popups with descriptions, dates, confidence badges, source links, and tags
- Sidebar with 4 tabs: Layers, Filters, Search, Statistics
- Subcategory toggle checkboxes with live feature counts
- Filter by confidence level, date range (1000 BC - 2026 AD), official/declassified status
- Full-text search by name or description
- Heatmap mode toggle for density visualization
- Ley line overlay (dashed red lines) with alignment details
- Statistics dashboard with bar charts
- Mobile responsive (bottom sheet sidebar)

## Ley Line Analysis

The analysis identifies statistically significant spatial alignments:

1. All 2,617 points projected to UTM coordinates (meters)
2. Every pair of high-confidence ancient sites tested as anchor points (5,151 pairs)
3. Points within ±500m of connecting line identified
4. Monte Carlo simulation (5,000 iterations) establishes null distribution
5. Alignments ranked by point count, layer diversity, and statistical significance

**Top findings (Phase 10 dataset, 2,607 points):**
- Creu d'en Cobertella to Cueva de Altamira (609km, 25 aligned points, ancient+geology+paranormal, p < 0.0001, 15.65σ)
- Creu d'en Cobertella to Cueva del Castillo (607km, 24 points, p < 0.0001, 13.64σ)
- Dolmen de Dombate to Cueva del Pendo (399km, 18 points, ancient+geology+paranormal, p < 0.0001, 13.64σ)
- Empuries to Santa Cruz de Cangas de Onis (689km, 21 points, ancient+paranormal, p < 0.0001, 11.60σ)
- The expanded ancient monuments layer (1,920 sites vs 155 previously) revealed dense Pyrenean megalithic alignments

See [docs/ley_line_report.md](docs/ley_line_report.md) for the full analysis report.

## Project Structure

```
data/
  seed/                    # Original curated paranormal dataset (42 entries)
  raw/                     # Intermediate data from scraping/compilation
  processed/               # Final GeoJSON layers
    paranormal.geojson     # 551 features (incl. 183 GEIPAN border cases)
    ancient_monuments.geojson  # 1,920 features (incl. 2,198 from Wikidata)
    geology.geojson        # 101 features
  analysis/
    ley_lines.geojson      # 30 ley line candidates
scripts/
  utils.py                 # Shared utilities (geocoding, GeoJSON helpers)
  scrape_kaggle_ufo.py     # UFO sighting compilation
  scrape_airforce.py       # Air Force declassified cases
  scrape_haunted.py        # Haunted locations
  scrape_anomalia.py       # Paranormal phenomena & cryptids
  scrape_expanded_paranormal.py  # Santa Compaña, ball lightning, CE-3, ghosts
  scrape_abandoned.py      # Abandoned buildings, military, mines, underground
  scrape_monuments.py      # Ancient monuments compilation
  scrape_geology.py        # Geological features compilation
  scrape_wikidata_ancient.py  # Wikidata SPARQL bulk ancient sites (Phase 10)
  scrape_geipan.py         # GEIPAN French border UAP cases (Phase 10)
  merge_paranormal.py      # Merge all paranormal sources
  merge_ancient.py         # Merge ancient monuments + Wikidata (Phase 10)
  analyze_alignments.py    # Ley line detection algorithm
web/
  index.html               # Single-page app
  css/style.css            # Dark theme styling
  js/map.js                # All map interaction logic
docs/
  sources.md               # Full data source bibliography
  ley_line_report.md       # Ley line analysis report
```

## Tech Stack

- **Data**: Python 3.10, geopandas, shapely, numpy, scipy, pyproj, geopy
- **Frontend**: Leaflet.js 1.9, Leaflet.markercluster, Leaflet.heat (CDN, no build step)
- **Analysis**: Custom collinearity algorithm with Monte Carlo significance testing

## Data Sources

- Spanish Air Force declassified OVNI files (1962-1995)
- NUFORC UFO sighting reports filtered for Spain
- UNESCO World Heritage archaeological sites
- IGME (Instituto Geologico y Minero de Espana) geological data
- IGN (Instituto Geografico Nacional) seismic/volcanic data
- Megalithic Portal archaeological database
- **Wikidata SPARQL** — 2,198 prehistoric/ancient sites (dolmens, menhirs, hillforts, rock art, necropolises)
- **GEIPAN** — French government UAP case database, 183 border-region A/B cases (1976-2025)
- Academic and journalistic paranormal research

See [docs/sources.md](docs/sources.md) for the complete bibliography.

## Setup

```bash
# Create virtual environment and install dependencies
python -m venv venv
source venv/Scripts/activate  # Windows
pip install -r requirements.txt

# Run data compilation (if regenerating)
python scripts/scrape_kaggle_ufo.py
python scripts/scrape_airforce.py
python scripts/scrape_haunted.py
python scripts/scrape_anomalia.py
python scripts/scrape_monuments.py
python scripts/scrape_geology.py
python scripts/merge_paranormal.py
python scripts/analyze_alignments.py

# Serve the map
python -m http.server 8080
```

## License

Data compiled from public sources for research and educational purposes. Individual source licenses and terms apply. See [docs/sources.md](docs/sources.md) for attribution.
