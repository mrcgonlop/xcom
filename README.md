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
| **Paranormal** | 350 | UFO sightings, military encounters, haunted buildings, ghost processions (Santa Compaña), ball lightning, earthquake lights, cryptid entities, anomalous phenomena |
| **Ancient Monuments** | 155 | Megalithic sites, cave sites, castros, Phoenician ruins, churches over pagan sites, Talayotic sites |
| **Geology** | 101 | Aquifers, thermal springs, volcanic zones, mineral deposits, fault lines, cave systems |
| **Abandoned & Military** | 45 | Ghost villages, Civil War bunkers, military bases, underground tunnels, abandoned mines, derelict buildings |
| **Ley Lines** | 30 | Statistically significant spatial alignments across all four layers |

**Total: 651 geolocated features + 30 ley line candidates**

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

1. All 651 points projected to UTM coordinates (meters)
2. Every pair of high-confidence ancient sites tested as anchor points (5,460 pairs)
3. Points within +/-500m of connecting line identified
4. Monte Carlo simulation (5,000 iterations) establishes null distribution
5. Alignments ranked by point count, layer diversity, and statistical significance

**Top findings (expanded dataset, 606 points):**
- Cueva de la Garma to Santiago de Compostela Cathedral (401km, 11 aligned points from all 3 layers, p < 0.0001)
- Dolmen de Lacara to Bilbilis (493km, 13 aligned points, p < 0.0001)
- Santiago de Compostela Cathedral to Covadonga Basilica (288km, 10 points from all 3 layers, p < 0.0001)

See [docs/ley_line_report.md](docs/ley_line_report.md) for the full analysis report.

## Project Structure

```
data/
  seed/                    # Original curated paranormal dataset (42 entries)
  raw/                     # Intermediate data from scraping/compilation
  processed/               # Final GeoJSON layers
    paranormal.geojson     # 350 features
    ancient_monuments.geojson  # 155 features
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
  merge_paranormal.py      # Merge all paranormal sources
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
