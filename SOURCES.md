# SOURCES.md — Data Source Manifest & Scraping Guide

> Each source entry includes: URL, data format, access method, rate limits,
> expected fields, parsing notes, and estimated record count.

---

## Layer 1: Paranormal Sightings

### SRC-P01: Kaggle UFO Spain Dataset ⭐ START HERE
- **URL**: https://www.kaggle.com/datasets/carlmcbrideellis/ufo-sightings-in-spain-1538-2023
- **Format**: CSV
- **Access**: Download (requires Kaggle account or `kaggle` CLI)
- **Records**: ~280 with latitude/longitude
- **Fields expected**: date, city, state, country, shape, duration, description, lat, lon
- **Parsing notes**:
  - Most records already have coordinates — skip geocoding for these
  - Map `shape` field to our `category` taxonomy (e.g., "light" → ufo_sighting, "disk" → ufo_sighting, "triangle" → ufo_sighting)
  - All entries become `confidence: "low"` unless corroborated by another source
  - Deduplicate against seed data: match if coords within 0.01° AND date within ±1 year
- **CLI download**:
  ```bash
  kaggle datasets download -d carlmcbrideellis/ufo-sightings-in-spain-1538-2023
  unzip ufo-sightings-in-spain-1538-2023.zip -d data/raw/
  ```

### SRC-P02: Spanish Air Force Declassified OVNI Files
- **URL**: https://bibliotecavirtualdefensa.es/BVMDefensa/exp_ovni/i18n/consulta/resultados_navegacion.do
- **Format**: HTML index page → links to individual PDF reports
- **Access**: Public, no auth required
- **Records**: 80 case files covering 1962–1995
- **Rate limit**: 1 request/2 seconds (government site, be respectful)
- **Fields to extract from index page**:
  - Case number (expediente)
  - Date of sighting
  - Location (text — will need geocoding)
  - Summary of facts
  - Classification / conclusion
- **Parsing notes**:
  - Index page is navigable HTML — use BeautifulSoup
  - Individual PDFs are scanned documents — OCR not needed for index
  - Location names are in Spanish — use Nominatim with `country_codes=es`
  - These are HIGH CONFIDENCE entries (official military investigation)
  - Source type: "government"
- **Script pattern**:
  ```python
  import requests
  from bs4 import BeautifulSoup
  from time import sleep
  
  BASE = "https://bibliotecavirtualdefensa.es/BVMDefensa/exp_ovni/"
  resp = requests.get(BASE + "i18n/consulta/resultados_navegacion.do")
  soup = BeautifulSoup(resp.text, 'html.parser')
  # Parse table rows for case data
  # Each row: case_id, date, location, summary, classification
  sleep(2)  # rate limit
  ```

### SRC-P03: Internet Archive — Spanish UFO Files (mirror of Air Force files)
- **URL**: https://archive.org/details/SpanishUFOFiles
- **Format**: HTML + OCR text files (.chocr.html.gz)
- **Access**: Public
- **Records**: Same 80 cases as SRC-P02 but with digitized text
- **Parsing notes**:
  - Useful for extracting location details from within report text
  - Cross-reference with SRC-P02 for completeness
  - File naming pattern: `YYYY-MM-DD_description_chocr.html.gz`

### SRC-P04: Fundación Anomalía
- **URL**: https://www.fundacionanomalia.org
- **Format**: HTML articles and case database
- **Access**: Public
- **Rate limit**: 1 request/3 seconds
- **Records**: Unknown — likely 50-200 detailed case analyses
- **Parsing notes**:
  - Academic/research quality source — entries should be MEDIUM or HIGH confidence
  - They have published specific analyses of Canary Islands cases
  - Check for robots.txt compliance before scraping
  - If case database is behind JavaScript rendering, may need Selenium

### SRC-P05: Wikipedia — UFO Sightings in Spain
- **URL**: https://en.wikipedia.org/wiki/UFO_sightings_in_Spain
- **URL**: https://en.wikipedia.org/wiki/UFO_sightings_in_the_Canary_Islands
- **Format**: HTML (structured wiki tables and prose)
- **Access**: Public, Wikipedia API available
- **Records**: ~15-20 notable cases with dates and locations
- **Parsing notes**:
  - Use as cross-reference to validate and enrich other sources
  - Extract external reference URLs from citations
  - Good for establishing canonical names for cases

