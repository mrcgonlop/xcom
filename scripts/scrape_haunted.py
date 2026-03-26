#!/usr/bin/env python3
"""Scrape and compile haunted locations in Spain into GeoJSON.

Combines web-scraped data with a comprehensive hardcoded dataset of well-known
Spanish haunted locations.  Outputs both raw JSON and processed GeoJSON.
"""

import sys
import json
import time
from pathlib import Path

# ---------------------------------------------------------------------------
# Add project root so we can import shared utilities
# ---------------------------------------------------------------------------
SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent
sys.path.insert(0, str(SCRIPT_DIR))

from utils import (
    make_feature,
    make_feature_collection,
    save_geojson,
    geocode_spanish_place,
    DATA_RAW,
    DATA_PROCESSED,
)

try:
    import requests
    from bs4 import BeautifulSoup
    HAS_WEB = True
except ImportError:
    HAS_WEB = False
    print("WARNING: requests / bs4 not available — skipping web scraping.")


# ========================================================================== #
#  1.  WEB SCRAPING                                                          #
# ========================================================================== #

SCRAPED_URLS = [
    "https://www.thenomadtoday.com/articulo/tourism/ten-paranormal-places-that-you-can-actually-visit-in-spain/",
    "https://www.spain.info/en/top/most-haunted-places-spain/",
]


def _fetch(url: str, timeout: int = 15) -> str | None:
    """Fetch a URL and return its text, or None on failure."""
    if not HAS_WEB:
        return None
    try:
        print(f"  Fetching {url} ...")
        resp = requests.get(
            url,
            timeout=timeout,
            headers={"User-Agent": "Mozilla/5.0 (research project; paranormal map)"},
        )
        resp.raise_for_status()
        return resp.text
    except Exception as exc:
        print(f"  WARN: Could not fetch {url}: {exc}")
        return None


def scrape_web_sources() -> list[dict]:
    """Attempt to pull location names from web pages.

    Returns a list of dicts with at least 'name' and 'url'.
    We use these to enrich / cross-reference the hardcoded list.
    """
    scraped: list[dict] = []
    for url in SCRAPED_URLS:
        html = _fetch(url)
        if html is None:
            continue
        soup = BeautifulSoup(html, "html.parser")
        # Generic heuristic: grab <h2> and <h3> headings that might be place names
        for tag in soup.find_all(["h2", "h3"]):
            text = tag.get_text(strip=True)
            if len(text) > 3 and len(text) < 120:
                scraped.append({"name": text, "source_url": url})
    print(f"  Scraped {len(scraped)} candidate headings from web sources.")
    return scraped


# ========================================================================== #
#  2.  HARDCODED DATASET  (40+ well-known haunted locations)                 #
# ========================================================================== #
# Each entry carries coordinates when known.  Entries WITHOUT coords will be
# geocoded via Nominatim later.
#
# Fields: id, name, name_es, lat, lon (or None), category, confidence,
#         description, date, date_precision, sources, tags,
#         municipality, province  (for geocoding fallback)