### SRC-P06: Haunted Spain Compilations (multiple web sources)
- **URLs**:
  - https://www.wimdu.es/blog/13-casas-encantadas-en-espana
  - https://www.theolivepress.es/spain-news/2021/10/29/halloween-these-are-the-ten-most-haunted-houses-around-spain/
  - https://www.catalunyapress.es/texto-diario/mostrar/4909249/descubre-casas-encantadas-famosas-cataluna
  - https://www.barcelo.com/pinandtravel/es/halloween-lugares-mas-encantados-de-espana/
  - https://www.thenomadtoday.com/articulo/tourism/ten-paranormal-places-that-you-can-actually-visit-in-spain/
- **Format**: HTML articles
- **Records**: ~30-50 unique locations across all sources
- **Parsing notes**:
  - Many overlap — deduplicate by building/location name
  - Most won't have coordinates — geocode by place name + city
  - Assign `confidence: "low"` unless the location has been formally investigated
  - Extract the *legend/story* as the description, not just the location

---

## Layer 2: Ancient Monuments (≥3000 years old)

### SRC-A01: Megalithic Portal — Spain
- **URL**: https://www.megalithic.co.uk/modules.php?op=modload&name=a312&file=index&do=search&state=Spain
- **Format**: HTML pages with structured data per site
- **Access**: Public
- **Rate limit**: 1 request/3 seconds
- **Records**: 500+ megalithic sites in Spain
- **Fields**: Name, type (dolmen, menhir, stone circle, passage tomb, etc.), coordinates, country, region, description, estimated date
- **Parsing notes**:
  - Many entries have precise GPS coordinates
  - Filter for sites ≥3000 years old (Neolithic and earlier)
  - Types to include: dolmen, menhir, stone circle, passage tomb, tholos, rock art site, cave
  - HIGH priority sites: Antequera dolmens (UNESCO), Valencina de la Concepción, Menga, Viera, El Romeral

### SRC-A02: Ministerio de Cultura — Bienes Inmuebles
- **URL**: https://www.culturaydeporte.gob.es/bienes/buscarBienes.do
- **Format**: HTML search interface → paginated results
- **Access**: Public
- **Filters to apply**: Categoría = "Zona Arqueológica", Tipo = Inmueble
- **Records**: Several hundred archaeological zones
- **Parsing notes**:
  - Use form POST to query, parse result pages
  - Not all results will be ≥3000 years old — filter by period/description
  - Location may be municipality-level — geocode to center of municipality
  - Assign `confidence: "high"` (government heritage database)

### SRC-A03: UNESCO World Heritage — Spain Prehistoric Sites
- **Key sites** (manually curated, no scraping needed):
  - Antequera Dolmens (Málaga): 36.9461°N, 4.5481°W — 5000+ years old
  - Cave of Altamira (Cantabria): 43.3781°N, 4.1203°W — 36,000+ years old  
  - Atapuerca Archaeological Site (Burgos): 42.3500°N, 3.5167°W — 800,000+ years old
  - Iberian Rock Art of the Mediterranean Arc: multiple sites
  - Talayotic Menorca: multiple sites (candidacy/inscription)
  - Las Médulas (León): 42.4608°N, 6.7697°W — Roman gold mines over pre-Roman site
- **Parsing notes**: Manually enter these; they are anchor points for ley line analysis

### SRC-A04: Pre-Roman Sacred Sites Under Churches
- **Method**: Research-based compilation (use Opus at /effort high)
- **Known examples to start with**:
  - Santiago de Compostela Cathedral → built over pre-Roman necropolis
  - Montserrat Monastery → pre-Christian sacred mountain (Iberian?)
  - Covadonga (Asturias) → cave shrine, pre-Christian sacred spring
  - Guadalupe Monastery (Cáceres) → pre-Roman origins
  - Mérida (multiple) → Visigothic/Roman over pre-Roman sanctuary
  - Numancia (Soria) → Celtiberian sacred site
  - Segóbriga (Cuenca) → Celtic-Iberian ritual center
  - Temple of Diana, Évora border → Roman over Lusitanian
- **Parsing notes**: Each entry needs documented evidence of pre-existing site
- **Web search queries to research**:
  - "iglesia construida sobre templo pagano España"
  - "santuario prerromano bajo ermita"
  - "sacred site church Spain pre-Christian archaeology"