HAUNTED_LOCATIONS = [
    # ----------------------------------------------------------------------- 1
    {
        "id": "HAUNT-ES-001",
        "name": "Cortijo Jurado",
        "name_es": "Cortijo Jurado",
        "lat": 36.72, "lon": -4.54,
        "municipality": "Málaga", "province": "Málaga",
        "category": "haunted_building",
        "confidence": "medium",
        "date": "1850", "date_precision": "decade",
        "description": "19th-century country estate considered the most haunted house in Spain. Reports include screams, apparitions, bloodstains that reappear, and claims of ritual murders in its basement. Multiple paranormal investigation teams have documented anomalous activity.",
        "sources": [
            {"title": "Cortijo Jurado — España Fascinante", "url": "https://www.espanafascinante.com/que-ver/cortijo-jurado-malaga/", "type": "article"},
        ],
        "tags": ["most_haunted", "abandoned", "screams", "apparitions", "andalusia"],
    },
    # ----------------------------------------------------------------------- 2
    {
        "id": "HAUNT-ES-002",
        "name": "Ghost Village of Belchite",
        "name_es": "Pueblo Viejo de Belchite",
        "lat": 41.30, "lon": -0.75,
        "municipality": "Belchite", "province": "Zaragoza",
        "category": "haunted_village",
        "confidence": "medium",
        "date": "1937-08", "date_precision": "month",
        "description": "Ruins of the original town destroyed during the Battle of Belchite in the Spanish Civil War (August-September 1937). Left as a memorial. Visitors report hearing screams, footsteps, and seeing shadowy figures among the ruins. Thousands died here.",
        "sources": [
            {"title": "Belchite — Wikipedia", "url": "https://en.wikipedia.org/wiki/Belchite", "type": "encyclopedia"},
        ],
        "tags": ["civil_war", "ruins", "abandoned_village", "battle_site", "aragon"],
    },
    # ----------------------------------------------------------------------- 3
    {
        "id": "PARA-ES-001",
        "name": "Bélmez Faces",
        "name_es": "Las Caras de Bélmez",
        "lat": 37.72, "lon": -3.38,
        "municipality": "Bélmez de la Moraleda", "province": "Jaén",
        "category": "paranormal_phenomenon",
        "confidence": "high",
        "date": "1971-08-23", "date_precision": "day",
        "description": "In August 1971, María Gómez Cámara noticed a face-like image forming on her kitchen floor. When destroyed and re-cemented, new faces appeared. Investigated by parapsychologists including Germán de Argumosa. Floor was excavated revealing medieval human remains. Considered one of the best-documented paranormal cases in Spain.",
        "sources": [
            {"title": "Bélmez Faces — Wikipedia", "url": "https://en.wikipedia.org/wiki/B%C3%A9lmez_faces", "type": "encyclopedia"},
            {"title": "Iker Jiménez — Caras de Bélmez investigation", "url": "https://www.ikerjimenez.com", "type": "research"},
        ],
        "tags": ["faces", "poltergeist", "investigated", "famous", "andalusia"],
    },
    # ----------------------------------------------------------------------- 4
    {
        "id": "HAUNT-ES-003",
        "name": "Castillo de Lopera",
        "name_es": "Castillo de Lopera",
        "lat": 37.94, "lon": -4.22,
        "municipality": "Lopera", "province": "Jaén",
        "category": "haunted_building",
        "confidence": "low",
        "date": None, "date_precision": None,
        "description": "Knights Templar castle dating to the 13th century. Legend holds that ghostly Templar knights can be seen patrolling the battlements at night. Some visitors report cold spots and an overwhelming sense of being watched.",
        "sources": [
            {"title": "Castillos encantados de España", "url": "https://www.espanafascinante.com/que-ver/castillos-encantados-espana/", "type": "article"},
        ],
        "tags": ["templar", "castle", "medieval", "andalusia"],
    },
    # ----------------------------------------------------------------------- 5
    {
        "id": "HAUNT-ES-004",
        "name": "Palacio de Linares",
        "name_es": "Palacio de Linares",
        "lat": 40.42, "lon": -3.69,
        "municipality": "Madrid", "province": "Madrid",
        "category": "haunted_building",
        "confidence": "medium",
        "date": "1990", "date_precision": "year",
        "description": "Opulent 19th-century palace at Plaza de Cibeles, now Casa de América. Legend says the Marquis of Linares unknowingly married his half-sister and their daughter was murdered to hide the scandal. In 1990 a paranormal investigation recorded an EVP whispering 'Mamá, mamá.' The recording attracted international media attention.",
        "sources": [
            {"title": "Palacio de Linares — Wikipedia", "url": "https://es.wikipedia.org/wiki/Palacio_de_Linares", "type": "encyclopedia"},
        ],
        "tags": ["palace", "evp", "madrid", "investigated", "famous"],
    },
    # ----------------------------------------------------------------------- 6
    {
        "id": "HAUNT-ES-005",
        "name": "Palace of the Counts of Benavente (Belén de Lucena)",
        "name_es": "Palacio de los Condes de Benavente (Belén de Lucena)",
        "lat": 37.41, "lon": -4.49,
        "municipality": "Lucena", "province": "Córdoba",
        "category": "haunted_building",
        "confidence": "low",
        "date": None, "date_precision": None,
        "description": "Aristocratic palace in Lucena with reports of spectral figures in period dress, doors opening on their own, and unexplained sounds. Local legend links the hauntings to a noble family tragedy.",
        "sources": [
            {"title": "Palacios encantados de Andalucía", "url": "https://www.espanafascinante.com", "type": "article"},
        ],
        "tags": ["palace", "aristocratic", "andalusia", "lucena"],
    },
    # ----------------------------------------------------------------------- 7
    {
        "id": "HAUNT-ES-006",
        "name": "Castle of Cardona",
        "name_es": "Castillo de Cardona",
        "lat": 41.91, "lon": 1.68,
        "municipality": "Cardona", "province": "Barcelona",
        "category": "haunted_building",
        "confidence": "medium",
        "date": None, "date_precision": None,
        "description": "Medieval fortress now a Parador hotel. Guests and staff report sightings of a spectral woman in white — believed to be Adalés, daughter of Duke Ferran of Cardona, who was supposedly locked in a tower to prevent her marriage. Room 712 is reputed to be the most haunted.",
        "sources": [
            {"title": "Parador de Cardona — haunted room", "url": "https://www.parador.es/es/paradores/parador-de-cardona", "type": "tourism"},
        ],
        "tags": ["castle", "parador", "hotel", "catalonia", "white_lady"],
    },
    # ----------------------------------------------------------------------- 8
    {
        "id": "HAUNT-ES-007",
        "name": "Monastery of Poblet",
        "name_es": "Monasterio de Poblet",
        "lat": 41.3803, "lon": 1.0817,
        "municipality": "Vimbodí i Poblet", "province": "Tarragona",
        "category": "haunted_building",
        "confidence": "low",
        "date": None, "date_precision": None,
        "description": "UNESCO World Heritage Cistercian monastery founded in 1151. Ghostly monks have been reported walking the cloisters at night. Some visitors describe Gregorian chanting with no identifiable source.",
        "sources": [
            {"title": "Monasterio de Poblet — Wikipedia", "url": "https://en.wikipedia.org/wiki/Poblet_Monastery", "type": "encyclopedia"},
        ],
        "tags": ["monastery", "monks", "cistercian", "unesco", "catalonia"],
    },
    # ----------------------------------------------------------------------- 9
    {
        "id": "HAUNT-ES-008",
        "name": "Hospital del Tòrax",
        "name_es": "Hospital del Tòrax",
        "lat": 41.5685, "lon": 2.0158,
        "municipality": "Terrassa", "province": "Barcelona",
        "category": "haunted_building",
        "confidence": "medium",
        "date": "1952", "date_precision": "decade",
        "description": "Abandoned tuberculosis sanatorium built in 1952, closed in 1997. Hundreds of patients died here. Paranormal investigators report shadow figures, screams, and equipment malfunctions. One of the most visited abandoned sites in Spain by urban explorers and paranormal teams.",
        "sources": [
            {"title": "Hospital del Tòrax — Atlas Obscura", "url": "https://www.atlasobscura.com/places/hospital-del-torax", "type": "article"},
        ],
        "tags": ["abandoned", "hospital", "tuberculosis", "catalonia", "urban_exploration"],
    },
    # ----------------------------------------------------------------------- 10
    {
        "id": "HAUNT-ES-009",
        "name": "Ghost Village of Ochate",
        "name_es": "Pueblo de Ochate",
        "lat": 42.82, "lon": -2.68,
        "municipality": "Condado de Treviño", "province": "Burgos",
        "category": "haunted_village",
        "confidence": "medium",
        "date": "1980", "date_precision": "decade",
        "description": "Abandoned village in an enclave of Burgos within the Basque Country. Reports include mysterious lights, compass anomalies, photographic anomalies, and radio interference. Three epidemics wiped out the population in the 19th century (smallpox 1860, typhus 1871, cholera 1880s). Known as the 'Spanish Bermuda Triangle' in paranormal literature.",
        "sources": [
            {"title": "Ochate — misterios de España", "url": "https://www.espanafascinante.com/que-ver/ochate-pueblo-maldito-burgos/", "type": "article"},
        ],
        "tags": ["abandoned_village", "lights", "epidemics", "basque_country", "bermuda_triangle"],
    },
    # ----------------------------------------------------------------------- 11
    {
        "id": "HAUNT-ES-010",
        "name": "Castle of La Mota",
        "name_es": "Castillo de la Mota",
        "lat": 41.30, "lon": -4.92,
        "municipality": "Medina del Campo", "province": "Valladolid",
        "category": "haunted_building",
        "confidence": "low",
        "date": None, "date_precision": None,
        "description": "15th-century castle where Queen Isabella I of Castile spent significant time. Legend says her ghost walks the ramparts. The castle also served as a state prison; anguished cries are reported from the dungeons.",
        "sources": [
            {"title": "Castillo de la Mota — Wikipedia", "url": "https://es.wikipedia.org/wiki/Castillo_de_la_Mota", "type": "encyclopedia"},
        ],
        "tags": ["castle", "queen_isabella", "prison", "castile_leon"],
    },
    # ----------------------------------------------------------------------- 12
    {
        "id": "HAUNT-ES-011",
        "name": "Tower of Hercules Legends",
        "name_es": "Torre de Hércules — Leyendas",
        "lat": 43.3861, "lon": -8.4065,
        "municipality": "A Coruña", "province": "A Coruña",
        "category": "haunted_building",
        "confidence": "low",
        "date": None, "date_precision": None,
        "description": "Ancient Roman lighthouse, UNESCO World Heritage Site. According to legend, Hercules slew the giant tyrant Geryon here and buried his head beneath the tower. Locals report ghostly lights and the sound of clashing weapons on stormy nights.",
        "sources": [
            {"title": "Tower of Hercules — Wikipedia", "url": "https://en.wikipedia.org/wiki/Tower_of_Hercules", "type": "encyclopedia"},
        ],
        "tags": ["lighthouse", "roman", "unesco", "galicia", "legend"],
    },
    # ----------------------------------------------------------------------- 13
    {
        "id": "HAUNT-ES-012",
        "name": "Cemetery of Comillas",
        "name_es": "Cementerio de Comillas",
        "lat": 43.3875, "lon": -4.2924,
        "municipality": "Comillas", "province": "Cantabria",
        "category": "haunted_building",
        "confidence": "low",
        "date": None, "date_precision": None,
        "description": "Gothic cemetery on a hill overlooking the sea, built over the ruins of a medieval church. Features a dramatic winged angel statue by Josep Llimona. Visitors report ghostly figures among the tombs and an oppressive atmosphere, especially at dusk.",
        "sources": [
            {"title": "Cementerio de Comillas", "url": "https://www.turismodecantabria.com/disfrutala/que-visitar/173-cementerio-de-comillas", "type": "tourism"},
        ],
        "tags": ["cemetery", "gothic", "cantabria", "angel_statue"],
    },
    # ----------------------------------------------------------------------- 14
    {
        "id": "HAUNT-ES-013",
        "name": "Sanatorio de Agramonte",
        "name_es": "Sanatorio de Agramonte",
        "lat": 42.7980, "lon": -1.6410,
        "municipality": "Agramonte", "province": "Navarra",
        "category": "haunted_building",
        "confidence": "medium",
        "date": "1930", "date_precision": "decade",
        "description": "Abandoned tuberculosis sanatorium in the mountains of Navarra, built in the 1930s. Hundreds of patients died within its walls. Paranormal teams report shadow figures, sudden temperature drops, and EVP recordings. Frequent destination for ghost-hunting groups.",
        "sources": [
            {"title": "Sanatorio de Agramonte — Lugares Abandonados", "url": "https://www.lugaresabandonados.com/sanatorio-de-agramonte", "type": "article"},
        ],
        "tags": ["abandoned", "sanatorium", "tuberculosis", "navarra"],
    },
    # ----------------------------------------------------------------------- 15
    {
        "id": "PARA-ES-002",
        "name": "Casa Consistorial de Cehegín Poltergeist",
        "name_es": "Poltergeist de la Casa Consistorial de Cehegín",
        "lat": 38.09, "lon": -1.80,
        "municipality": "Cehegín", "province": "Murcia",
        "category": "paranormal_phenomenon",
        "confidence": "medium",
        "date": "2000", "date_precision": "decade",
        "description": "Cehegín's town hall experienced sustained poltergeist activity including objects moving, doors slamming, and electrical disturbances. Municipal workers and elected officials witnessed events. A priest was called to perform a blessing.",
        "sources": [
            {"title": "Fenómenos paranormales en Cehegín", "url": "https://www.laverdad.es", "type": "newspaper"},
        ],
        "tags": ["poltergeist", "town_hall", "murcia", "official_witnesses"],
    },
    # ----------------------------------------------------------------------- 16
    {
        "id": "HAUNT-ES-014",
        "name": "Ghost Village of Granadilla",
        "name_es": "Pueblo de Granadilla",
        "lat": 40.26, "lon": -5.75,
        "municipality": "Zarza de Granadilla", "province": "Cáceres",
        "category": "haunted_village",
        "confidence": "low",
        "date": "1965", "date_precision": "year",
        "description": "Medieval walled village evacuated in 1965 when the Gabriel y Galán reservoir was built. Though the waters never reached the town, it was never repopulated. Visitors report an eerie silence, shadowy figures in doorways, and the sound of children playing.",
        "sources": [
            {"title": "Granadilla — Wikipedia", "url": "https://es.wikipedia.org/wiki/Granadilla_(%C3%81vila)", "type": "encyclopedia"},
        ],
        "tags": ["abandoned_village", "reservoir", "medieval", "extremadura"],
    },
    # ----------------------------------------------------------------------- 17
    {
        "id": "HAUNT-ES-015",
        "name": "Castle of Montjuïc",
        "name_es": "Castillo de Montjuïc",
        "lat": 41.3635, "lon": 2.1660,
        "municipality": "Barcelona", "province": "Barcelona",
        "category": "haunted_building",
        "confidence": "medium",
        "date": "1940", "date_precision": "decade",
        "description": "Military fortress used as a political prison and execution site, particularly during and after the Spanish Civil War. Thousands were imprisoned, tortured, and executed here, including Catalan president Lluís Companys in 1940. Guards and visitors report anguished screams at night and cold spots.",
        "sources": [
            {"title": "Castillo de Montjuïc — Wikipedia", "url": "https://en.wikipedia.org/wiki/Montju%C3%AFc_Castle", "type": "encyclopedia"},
        ],
        "tags": ["castle", "prison", "civil_war", "executions", "catalonia", "barcelona"],
    },
    # ----------------------------------------------------------------------- 18
    {
        "id": "HAUNT-ES-016",
        "name": "Valley of the Fallen (Cuelgamuros)",
        "name_es": "Valle de los Caídos (Cuelgamuros)",
        "lat": 40.6422, "lon": -4.1558,
        "municipality": "San Lorenzo de El Escorial", "province": "Madrid",
        "category": "haunted_building",
        "confidence": "low",
        "date": "1959", "date_precision": "year",
        "description": "Monumental basilica and mass burial site containing the remains of over 33,000 Civil War dead from both sides. Built by political prisoners, many of whom died during construction. Visitors describe an overwhelming heaviness, whispers, and cold drafts with no apparent source.",
        "sources": [
            {"title": "Valley of the Fallen — Wikipedia", "url": "https://en.wikipedia.org/wiki/Valley_of_the_Fallen", "type": "encyclopedia"},
        ],
        "tags": ["mass_grave", "civil_war", "basilica", "madrid", "memorial"],
    },
    # ----------------------------------------------------------------------- 19
    {
        "id": "HAUNT-ES-017",
        "name": "Royal Palace of Olite",
        "name_es": "Palacio Real de Olite",
        "lat": 42.4810, "lon": -1.6498,
        "municipality": "Olite", "province": "Navarra",
        "category": "haunted_building",
        "confidence": "low",
        "date": None, "date_precision": None,
        "description": "13th-15th century royal palace, one of the most luxurious medieval palaces in Europe. Legends tell of ghostly royals in the galleries and a spectral lady who appears in the tower windows at dawn. Unexplained footsteps have been reported by Parador staff.",
        "sources": [
            {"title": "Palacio de Olite — Wikipedia", "url": "https://es.wikipedia.org/wiki/Palacio_Real_de_Olite", "type": "encyclopedia"},
        ],
        "tags": ["palace", "medieval", "navarra", "parador"],
    },
    # ----------------------------------------------------------------------- 20
    {
        "id": "PARA-ES-003",
        "name": "Vallecas Haunted House",
        "name_es": "Casa Encantada de Vallecas",
        "lat": 40.3825, "lon": -3.6517,
        "municipality": "Madrid", "province": "Madrid",
        "category": "paranormal_phenomenon",
        "confidence": "high",
        "date": "1990-11", "date_precision": "month",
        "description": "In November 1990, police responded to a call from a family in the Vallecas district of Madrid. Officers witnessed a crucifix violently torn from a wall, doors opening by themselves, and brown stains appearing on a table. The official police report, filed by Inspector José Pedro Negri, confirms unexplained phenomena — making this one of the only cases in Spain where paranormal activity is documented in an official police report.",
        "sources": [
            {"title": "Expediente Vallecas — Cuarto Milenio", "url": "https://www.cuatro.com/cuarto-milenio/", "type": "television"},
            {"title": "Vallecas case — Iker Jiménez", "url": "https://www.ikerjimenez.com", "type": "research"},
        ],
        "tags": ["poltergeist", "police_report", "madrid", "famous", "investigated", "official_documentation"],
    },
    # ----------------------------------------------------------------------- 21
    {
        "id": "HAUNT-ES-018",
        "name": "Palace of the Counts of Benavente (Zamora)",
        "name_es": "Palacio de los Condes de Benavente (Zamora)",
        "lat": 42.00, "lon": -5.75,
        "municipality": "Benavente", "province": "Zamora",
        "category": "haunted_building",
        "confidence": "low",
        "date": None, "date_precision": None,
        "description": "Medieval palace in Benavente with reports of spectral figures, cold spots, and doors that open and close on their own. The tower is said to be haunted by a former count who died under mysterious circumstances.",
        "sources": [
            {"title": "Castillo-Palacio de los Condes de Benavente", "url": "https://es.wikipedia.org/wiki/Castillo_de_Benavente", "type": "encyclopedia"},
        ],
        "tags": ["palace", "castle", "castile_leon", "zamora"],
    },
    # ----------------------------------------------------------------------- 22
    {
        "id": "HAUNT-ES-019",
        "name": "Castle of Montsoriu",
        "name_es": "Castillo de Montsoriu",
        "lat": 41.7908, "lon": 2.5336,
        "municipality": "Arbúcies", "province": "Girona",
        "category": "haunted_building",
        "confidence": "low",
        "date": None, "date_precision": None,
        "description": "Imposing 10th-century castle in the Montseny mountains, one of the largest Gothic castles in Catalonia. Associated with legends of the Cabrera viscounts. Visitors report apparitions of medieval knights and horses, and strange mists that form around the ruins.",
        "sources": [
            {"title": "Castillo de Montsoriu — Wikipedia", "url": "https://es.wikipedia.org/wiki/Castillo_de_Montsoriu", "type": "encyclopedia"},
        ],
        "tags": ["castle", "gothic", "medieval", "catalonia", "girona"],
    },
    # ----------------------------------------------------------------------- 23
    {
        "id": "HAUNT-ES-020",
        "name": "Castle and Hotel of Lorca",
        "name_es": "Castillo de Lorca",
        "lat": 37.6714, "lon": -1.7014,
        "municipality": "Lorca", "province": "Murcia",
        "category": "haunted_building",
        "confidence": "low",
        "date": None, "date_precision": None,
        "description": "Medieval fortress complex dating to the 9th century. Now partly a Parador hotel. Staff and guests report unexplained noises, spectral figures in the towers, and the scent of incense in the Jewish quarter ruins.",
        "sources": [
            {"title": "Castillo de Lorca — turismo", "url": "https://www.lorcatallerdeltiempo.es", "type": "tourism"},
        ],
        "tags": ["castle", "parador", "medieval", "murcia"],
    },
    # ----------------------------------------------------------------------- 24
    {
        "id": "HAUNT-ES-021",
        "name": "Cave of Salamanca",
        "name_es": "Cueva de Salamanca",
        "lat": 40.9612, "lon": -5.6640,
        "municipality": "Salamanca", "province": "Salamanca",
        "category": "haunted_building",
        "confidence": "low",
        "date": None, "date_precision": None,
        "description": "According to medieval legend, this underground chamber beneath the old church of San Cebrián was a school of black magic run by the Devil himself. Students supposedly included the Marquis of Villena. Cervantes referenced it. The crypt is associated with necromancy and witchcraft traditions.",
        "sources": [
            {"title": "Cueva de Salamanca — Wikipedia", "url": "https://es.wikipedia.org/wiki/Cueva_de_Salamanca", "type": "encyclopedia"},
        ],
        "tags": ["cave", "witchcraft", "devil", "legend", "medieval", "castile_leon"],
    },
    # ----------------------------------------------------------------------- 25
    {
        "id": "HAUNT-ES-022",
        "name": "Monastery of Leyre",
        "name_es": "Monasterio de Leyre",
        "lat": 42.6350, "lon": -1.1717,
        "municipality": "Yesa", "province": "Navarra",
        "category": "haunted_building",
        "confidence": "low",
        "date": None, "date_precision": None,
        "description": "Ancient Benedictine monastery dating to the 9th century, burial site of early Navarrese kings. Monks report hearing plainchant when no services are being held, and seeing hooded figures in the Romanesque crypt — believed to be the spirits of medieval monks.",
        "sources": [
            {"title": "Monasterio de Leyre — Wikipedia", "url": "https://es.wikipedia.org/wiki/Monasterio_de_Leyre", "type": "encyclopedia"},
        ],
        "tags": ["monastery", "benedictine", "crypt", "navarra", "medieval"],
    },
    # ----------------------------------------------------------------------- 26
    {
        "id": "HAUNT-ES-023",
        "name": "Alhama de Aragón Spa Resort",
        "name_es": "Balneario de Alhama de Aragón",
        "lat": 41.2992, "lon": -1.8825,
        "municipality": "Alhama de Aragón", "province": "Zaragoza",
        "category": "haunted_building",
        "confidence": "low",
        "date": None, "date_precision": None,
        "description": "Historic thermal spa resort with underground lake. Guests and staff report spectral sightings in the older wings, including a woman in 19th-century dress who vanishes near the thermal caves.",
        "sources": [
            {"title": "Balneario Alhama de Aragón", "url": "https://www.balnearioalhama.com", "type": "tourism"},
        ],
        "tags": ["spa", "thermal_springs", "aragon", "ghost_woman"],
    },
    # ----------------------------------------------------------------------- 27
    {
        "id": "HAUNT-ES-024",
        "name": "Castle of Belmonte",
        "name_es": "Castillo de Belmonte",
        "lat": 39.5622, "lon": -2.7017,
        "municipality": "Belmonte", "province": "Cuenca",
        "category": "haunted_building",
        "confidence": "low",
        "date": None, "date_precision": None,
        "description": "15th-century castle associated with the Marquis of Villena, rumored practitioner of alchemy and black magic. Legend says his ghost still wanders the chambers, carrying out arcane experiments. Used as a film location for El Cid (1961).",
        "sources": [
            {"title": "Castillo de Belmonte — Wikipedia", "url": "https://es.wikipedia.org/wiki/Castillo_de_Belmonte", "type": "encyclopedia"},
        ],
        "tags": ["castle", "alchemy", "villena", "castile_la_mancha"],
    },
    # ----------------------------------------------------------------------- 28
    {
        "id": "PARA-ES-004",
        "name": "Casa de los Truenos",
        "name_es": "Casa de los Truenos",
        "lat": 36.8381, "lon": -2.4597,
        "municipality": "Almería", "province": "Almería",
        "category": "paranormal_phenomenon",
        "confidence": "low",
        "date": None, "date_precision": None,
        "description": "Abandoned mansion in Almería known for its unexplained thunderous noises heard from within, even on clear nights. Local legend attributes the sounds to a cursed family whose violent history reverberates through the walls.",
        "sources": [
            {"title": "Misterios de Almería", "url": "https://www.espanafascinante.com", "type": "article"},
        ],
        "tags": ["abandoned", "thunder", "almeria", "andalusia"],
    },
    # ----------------------------------------------------------------------- 29
    {
        "id": "HAUNT-ES-025",
        "name": "Ghost Village of Búbal",
        "name_es": "Pueblo Abandonado de Búbal",
        "lat": 42.6305, "lon": -0.2756,
        "municipality": "Búbal", "province": "Huesca",
        "category": "haunted_village",
        "confidence": "low",
        "date": "1971", "date_precision": "year",
        "description": "Village partially submerged by the Búbal Reservoir in the Aragonese Pyrenees. When water levels drop, ruins of the old village emerge. Locals report seeing lights and hearing church bells from beneath the water. The cemetery was relocated but some believe not all remains were moved.",
        "sources": [
            {"title": "Pueblos abandonados del Pirineo", "url": "https://www.turismodeobservacion.com", "type": "article"},
        ],
        "tags": ["abandoned_village", "reservoir", "submerged", "aragon", "pyrenees"],
    },
    # ----------------------------------------------------------------------- 30
    {
        "id": "HAUNT-ES-026",
        "name": "Pazo de Meirás",
        "name_es": "Pazo de Meirás",
        "lat": 43.3289, "lon": -8.2256,
        "municipality": "Sada", "province": "A Coruña",
        "category": "haunted_building",
        "confidence": "low",
        "date": None, "date_precision": None,
        "description": "Historic manor house originally owned by writer Emilia Pardo Bazán, later appropriated by Francisco Franco. Said to be haunted by Pardo Bazán herself. Workers during restoration reported books flying off shelves and the smell of old perfume.",
        "sources": [
            {"title": "Pazo de Meirás — Wikipedia", "url": "https://es.wikipedia.org/wiki/Pazo_de_Meir%C3%A1s", "type": "encyclopedia"},
        ],
        "tags": ["manor", "galicia", "pardo_bazan", "franco"],
    },
    # ----------------------------------------------------------------------- 31
    {
        "id": "HAUNT-ES-027",
        "name": "Castle of Ponferrada",
        "name_es": "Castillo de Ponferrada",
        "lat": 42.5448, "lon": -6.5964,
        "municipality": "Ponferrada", "province": "León",
        "category": "haunted_building",
        "confidence": "low",
        "date": None, "date_precision": None,
        "description": "12th-century Knights Templar castle on the Camino de Santiago. Visitors and guards report seeing hooded figures in the keep, hearing swords clashing, and feeling sudden cold winds in sealed rooms. The Templars were dissolved in 1312 and local legend says their spirits guard hidden treasure.",
        "sources": [
            {"title": "Castillo de Ponferrada — Wikipedia", "url": "https://en.wikipedia.org/wiki/Ponferrada_Castle", "type": "encyclopedia"},
        ],
        "tags": ["templar", "castle", "camino_santiago", "leon", "castile_leon"],
    },
    # ----------------------------------------------------------------------- 32
    {
        "id": "HAUNT-ES-028",
        "name": "Cuartel del Conde Duque",
        "name_es": "Cuartel del Conde Duque",
        "lat": 40.4275, "lon": -3.7106,
        "municipality": "Madrid", "province": "Madrid",
        "category": "haunted_building",
        "confidence": "low",
        "date": None, "date_precision": None,
        "description": "18th-century military barracks now a cultural center. Staff report spectral soldiers in period uniforms, unexplained footsteps in empty corridors, and the sound of drums at night. The basement archives are considered particularly active.",
        "sources": [
            {"title": "Conde Duque Centro Cultural", "url": "https://www.condeduquemadrid.es", "type": "article"},
        ],
        "tags": ["barracks", "military", "cultural_center", "madrid"],
    },
    # ----------------------------------------------------------------------- 33
    {
        "id": "HAUNT-ES-029",
        "name": "Casa de los Picos",
        "name_es": "Casa de los Picos",
        "lat": 40.9467, "lon": -4.1192,
        "municipality": "Segovia", "province": "Segovia",
        "category": "haunted_building",
        "confidence": "low",
        "date": None, "date_precision": None,
        "description": "15th-century mansion with a distinctive diamond-pointed facade. Local legend says the unusual stonework was designed to ward off evil spirits, and that the house was cursed by a Moorish sorcerer. Strange sounds are reported on winter nights.",
        "sources": [
            {"title": "Casa de los Picos — Segovia turismo", "url": "https://www.turismodesegovia.com", "type": "tourism"},
        ],
        "tags": ["mansion", "medieval", "segovia", "castile_leon"],
    },
    # ----------------------------------------------------------------------- 34
    {
        "id": "HAUNT-ES-030",
        "name": "Wax Museum — Passage of Terror",
        "name_es": "Museo de Cera — Pasaje del Terror",
        "lat": 40.4254, "lon": -3.6884,
        "municipality": "Madrid", "province": "Madrid",
        "category": "haunted_building",
        "confidence": "low",
        "date": None, "date_precision": None,
        "description": "Madrid's wax museum and its adjacent Passage of Terror. Staff have reported wax figures being found in different positions overnight, cold spots, and electrical anomalies. Some attribute this to the building's history as an aristocratic residence.",
        "sources": [
            {"title": "Museo de Cera de Madrid", "url": "https://www.museoceramadrid.com", "type": "tourism"},
        ],
        "tags": ["museum", "wax_museum", "madrid"],
    },
    # ----------------------------------------------------------------------- 35
    {
        "id": "HAUNT-ES-031",
        "name": "Castle of Sigüenza",
        "name_es": "Castillo de Sigüenza",
        "lat": 41.0686, "lon": -2.6397,
        "municipality": "Sigüenza", "province": "Guadalajara",
        "category": "haunted_building",
        "confidence": "low",
        "date": None, "date_precision": None,
        "description": "12th-century castle now a Parador hotel. The ghost of Doña Blanca de Borbón, imprisoned and murdered here by order of King Pedro I 'The Cruel' in 1361, is said to appear as a white figure near the tower. Guests have reported hearing sobbing.",
        "sources": [
            {"title": "Parador de Sigüenza", "url": "https://www.parador.es/es/paradores/parador-de-siguenza", "type": "tourism"},
        ],
        "tags": ["castle", "parador", "medieval", "guadalajara", "castile_la_mancha", "white_lady"],
    },
    # ----------------------------------------------------------------------- 36
    {
        "id": "HAUNT-ES-032",
        "name": "Cemetery of Sant Andreu",
        "name_es": "Cementerio de Sant Andreu",
        "lat": 41.4353, "lon": 2.1897,
        "municipality": "Barcelona", "province": "Barcelona",
        "category": "haunted_building",
        "confidence": "low",
        "date": None, "date_precision": None,
        "description": "Historic cemetery in the Sant Andreu district of Barcelona. Night watchmen have reported spectral figures, cold spots, and the sound of whispering among the older graves dating to the 19th century.",
        "sources": [
            {"title": "Cementerios de Barcelona", "url": "https://www.barcelonaturisme.com", "type": "tourism"},
        ],
        "tags": ["cemetery", "barcelona", "catalonia"],
    },
    # ----------------------------------------------------------------------- 37
    {
        "id": "HAUNT-ES-033",
        "name": "Ghost Village of Turruncún",
        "name_es": "Pueblo Abandonado de Turruncún",
        "lat": 42.13, "lon": -2.10,
        "municipality": "Turruncún", "province": "La Rioja",
        "category": "haunted_village",
        "confidence": "low",
        "date": "1970", "date_precision": "decade",
        "description": "Abandoned village in La Rioja depopulated during the rural exodus of the 1960s-70s. Hikers report hearing church bells, seeing lights in empty buildings at night, and an oppressive sensation when exploring the ruins.",
        "sources": [
            {"title": "Pueblos abandonados de La Rioja", "url": "https://www.lariojaturismo.com", "type": "tourism"},
        ],
        "tags": ["abandoned_village", "la_rioja", "rural_exodus"],
    },
    # ----------------------------------------------------------------------- 38
    {
        "id": "HAUNT-ES-034",
        "name": "Castle of Peñíscola — Pope Luna's Ghost",
        "name_es": "Castillo de Peñíscola — El Fantasma del Papa Luna",
        "lat": 40.3575, "lon": 0.4083,
        "municipality": "Peñíscola", "province": "Castellón",
        "category": "haunted_building",
        "confidence": "low",
        "date": None, "date_precision": None,
        "description": "Templar castle where antipope Benedict XIII ('Papa Luna') spent his last years in exile and died in 1423. His ghost is said to roam the corridors, still stubbornly refusing to renounce his claim to the papacy. Guards report hearing Latin prayers at night.",
        "sources": [
            {"title": "Castillo de Peñíscola — Wikipedia", "url": "https://es.wikipedia.org/wiki/Castillo_de_Pe%C3%B1%C3%ADscola", "type": "encyclopedia"},
        ],
        "tags": ["castle", "templar", "antipope", "papa_luna", "castellon", "valencia"],
    },
    # ----------------------------------------------------------------------- 39
    {
        "id": "HAUNT-ES-035",
        "name": "Cortijo El Fraile — Blood Wedding Site",
        "name_es": "Cortijo El Fraile — Bodas de Sangre",
        "lat": 36.8458, "lon": -2.0556,
        "municipality": "Níjar", "province": "Almería",
        "category": "haunted_building",
        "confidence": "low",
        "date": "1928-07-22", "date_precision": "day",
        "description": "Abandoned farmstead where the real-life events that inspired Federico García Lorca's 'Blood Wedding' took place. On July 22, 1928, a bride eloped with her cousin on the eve of her wedding; the groom's brother pursued them and killed the cousin. Visitors report hearing a woman weeping and seeing a figure in a wedding dress.",
        "sources": [
            {"title": "Cortijo El Fraile — Crimen de Níjar", "url": "https://es.wikipedia.org/wiki/Crimen_de_N%C3%ADjar", "type": "encyclopedia"},
        ],
        "tags": ["lorca", "blood_wedding", "murder", "almeria", "andalusia"],
    },
    # ----------------------------------------------------------------------- 40
    {
        "id": "HAUNT-ES-036",
        "name": "San Simón Island — Civil War Prison",
        "name_es": "Isla de San Simón",
        "lat": 42.3247, "lon": -8.6403,
        "municipality": "Redondela", "province": "Pontevedra",
        "category": "haunted_building",
        "confidence": "medium",
        "date": "1936", "date_precision": "decade",
        "description": "Small island in the Ría de Vigo used as a concentration camp during and after the Spanish Civil War (1936-1943). Thousands of Republican prisoners were held in appalling conditions; many died or were executed. Now a cultural venue, but workers report ghostly figures, sounds of suffering, and cold zones.",
        "sources": [
            {"title": "Isla de San Simón — Wikipedia", "url": "https://es.wikipedia.org/wiki/Isla_de_San_Sim%C3%B3n", "type": "encyclopedia"},
        ],
        "tags": ["island", "civil_war", "prison_camp", "galicia", "pontevedra"],
    },
    # ----------------------------------------------------------------------- 41
    {
        "id": "HAUNT-ES-037",
        "name": "Monastery of San Juan de la Peña",
        "name_es": "Monasterio de San Juan de la Peña",
        "lat": 42.5089, "lon": -0.6869,
        "municipality": "Botaya", "province": "Huesca",
        "category": "haunted_building",
        "confidence": "low",
        "date": None, "date_precision": None,
        "description": "Ancient monastery built into a cliff face, burial site of Aragonese kings. Legends associate it with the Holy Grail. Monks have reported ghostly chanting echoing through the Romanesque cloister and shadowy figures in the royal pantheon.",
        "sources": [
            {"title": "San Juan de la Peña — Wikipedia", "url": "https://en.wikipedia.org/wiki/Monastery_of_San_Juan_de_la_Pe%C3%B1a", "type": "encyclopedia"},
        ],
        "tags": ["monastery", "cliff", "holy_grail", "aragon", "royal_pantheon"],
    },
    # ----------------------------------------------------------------------- 42
    {
        "id": "HAUNT-ES-038",
        "name": "Abandoned Village of Amendoeira (Ruesta)",
        "name_es": "Pueblo Abandonado de Ruesta",
        "lat": 42.6167, "lon": -1.0167,
        "municipality": "Urriés", "province": "Zaragoza",
        "category": "haunted_village",
        "confidence": "low",
        "date": "1960", "date_precision": "decade",
        "description": "Medieval village on the Camino de Santiago evacuated when the Yesa Reservoir was built. Though it sits above the waterline, it was never repopulated. Pilgrims report ghostly processions on the old path and hearing a bell toll from the ruined church.",
        "sources": [
            {"title": "Ruesta — Camino de Santiago", "url": "https://www.caminodesantiago.gal", "type": "tourism"},
        ],
        "tags": ["abandoned_village", "camino_santiago", "reservoir", "aragon"],
    },
    # ----------------------------------------------------------------------- 43
    {
        "id": "HAUNT-ES-039",
        "name": "Castillo de Coca",
        "name_es": "Castillo de Coca",
        "lat": 41.2142, "lon": -4.5214,
        "municipality": "Coca", "province": "Segovia",
        "category": "haunted_building",
        "confidence": "low",
        "date": None, "date_precision": None,
        "description": "Stunning 15th-century Mudéjar castle. The ghost of the Infante Don Juan is said to haunt the castle, murdered by his brother King Pedro I. Visitors report hearing dragging chains in the dungeon and seeing a pale figure at the highest window.",
        "sources": [
            {"title": "Castillo de Coca — Wikipedia", "url": "https://es.wikipedia.org/wiki/Castillo_de_Coca", "type": "encyclopedia"},
        ],
        "tags": ["castle", "mudejar", "segovia", "castile_leon"],
    },
    # ----------------------------------------------------------------------- 44
    {
        "id": "PARA-ES-005",
        "name": "Zugarramurdi Witch Caves",
        "name_es": "Cuevas de Zugarramurdi",
        "lat": 43.2697, "lon": -1.5383,
        "municipality": "Zugarramurdi", "province": "Navarra",
        "category": "paranormal_phenomenon",
        "confidence": "medium",
        "date": "1610", "date_precision": "year",
        "description": "Site of the 1610 Logroño witch trials, the largest witch trial in Spanish history. 31 people were accused and 11 burned. The large natural cave was said to host akelarre (witches' sabbaths). Visitors report strange sensations, whispers, and the smell of burning inside the cave.",
        "sources": [
            {"title": "Zugarramurdi — Wikipedia", "url": "https://en.wikipedia.org/wiki/Zugarramurdi", "type": "encyclopedia"},
            {"title": "Museo de las Brujas", "url": "https://www.turismo.navarra.es", "type": "tourism"},
        ],
        "tags": ["witchcraft", "cave", "witch_trials", "inquisition", "navarra", "basque"],
    },
    # ----------------------------------------------------------------------- 45
    {
        "id": "HAUNT-ES-040",
        "name": "Abandoned Canfranc International Railway Station",
        "name_es": "Estación Internacional de Canfranc",
        "lat": 42.7517, "lon": -0.5164,
        "municipality": "Canfranc", "province": "Huesca",
        "category": "haunted_building",
        "confidence": "low",
        "date": "1970", "date_precision": "decade",
        "description": "Massive Art Deco railway station opened in 1928, closed in 1970. At 241m long, it was one of Europe's largest stations. Used for Nazi gold smuggling in WWII. Its vast empty halls echo with unexplained sounds; night visitors report seeing figures in 1940s clothing on the platforms.",
        "sources": [
            {"title": "Canfranc station — Wikipedia", "url": "https://en.wikipedia.org/wiki/Canfranc_International_railway_station", "type": "encyclopedia"},
        ],
        "tags": ["railway", "abandoned", "art_deco", "wwii", "aragon", "pyrenees"],
    },
    # ----------------------------------------------------------------------- 46
    {
        "id": "HAUNT-ES-041",
        "name": "El Escorial — Royal Monastery",
        "name_es": "Real Monasterio de El Escorial",
        "lat": 40.5893, "lon": -4.1475,
        "municipality": "San Lorenzo de El Escorial", "province": "Madrid",
        "category": "haunted_building",
        "confidence": "low",
        "date": None, "date_precision": None,
        "description": "Philip II's massive 16th-century monastery-palace. Multiple ghosts are reported: Philip II himself, seen shuffling through corridors in black; a ghostly black dog (El Perro del Escorial) heard howling before royal deaths; and spectral monks in the Royal Crypt where 26 kings and queens are buried.",
        "sources": [
            {"title": "El Escorial — Wikipedia", "url": "https://en.wikipedia.org/wiki/El_Escorial", "type": "encyclopedia"},
        ],
        "tags": ["monastery", "palace", "royal", "philip_ii", "madrid", "unesco"],
    },
    # ----------------------------------------------------------------------- 47
    {
        "id": "HAUNT-ES-042",
        "name": "Castle of Sos del Rey Católico",
        "name_es": "Castillo de Sos del Rey Católico",
        "lat": 42.4975, "lon": -1.2128,
        "municipality": "Sos del Rey Católico", "province": "Zaragoza",
        "category": "haunted_building",
        "confidence": "low",
        "date": None, "date_precision": None,
        "description": "Birthplace of Ferdinand II of Aragon. The medieval town and castle ruins are associated with ghostly sightings of a queen in mourning dress. The Jewish quarter's narrow streets are said to produce whispers with no identifiable source.",
        "sources": [
            {"title": "Sos del Rey Católico — turismo", "url": "https://www.sosdelreycatolico.com", "type": "tourism"},
        ],
        "tags": ["castle", "medieval", "ferdinand_ii", "aragon", "jewish_quarter"],
    },
    # ----------------------------------------------------------------------- 48
    {
        "id": "PARA-ES-006",
        "name": "Garajonay Forest — Silbo and Spirits",
        "name_es": "Bosque de Garajonay — Silbidos y Espíritus",
        "lat": 28.1125, "lon": -17.2367,
        "municipality": "San Sebastián de la Gomera", "province": "Santa Cruz de Tenerife",
        "category": "paranormal_phenomenon",
        "confidence": "low",
        "date": None, "date_precision": None,
        "description": "Ancient laurel forest on La Gomera (Canary Islands), UNESCO World Heritage Site. Named after the Guanche legend of Gara and Jonay, star-crossed lovers. The perpetual mist and eerie silence inspire reports of ghostly voices, mysterious silhouettes, and the sensation of being followed. The pre-Hispanic Guanche considered it sacred.",
        "sources": [
            {"title": "Garajonay National Park — Wikipedia", "url": "https://en.wikipedia.org/wiki/Garajonay_National_Park", "type": "encyclopedia"},
        ],
        "tags": ["forest", "canary_islands", "guanche", "unesco", "mist", "sacred"],
    },
    # ----------------------------------------------------------------------- 49
    {
        "id": "HAUNT-ES-043",
        "name": "Bellavista Sanatorium (Asturias)",
        "name_es": "Sanatorio de Bellavista",
        "lat": 43.39, "lon": -6.07,
        "municipality": "Grado", "province": "Asturias",
        "category": "haunted_building",
        "confidence": "low",
        "date": "1940", "date_precision": "decade",
        "description": "Abandoned tuberculosis sanatorium in rural Asturias. Patients died in large numbers. Urban explorers report shadow figures, doors slamming in windless corridors, and equipment draining batteries inexplicably.",
        "sources": [
            {"title": "Sanatorio de Bellavista — Asturias", "url": "https://www.lugaresabandonados.com", "type": "article"},
        ],
        "tags": ["abandoned", "sanatorium", "tuberculosis", "asturias"],
    },
    # ----------------------------------------------------------------------- 50
    {
        "id": "HAUNT-ES-044",
        "name": "Baena Castle — Ghost of the Moor",
        "name_es": "Castillo de Baena — El Fantasma del Moro",
        "lat": 37.6167, "lon": -4.3250,
        "municipality": "Baena", "province": "Córdoba",
        "category": "haunted_building",
        "confidence": "low",
        "date": None, "date_precision": None,
        "description": "Medieval fortress overlooking Baena. Local legend tells of a Moorish lord who refused to leave after the Reconquista and was sealed within the walls. His ghost supposedly roams the battlements on moonless nights.",
        "sources": [
            {"title": "Castillo de Baena", "url": "https://www.baenacultura.es", "type": "article"},
        ],
        "tags": ["castle", "moorish", "reconquista", "cordoba", "andalusia"],
    },
    # ----------------------------------------------------------------------- 51
    {
        "id": "HAUNT-ES-045",
        "name": "Abandoned Preventorio de Aguas de Busot",
        "name_es": "Preventorio de Aguas de Busot",
        "lat": 38.5092, "lon": -0.4158,
        "municipality": "Aigües", "province": "Alicante",
        "category": "haunted_building",
        "confidence": "medium",
        "date": "1940", "date_precision": "decade",
        "description": "Massive abandoned sanatorium built in 1910 in the mountains near Alicante. Used as a children's tuberculosis preventorium during the Franco era. Many children died in harsh conditions. Paranormal investigators have recorded EVPs of children's voices and laughter in the empty wards.",
        "sources": [
            {"title": "Preventorio de Aguas de Busot", "url": "https://www.atlasobscura.com/places/preventorio-de-aguas-de-busot", "type": "article"},
        ],
        "tags": ["abandoned", "sanatorium", "children", "tuberculosis", "alicante", "valencia"],
    },
]