### SRC-A05: Talayotic Sites of the Balearic Islands
- **Key sites** (manually curated):
  - Naveta des Tudons (Menorca): 39.9986°N, 3.8917°E — ~3200 years old
  - Talati de Dalt (Menorca): 39.9333°N, 4.1167°E — ~3000 years old
  - Trepucó (Menorca): 39.8667°N, 4.2667°E — ~3000 years old
  - Torre d'en Galmés (Menorca): 39.9000°N, 4.1333°E — ~3200 years old
  - Son Catlar (Menorca): 39.9333°N, 3.9667°E — ~3000 years old
  - Ses Païsses (Mallorca): 39.6833°N, 3.3500°E — ~3000 years old
  - Capocorb Vell (Mallorca): 39.3833°N, 2.9000°E — ~3500 years old

---

## Layer 3: Geological Features

### SRC-G01: IGME — Hydrogeological Map / Aquifers
- **URL**: https://www.igme.es/Hidrogeologia/
- **Also**: https://info.igme.es/visor/ (map viewer)
- **Format**: WMS/WFS services or downloadable shapefiles
- **Access**: Public
- **Records**: Major aquifer systems of Spain
- **Key aquifers**:
  - Acuífero de La Mancha (largest, Ciudad Real/Albacete)
  - Acuífero del Guadalquivir
  - Acuífero del Duero
  - Acuífero del Ebro
  - Acuífero de la Vega de Granada
  - Acuíferos costeros (Almería, Valencia, etc.)
- **Parsing notes**:
  - If WFS is available, query directly for GeoJSON
  - If only WMS, extract polygon centroids as representative points
  - Alternative: manually compile major aquifer centers from IGME publications

### SRC-G02: Volcanic Zones of Spain
- **Manual compilation** (well-documented, limited sites):
  - Canary Islands: Teide (Tenerife), Cumbre Vieja (La Palma, erupted 2021), Timanfaya (Lanzarote), Caldera de Bandama (Gran Canaria), etc.
  - Zona Volcánica de La Garrotxa / Olot (Catalonia): ~40 volcanic cones, last eruption ~11,000 years ago
  - Campo de Calatrava (Ciudad Real): ~200+ volcanic structures, last activity ~5000 years ago
  - Cabo de Gata (Almería): Neogene volcanic complex
  - Columbretes Islands (Castellón): volcanic archipelago
- **Source**: IGN volcanic hazard maps + IGME geological maps

### SRC-G03: Notable Mineral/Crystal Sites
- **Manual compilation**:
  - Geoda de Pulpí (Almería): 37.3833°N, 1.7333°W — Europe's largest crystal geode, gypsum crystals up to 2m
  - Minas de Riotinto (Huelva): 37.6944°N, 6.5917°W — 5000+ years of mining, unique extremophile biology
  - Almadén (Ciudad Real): 38.7750°N, 4.8333°W — world's largest mercury deposit, UNESCO
  - Cueva de los Cristales (if any in Spain comparable to Naica)
  - Minas de Rodalquilar (Almería): gold mines
  - Cuevas del Drach (Mallorca): underground lake + stalactite formations
  - Cuevas de Nerja (Málaga): massive cave system with Paleolithic art
  - Cueva El Soplao (Cantabria): unique helictite formations
  - Minas de Cercs (Barcelona): coal mines with geological interest

### SRC-G04: Thermal Springs / Balnearios
- **URL**: https://www.balnearios.org (Asociación Nacional de Estaciones Termales)
- **Format**: HTML directory
- **Records**: ~100+ thermal spring establishments
- **Fields**: Name, location, water type (sulfurous, bicarbonate, etc.), temperature, municipality
- **Parsing notes**:
  - Not all balnearios are geologically significant — prioritize:
    - Springs with unusual mineral content
    - Hot springs (>40°C)
    - Springs associated with ancient use (Roman baths over older springs)
  - Cross-reference with IGME thermal water database

### SRC-G05: Major Fault Lines
- **Source**: IGN Seismic Hazard Map
- **URL**: https://www.ign.es/web/ign/portal/sis-area-sismicidad
- **Key faults** (as LineString features):
  - Falla de Carboneras (Almería): strike-slip fault, seismically active
  - Falla de Alhama de Murcia: major seismic source
  - Falla de Plasencia (Extremadura): major NE-SW lineament  
  - Falla Norte de Mallorca: offshore fault
  - Falla del Bajo Segura (Alicante): active reverse fault
  - Zona de fractura de Cádiz-Alicante: trans-peninsular lineament
- **Parsing notes**: 
  - Represent as LineString geometries in GeoJSON
  - These are critical for ley line analysis — ancient peoples may have followed fault lines
  - Include seismic magnitude history if available

### SRC-G06: Magnetic Anomaly Map
- **Source**: IGME Magnetic Anomaly Map of Spain
- **URL**: https://info.igme.es/cartografiadigital/geologica/Magna50.aspx
- **Parsing notes**:
  - This is specialized data — may be available as WMS
  - Extract zones with highest magnetic anomaly values
  - Particularly relevant for correlation with paranormal sightings