# ========================================================================== #
#  3.  BUILD FEATURES                                                        #
# ========================================================================== #

def build_features() -> list[dict]:
    """Convert hardcoded entries into GeoJSON features, geocoding as needed."""
    features: list[dict] = []
    need_geocoding: list[dict] = []

    for entry in HAUNTED_LOCATIONS:
        if entry["lat"] is not None and entry["lon"] is not None:
            feat = make_feature(
                id_=entry["id"],
                name=entry["name"],
                name_es=entry["name_es"],
                category=entry["category"],
                lon=entry["lon"],
                lat=entry["lat"],
                description=entry["description"],
                confidence=entry["confidence"],
                date=entry.get("date"),
                date_precision=entry.get("date_precision"),
                sources=entry.get("sources", []),
                tags=entry.get("tags", []),
            )
            features.append(feat)
        else:
            need_geocoding.append(entry)

    # Geocode entries without coords
    if need_geocoding:
        print(f"\nGeocoding {len(need_geocoding)} entries without coordinates...")
        for entry in need_geocoding:
            print(f"  Geocoding: {entry['name_es']} ({entry['municipality']}, {entry['province']})")
            result = geocode_spanish_place(
                entry["name_es"],
                municipality=entry.get("municipality"),
                province=entry.get("province"),
            )
            if result:
                print(f"    -> Found: {result['display_name']} ({result['lat']}, {result['lon']})")
                feat = make_feature(
                    id_=entry["id"],
                    name=entry["name"],
                    name_es=entry["name_es"],
                    category=entry["category"],
                    lon=result["lon"],
                    lat=result["lat"],
                    description=entry["description"],
                    confidence=entry["confidence"],
                    date=entry.get("date"),
                    date_precision=entry.get("date_precision"),
                    sources=entry.get("sources", []),
                    tags=entry.get("tags", []),
                )
                features.append(feat)
            else:
                print(f"    -> FAILED to geocode, skipping.")

    return features