### SRC-A06: Wikidata SPARQL — Prehistoric & Ancient Sites (Session 4 / Phase 10)
- **Source**: Wikidata Knowledge Graph (Wikimedia Foundation)
- **URL**: https://query.wikidata.org/sparql
- **Script**: `scripts/scrape_wikidata_ancient.py`
- **Query types (correct QIDs verified 2026-03-27)**:
  - Dolmens (Q101659): 1,635 in Spain
  - Menhirs (Q193475): 328 in Spain
  - Megaliths (Q164240): 164 in Spain
  - Taialots/Talayots (Q1234547): 119 in Spain
  - Hillforts (Q744099): 562 in Spain
  - Oppida (Q192601): 13 in Spain
  - Rock art (Q1211146): 619 in Spain
  - Necropolises (Q200141): 273 in Spain
- **Output**: 2,198 features → merged to 1,920 unique in ancient_monuments.geojson
- **Notes**: All entries have confidence=medium. IDs use ANCH-WD-{QID} format.
  Type→category mapping: dolmen/menhir/megalith/talaiot → megalithic;
  hillfort/oppidum → fortified_settlement; rock art/cave painting → cave_site.

### SRC-P07: GEIPAN — French Government UAP Case Database (Session 4 / Phase 10)
- **Source**: GEIPAN (Groupe d'Études et d'Informations sur les Phénomènes Aérospatiaux Non identifiés), CNES
- **URL**: https://www.geipan.fr/fr/recherche/cas
- **Script**: `scripts/scrape_geipan.py`
- **Filter criteria**:
  - Classifications: A (unexplained) and B (probable explanation)
  - Departments bordering Spain: 09 (Ariège), 11 (Aude), 31 (Haute-Garonne),
    40 (Landes), 64 (Pyrénées-Atlantiques), 65 (Hautes-Pyrénées), 66 (Pyrénées-Orientales)
- **Total database**: ~4,400 A+B cases (all years, all departments)
- **Border region A/B cases**: 184 found, 183 geocoded
- **Output**: data/processed/geipan_border_cases.geojson (183 features)
- **Coordinate strategy**: French commune geocoded with Nominatim, coordinates mirrored
  0.3 deg south into Spanish border zone; tagged with cross_border=True
- **ID format**: UFO-FR-{DEPT_NUM}-{NNN}
- **Date range**: 1976–2025

---

## Geocoding Configuration

```python
from geopy.geocoders import Nominatim
from geopy.extra.rate_limiter import RateLimiter

geolocator = Nominatim(
    user_agent="spain-paranormal-geological-map/0.1 (research project)"
)
geocode = RateLimiter(geolocator.geocode, min_delay_seconds=1.5)

# Spain bounding box for bias
SPAIN_BBOX = {
    'viewbox': '-18.2,27.6,4.4,43.8',  # W,S,E,N
    'bounded': True,
    'country_codes': 'es'
}

def geocode_spanish_place(name, municipality=None, province=None):
    """Geocode a Spanish place name with progressive fallback."""
    queries = []
    if municipality and province:
        queries.append(f"{name}, {municipality}, {province}, España")
    if municipality:
        queries.append(f"{name}, {municipality}, España")
    if province:
        queries.append(f"{name}, {province}, España")
    queries.append(f"{name}, España")
    
    for q in queries:
        result = geocode(q, **SPAIN_BBOX)
        if result:
            return {
                'lat': result.latitude,
                'lon': result.longitude,
                'display_name': result.address,
                'query_used': q,
                'confidence': 'high' if municipality else 'medium'
            }
    return None  # manual review needed
```

---

## Data Quality Rules

1. **Every feature MUST have**: id, name, category, coordinates, at least one source URL
2. **Coordinates**: Must fall within Spain bbox (-18.2, 27.6, 4.4, 43.8)
3. **Duplicates**: Two features are duplicates if coords within 0.01° AND same category AND dates overlap
4. **Confidence assignment**:
   - `high`: ≥2 independent sources, OR official investigation, OR government/academic source
   - `medium`: 1 credible source with specific details (names, dates, precise location)
   - `low`: Single anecdotal source, folklore, or vague location
5. **Source URLs**: Must be reachable (no dead links). If original source is dead, use archive.org cached version
6. **Date precision**: Always specify. If only "1970s" is known, use `date: "1975-01-01", date_precision: "decade"`