# ========================================================================== #
#  4.  MAIN                                                                  #
# ========================================================================== #

def main():
    print("=" * 60)
    print("  Spain Haunted Locations — Scraper & Compiler")
    print("=" * 60)

    # --- Web scraping (best-effort) ---
    print("\n[1/4] Attempting web scraping...")
    scraped = scrape_web_sources()
    if scraped:
        print(f"  Found {len(scraped)} headings from web. (Used for cross-reference only.)")
    else:
        print("  No web data retrieved — proceeding with hardcoded dataset.")

    # --- Build features ---
    print(f"\n[2/4] Building features from {len(HAUNTED_LOCATIONS)} hardcoded entries...")
    features = build_features()
    print(f"  Built {len(features)} features.")

    # --- Save raw JSON ---
    print("\n[3/4] Saving raw data...")
    raw_data = {
        "metadata": {
            "source": "scrape_haunted.py",
            "hardcoded_entries": len(HAUNTED_LOCATIONS),
            "scraped_headings": len(scraped),
            "features_built": len(features),
        },
        "hardcoded": HAUNTED_LOCATIONS,
        "scraped_headings": scraped,
    }
    raw_path = DATA_RAW / "haunted_locations.json"
    raw_path.parent.mkdir(parents=True, exist_ok=True)
    with open(raw_path, "w", encoding="utf-8") as f:
        json.dump(raw_data, f, ensure_ascii=False, indent=2)
    print(f"  Saved raw data to {raw_path}")

    # --- Save processed GeoJSON ---
    print("\n[4/4] Saving processed GeoJSON...")
    collection = make_feature_collection(
        features,
        title="Haunted Locations in Spain",
        description=(
            "Comprehensive dataset of haunted buildings, ghost villages, "
            "and paranormal phenomena across Spain. Compiled from published "
            "sources, paranormal investigation reports, and folklore."
        ),
    )
    processed_path = DATA_PROCESSED / "haunted_locations.geojson"
    save_geojson(collection, processed_path)

    # --- Summary ---
    print("\n" + "=" * 60)
    print(f"  DONE: {len(features)} haunted locations compiled.")
    print(f"  Raw JSON:       {raw_path}")
    print(f"  Processed GeoJSON: {processed_path}")

    # Category breakdown
    cats: dict[str, int] = {}
    for f in features:
        c = f["properties"]["category"]
        cats[c] = cats.get(c, 0) + 1
    print("\n  Category breakdown:")
    for cat, count in sorted(cats.items()):
        print(f"    {cat}: {count}")

    # Confidence breakdown
    confs: dict[str, int] = {}
    for f in features:
        c = f["properties"]["confidence"]
        confs[c] = confs.get(c, 0) + 1
    print("\n  Confidence breakdown:")
    for conf, count in sorted(confs.items()):
        print(f"    {conf}: {count}")

    print("=" * 60)


if __name__ == "__main__":
    main()
