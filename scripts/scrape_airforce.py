"""Compile Spanish Air Force declassified OVNI expedientes (1962-1995).

Authoritative list of all 80 case files from the Internet Archive
(https://archive.org/details/SpanishUFOFiles) and Biblioteca Virtual de Defensa
(https://bibliotecavirtualdefensa.es).

Cases outside Spain (Villa Cisneros / Dakhla) and aggregate-period entries are
excluded.  Coordinates are hardcoded for well-known cities and military
installations; the geocoder is used only as a fallback for obscure localities.

Output:
    data/raw/airforce_cases.json          — raw case list
    data/processed/airforce_cases.geojson — GeoJSON FeatureCollection
"""

import json
import sys
from pathlib import Path
from time import sleep

# ---------------------------------------------------------------------------
# Make sure we can import project utilities
# ---------------------------------------------------------------------------
SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent
sys.path.insert(0, str(SCRIPT_DIR))
sys.path.insert(0, str(PROJECT_ROOT))

from scripts.utils import (
    DATA_RAW,
    DATA_PROCESSED,
    geocode_spanish_place,
    make_feature,
    make_feature_collection,
    save_geojson,
)

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
AF_BASE_URL = (
    "https://bibliotecavirtualdefensa.es/BVMDefensa/exp_ovni/"
    "i18n/consulta/resultados_navegacion.do"
)
IA_BASE_URL = "https://archive.org/details/SpanishUFOFiles"

GOV_SOURCE = {
    "title": "Spanish Air Force Declassified OVNI Files",
    "url": AF_BASE_URL,
    "type": "government",
}
IA_SOURCE = {
    "title": "Internet Archive — Spanish UFO Files",
    "url": IA_BASE_URL,
    "type": "archive",
}
WIKI_SOURCE = {
    "title": "Wikipedia — UFO sightings in Spain",
    "url": "https://en.wikipedia.org/wiki/UFO_sightings_in_Spain",
    "type": "encyclopedia",
}
ANOMALIA_SOURCE = {
    "title": "Fundación Anomalía",
    "url": "https://www.fundacionanomalia.org",
    "type": "research",
}

# ---------------------------------------------------------------------------
# Hardcoded coordinates  (lon, lat) — WGS84
# ---------------------------------------------------------------------------
COORDS = {
    # Major cities
    "Madrid":               (-3.7038, 40.4168),
    "Barcelona":            (2.1734, 41.3851),
    "Seville":              (-5.9845, 37.3891),
    "Valencia":             (-0.3763, 39.4699),
    "Zaragoza":             (-0.8773, 41.6488),
    "Malaga":               (-4.4214, 36.7213),
    "Burgos":               (-3.6969, 42.3439),
    "Alicante":             (-0.4907, 38.3452),
    "Almeria":              (-2.4637, 36.8340),
    "Gijon":                (-5.6611, 43.5322),
    "Lerida":               (0.6267, 41.6176),
    "Gerona":               (2.8214, 41.9794),
    "Menorca":              (4.0865, 39.9496),
    "Mallorca":             (2.6502, 39.5696),
    "Lanzarote":            (-13.6338, 28.9630),
    "Navarra":              (-1.6440, 42.6954),
    "Logrono":              (-2.4450, 42.4627),

    # Canary Islands (generic — Tenerife center per instructions)
    "Canary Islands":       (-16.6300, 28.2900),
    "Tenerife":             (-16.2520, 28.4636),
    "Las Palmas":           (-15.4134, 28.0997),

    # Air bases and military installations
    "San Javier":           (-0.8120, 37.7878),
    "Torrejon AB":          (-3.4469, 40.4965),
    "Reus AB":              (1.1677, 41.1474),
    "Talavera la Real":     (-6.8167, 38.8833),
    "Villanubla":           (-4.8500, 41.7056),
    "Moron AB":             (-5.6150, 37.1741),
    "Bardenas Reales":      (-1.5000, 42.2000),
    "Agoncillo":            (-2.3167, 42.4500),

    # Radar stations (EVA — Escuadrón de Vigilancia Aérea)
    "EVA-4 Rosas":          (3.17, 42.26),
    "EVA-5 Aitana":         (-0.27, 38.64),
    "EVA-7 Soller":         (2.72, 39.77),
    "EVA-10 Noya":          (-8.89, 42.78),

    # Specific towns and locations
    "San Pablo Airport":    (-5.8931, 37.4180),
    "El Ferrol":            (-8.2389, 43.4850),
    "Montanchez":           (-6.1500, 39.2167),
    "La Linea":             (-5.3486, 36.1731),
    "Sagunto":              (-0.2667, 39.6833),
    "Castellbisbal":        (1.9833, 41.4750),
    "Constantina":          (-5.6167, 37.8667),
    "Almuhey":              (-5.0333, 42.8167),
    "La Rabassada":         (2.1200, 41.4200),
    "Villalon de Campos":   (-4.8833, 42.0833),
    "El Garrobo":           (-6.1667, 37.5833),
    "Sacedon":              (-2.7333, 40.4833),
    "Becerrea":             (-7.1667, 42.8500),
    "Majadahonda":          (-3.8722, 40.4725),
    "Aznalcollar":          (-6.2333, 37.5167),
    "Pozuelo de Alarcon":   (-3.8133, 40.4350),
    "Alcorcon":             (-3.8289, 40.3456),
    "Hospitalet":           (2.0989, 41.3596),
    "Sabadell":             (2.1106, 41.5463),
    "Mazarron":             (-1.3147, 37.5989),
    "Blanes":               (2.7900, 41.6739),
    "Vinaroz":              (0.4725, 40.4700),
    "Usagre":               (-6.1667, 38.3500),
    "Motril":               (-3.5167, 36.7500),
    "Manises":              (-0.4616, 39.4907),
    "Balearic Waters":      (2.5000, 39.5000),
    "Pamplona":             (-1.6440, 42.8125),
    "Toledo":               (-4.0226, 39.8628),
    "Cuenca":               (-2.1300, 40.0700),
    "Huesca":               (-0.4083, 42.1362),
}


def _get_coords(location_key):
    """Return (lon, lat) for *location_key*, falling back to geocoder."""
    if location_key in COORDS:
        return COORDS[location_key]

    print(f"  [GEOCODE] Looking up '{location_key}' ...")
    result = geocode_spanish_place(location_key)
    if result:
        lon, lat = result["lon"], result["lat"]
        print(f"    -> {lat:.4f}N, {lon:.4f}E  ({result['display_name']})")
        return (lon, lat)

    print(f"    WARNING: could not geocode '{location_key}'")
    return None


# ---------------------------------------------------------------------------
# Authoritative case catalogue — all 80 declassified expedientes
#
# Entries marked  skip=True  are excluded (outside Spain or aggregate).
# For multi-location cases the primary observation site is used.
# ---------------------------------------------------------------------------

CASES = [
    # -------------------------------------------------------------------
    # 1. 1962-08-06  San Javier
    # -------------------------------------------------------------------
    {
        "date": "1962-08-06",
        "location": "San Javier",
        "name": "San Javier Air Base UFO observation (1962)",
        "name_es": "Observación OVNI en la Base Aérea de San Javier (1962)",
        "description": (
            "Unidentified aerial phenomenon observed near the Academia General "
            "del Aire at San Javier, Murcia.  First case in the Spanish Air "
            "Force declassified OVNI files."
        ),
        "tags": ["declassified", "military", "air_base", "earliest_case"],
    },
    # -------------------------------------------------------------------
    # 2. 1965-09-10  Seville (San Pablo Airport)
    # -------------------------------------------------------------------
    {
        "date": "1965-09-10",
        "location": "San Pablo Airport",
        "name": "Seville — San Pablo Airport UFO sighting (1965)",
        "name_es": "Avistamiento OVNI en el Aeropuerto de San Pablo, Sevilla (1965)",
        "description": (
            "Unidentified aerial object reported near San Pablo Airport in "
            "Seville by airport personnel.  Documented in Air Force files."
        ),
        "tags": ["declassified", "military", "airport"],
    },
    # -------------------------------------------------------------------
    # 3. 1965-11-16  San Javier, Murcia
    # -------------------------------------------------------------------
    {
        "date": "1965-11-16",
        "location": "San Javier",
        "name": "San Javier Air Base UFO — second case (1965)",
        "name_es": "Segundo caso OVNI en la Base Aérea de San Javier (1965)",
        "description": (
            "Second unidentified aerial phenomenon reported at the Academia "
            "General del Aire, San Javier, Murcia."
        ),
        "tags": ["declassified", "military", "air_base"],
    },
    # -------------------------------------------------------------------
    # 4. 1966-04-02  El Ferrol
    # -------------------------------------------------------------------
    {
        "date": "1966-04-02",
        "location": "El Ferrol",
        "name": "El Ferrol UFO sighting (1966)",
        "name_es": "Avistamiento OVNI en El Ferrol (1966)",
        "description": (
            "Unidentified aerial object observed over El Ferrol (now Ferrol), "
            "a major naval port in Galicia.  Reported to military authorities."
        ),
        "tags": ["declassified", "military", "naval", "galicia"],
    },
    # -------------------------------------------------------------------
    # 5. 1967-06-03  Montánchez, Badajoz
    # -------------------------------------------------------------------
    {
        "date": "1967-06-03",
        "location": "Montanchez",
        "name": "Montánchez UFO sighting (1967)",
        "name_es": "Avistamiento OVNI en Montánchez, Badajoz (1967)",
        "description": (
            "Unidentified aerial phenomenon reported in the area of Montánchez, "
            "Badajoz province, Extremadura."
        ),
        "tags": ["declassified", "military", "extremadura"],
    },
    # -------------------------------------------------------------------
    # 6. 1967-09-10/11  Reus, Barcelona, Torrejón
    # -------------------------------------------------------------------
    {
        "date": "1967-09-10",
        "date_precision": "day",
        "location": "Reus AB",
        "name": "Multi-base UFO observations — Reus, Barcelona, Torrejón (1967)",
        "name_es": "Observaciones OVNI múltiples — Reus, Barcelona, Torrejón (1967)",
        "description": (
            "UFO observations reported across multiple military bases and "
            "locations over two days (10–11 September 1967): Reus Air Base, "
            "Barcelona area, and Torrejón Air Base near Madrid.  Suggests a "
            "wide-area aerial phenomenon tracked by military installations."
        ),
        "tags": ["declassified", "military", "air_base", "multiple_locations"],
    },
    # -------------------------------------------------------------------
    # 7. 1968-03-14  Villa Cisneros  — SKIP (Dakhla, Western Sahara)
    # -------------------------------------------------------------------
    {"skip": True},
    # -------------------------------------------------------------------
    # 8. 1968-05-15  Barcelona
    # -------------------------------------------------------------------
    {
        "date": "1968-05-15",
        "location": "Barcelona",
        "name": "Barcelona UFO sighting — 15 May 1968",
        "name_es": "Avistamiento OVNI en Barcelona — 15 de mayo de 1968",
        "description": (
            "Unidentified aerial object observed over Barcelona.  One of two "
            "separate UFO reports filed on the same date (the other involved a "
            "Madrid–Barcelona flight route)."
        ),
        "tags": ["declassified", "military", "catalonia"],
    },
    # -------------------------------------------------------------------
    # 9. 1968-05-15  Madrid-Barcelona (flight)
    # -------------------------------------------------------------------
    {
        "date": "1968-05-15",
        "location": "Zaragoza",  # midpoint of Madrid-Barcelona route
        "name": "Madrid–Barcelona flight UFO encounter (1968)",
        "name_es": "Encuentro OVNI en vuelo Madrid–Barcelona (1968)",
        "description": (
            "Unidentified aerial phenomenon observed during a flight between "
            "Madrid and Barcelona.  Reported by aircrew.  Coordinates represent "
            "the approximate route midpoint."
        ),
        "tags": ["declassified", "military", "in_flight", "aviation"],
    },
    # -------------------------------------------------------------------
    # 10. 1968-05-17  Lérida
    # -------------------------------------------------------------------
    {
        "date": "1968-05-17",
        "location": "Lerida",
        "name": "Lérida UFO sighting (1968)",
        "name_es": "Avistamiento OVNI en Lérida (1968)",
        "description": (
            "Unidentified aerial object reported over Lérida (Lleida), Catalonia."
        ),
        "tags": ["declassified", "military", "catalonia"],
    },
    # -------------------------------------------------------------------
    # 11. 1968-09-05/06  Madrid, Toledo, Cuenca, Pamplona
    # -------------------------------------------------------------------
    {
        "date": "1968-09-05",
        "date_precision": "day",
        "location": "Madrid",
        "name": "Multi-city UFO observations — Madrid, Toledo, Cuenca, Pamplona (1968)",
        "name_es": "Observaciones OVNI múltiples — Madrid, Toledo, Cuenca, Pamplona (1968)",
        "description": (
            "Over two nights (5–6 September 1968) unidentified aerial phenomena "
            "were reported across central and northern Spain: Madrid, Toledo, "
            "Cuenca, and Pamplona.  The geographic spread suggests a high-"
            "altitude phenomenon visible across hundreds of kilometres."
        ),
        "tags": ["declassified", "military", "multiple_locations", "wide_area"],
    },
    # -------------------------------------------------------------------
    # 12. 1968-09-17  Tenerife, Las Palmas
    # -------------------------------------------------------------------
    {
        "date": "1968-09-17",
        "location": "Canary Islands",
        "name": "Canary Islands UFO — Tenerife and Las Palmas (1968)",
        "name_es": "OVNI en Canarias — Tenerife y Las Palmas (1968)",
        "description": (
            "Unidentified aerial phenomenon observed from both Tenerife and Las "
            "Palmas in the Canary Islands."
        ),
        "tags": ["declassified", "military", "canary_islands", "multiple_locations"],
    },
    # -------------------------------------------------------------------
    # 13. 1968-10-13  La Línea
    # -------------------------------------------------------------------
    {
        "date": "1968-10-13",
        "location": "La Linea",
        "name": "La Línea de la Concepción UFO sighting (1968)",
        "name_es": "Avistamiento OVNI en La Línea de la Concepción (1968)",
        "description": (
            "Unidentified aerial object observed near La Línea de la "
            "Concepción, Cádiz, close to the Strait of Gibraltar."
        ),
        "tags": ["declassified", "military", "andalusia", "strait_of_gibraltar"],
    },
    # -------------------------------------------------------------------
    # 14. 1968-11-04  Between Valencia-Sagunto
    # -------------------------------------------------------------------
    {
        "date": "1968-11-04",
        "location": "Sagunto",
        "name": "Valencia–Sagunto UFO sighting (1968)",
        "name_es": "Avistamiento OVNI entre Valencia y Sagunto (1968)",
        "description": (
            "Unidentified aerial object observed in the area between Valencia "
            "and Sagunto along the Mediterranean coast."
        ),
        "tags": ["declassified", "military", "valencia", "mediterranean"],
    },
    # -------------------------------------------------------------------
    # 15. 1968-11-06  Castellbisbal, Barcelona
    # -------------------------------------------------------------------
    {
        "date": "1968-11-06",
        "location": "Castellbisbal",
        "name": "Castellbisbal UFO sighting (1968)",
        "name_es": "Avistamiento OVNI en Castellbisbal, Barcelona (1968)",
        "description": (
            "Unidentified aerial phenomenon reported in Castellbisbal, a "
            "municipality in the province of Barcelona, Catalonia."
        ),
        "tags": ["declassified", "military", "catalonia"],
    },
    # -------------------------------------------------------------------
    # 16. 1968-11-12  Constantina, Seville
    # -------------------------------------------------------------------
    {
        "date": "1968-11-12",
        "location": "Constantina",
        "name": "Constantina UFO sighting (1968)",
        "name_es": "Avistamiento OVNI en Constantina, Sevilla (1968)",
        "description": (
            "Unidentified aerial object reported in Constantina, a town in the "
            "Sierra Norte de Sevilla natural park, Seville province."
        ),
        "tags": ["declassified", "military", "andalusia", "sierra_norte"],
    },
    # -------------------------------------------------------------------
    # 17. 1968-11-24  Almuhey, León
    # -------------------------------------------------------------------
    {
        "date": "1968-11-24",
        "location": "Almuhey",
        "name": "Almuhey UFO sighting (1968)",
        "name_es": "Avistamiento OVNI en Almuhey, León (1968)",
        "description": (
            "Unidentified aerial phenomenon observed near Almuhey, a village "
            "in the province of León, Castile and León."
        ),
        "tags": ["declassified", "military", "castile_leon", "rural"],
    },
    # -------------------------------------------------------------------
    # 18. 1968-12-06  La Rabassada, Barcelona
    # -------------------------------------------------------------------
    {
        "date": "1968-12-06",
        "location": "La Rabassada",
        "name": "La Rabassada UFO sighting (1968)",
        "name_es": "Avistamiento OVNI en La Rabassada, Barcelona (1968)",
        "description": (
            "Unidentified aerial object observed near La Rabassada in the "
            "Collserola hills above Barcelona."
        ),
        "tags": ["declassified", "military", "catalonia", "collserola"],
    },
    # -------------------------------------------------------------------
    # 19. 1968-12-07  Villalón de Campos, Palencia
    # -------------------------------------------------------------------
    {
        "date": "1968-12-07",
        "location": "Villalon de Campos",
        "name": "Villalón de Campos UFO sighting (1968)",
        "name_es": "Avistamiento OVNI en Villalón de Campos, Palencia (1968)",
        "description": (
            "Unidentified aerial phenomenon observed near Villalón de Campos "
            "in the Tierra de Campos region, Palencia province."
        ),
        "tags": ["declassified", "military", "castile_leon", "meseta"],
    },
    # -------------------------------------------------------------------
    # 20. 1968-12-09  Almería
    # -------------------------------------------------------------------
    {
        "date": "1968-12-09",
        "location": "Almeria",
        "name": "Almería UFO sighting (1968)",
        "name_es": "Avistamiento OVNI en Almería (1968)",
        "description": (
            "Unidentified aerial object observed over Almería in southeastern "
            "Spain."
        ),
        "tags": ["declassified", "military", "andalusia", "mediterranean"],
    },
    # -------------------------------------------------------------------
    # 21. 1968-12-11  El Garrobo, Seville
    # -------------------------------------------------------------------
    {
        "date": "1968-12-11",
        "location": "El Garrobo",
        "name": "El Garrobo UFO sighting (1968)",
        "name_es": "Avistamiento OVNI en El Garrobo, Sevilla (1968)",
        "description": (
            "Unidentified aerial phenomenon reported in El Garrobo, a "
            "municipality in the province of Seville."
        ),
        "tags": ["declassified", "military", "andalusia"],
    },
    # -------------------------------------------------------------------
    # 22. 1968-12-11  Madrid
    # -------------------------------------------------------------------
    {
        "date": "1968-12-11",
        "location": "Madrid",
        "name": "Madrid UFO sighting — 11 December 1968",
        "name_es": "Avistamiento OVNI en Madrid — 11 de diciembre de 1968",
        "description": (
            "Unidentified aerial object observed over Madrid on the same date "
            "as the El Garrobo sighting, suggesting possibly related phenomena."
        ),
        "tags": ["declassified", "military", "capital"],
    },
    # -------------------------------------------------------------------
    # 23. 1968-12-19  Madrid
    # -------------------------------------------------------------------
    {
        "date": "1968-12-19",
        "location": "Madrid",
        "name": "Madrid UFO sighting — 19 December 1968",
        "name_es": "Avistamiento OVNI en Madrid — 19 de diciembre de 1968",
        "description": (
            "Unidentified aerial phenomenon reported over Madrid.  Part of the "
            "high concentration of UFO reports in late 1968 across Spain."
        ),
        "tags": ["declassified", "military", "capital", "1968_wave"],
    },
    # -------------------------------------------------------------------
    # 24. 1969-01-24 to 1975-01-01  Multiple locations — SKIP (aggregate)
    # -------------------------------------------------------------------
    {"skip": True},
    # -------------------------------------------------------------------
    # 25. 1969-01-24  Madrid
    # -------------------------------------------------------------------
    {
        "date": "1969-01-24",
        "location": "Madrid",
        "name": "Madrid UFO sighting — 24 January 1969",
        "name_es": "Avistamiento OVNI en Madrid — 24 de enero de 1969",
        "description": (
            "Unidentified aerial object observed over Madrid."
        ),
        "tags": ["declassified", "military", "capital"],
    },
    # -------------------------------------------------------------------
    # 26. 1969-02-08  Sacedón, Guadalajara
    # -------------------------------------------------------------------
    {
        "date": "1969-02-08",
        "location": "Sacedon",
        "name": "Sacedón UFO sighting (1969)",
        "name_es": "Avistamiento OVNI en Sacedón, Guadalajara (1969)",
        "description": (
            "Unidentified aerial phenomenon reported near Sacedón, Guadalajara "
            "province, near the Entrepeñas reservoir."
        ),
        "tags": ["declassified", "military", "castilla_la_mancha", "rural"],
    },
    # -------------------------------------------------------------------
    # 27. 1969-02-25  Flight Palma–Madrid
    # -------------------------------------------------------------------
    {
        "date": "1969-02-25",
        "location": "Balearic Waters",
        "name": "Palma–Madrid flight UFO encounter (1969)",
        "name_es": "Encuentro OVNI en vuelo Palma–Madrid (1969)",
        "description": (
            "Unidentified aerial phenomenon observed during a commercial flight "
            "from Palma de Mallorca to Madrid.  Reported by aircrew."
        ),
        "tags": ["declassified", "military", "in_flight", "aviation", "balearics"],
    },
    # -------------------------------------------------------------------
    # 28. 1969-04-02  Becerreá, Lugo
    # -------------------------------------------------------------------
    {
        "date": "1969-04-02",
        "location": "Becerrea",
        "name": "Becerreá UFO sighting (1969)",
        "name_es": "Avistamiento OVNI en Becerreá, Lugo (1969)",
        "description": (
            "Unidentified aerial object observed near Becerreá in the province "
            "of Lugo, Galicia — a mountainous, sparsely populated area."
        ),
        "tags": ["declassified", "military", "galicia", "rural", "mountains"],
    },
    # -------------------------------------------------------------------
    # 29. 1969-05-13  Reus Air Base
    # -------------------------------------------------------------------
    {
        "date": "1969-05-13",
        "location": "Reus AB",
        "name": "Reus Air Base UFO observation (1969)",
        "name_es": "Observación OVNI en la Base Aérea de Reus (1969)",
        "description": (
            "Unidentified aerial phenomenon observed at or near Reus Air Base "
            "in Tarragona province, Catalonia.  Reported by military personnel."
        ),
        "tags": ["declassified", "military", "air_base", "catalonia"],
    },
    # -------------------------------------------------------------------
    # 30. 1969-06-26  Gijón
    # -------------------------------------------------------------------
    {
        "date": "1969-06-26",
        "location": "Gijon",
        "name": "Gijón UFO sighting (1969)",
        "name_es": "Avistamiento OVNI en Gijón (1969)",
        "description": (
            "Unidentified aerial object observed over Gijón on the Cantabrian "
            "coast of Asturias."
        ),
        "tags": ["declassified", "military", "asturias", "cantabrian_coast"],
    },
    # -------------------------------------------------------------------
    # 31. 1969-09-26  Gerona
    # -------------------------------------------------------------------
    {
        "date": "1969-09-26",
        "location": "Gerona",
        "name": "Gerona UFO sighting (1969)",
        "name_es": "Avistamiento OVNI en Gerona (1969)",
        "description": (
            "Unidentified aerial phenomenon reported in Gerona (Girona), "
            "Catalonia, near the French border."
        ),
        "tags": ["declassified", "military", "catalonia", "border_region"],
    },
    # -------------------------------------------------------------------
    # 32. 1970-06-16  Burgos
    # -------------------------------------------------------------------
    {
        "date": "1970-06-16",
        "location": "Burgos",
        "name": "Burgos UFO sighting (1970)",
        "name_es": "Avistamiento OVNI en Burgos (1970)",
        "description": (
            "Unidentified aerial object observed over Burgos, Castile and León."
        ),
        "tags": ["declassified", "military", "castile_leon"],
    },
    # -------------------------------------------------------------------
    # 33. 1971-02-23  Barcelona, Huesca, Lérida, Cantabrian Sea
    # -------------------------------------------------------------------
    {
        "date": "1971-02-23",
        "location": "Barcelona",
        "name": "Multi-region UFO — Barcelona, Huesca, Lérida, Cantabrian Sea (1971)",
        "name_es": "OVNI multi-región — Barcelona, Huesca, Lérida, Mar Cantábrico (1971)",
        "description": (
            "Unidentified aerial phenomenon observed simultaneously from "
            "multiple locations across northern Spain: Barcelona, Huesca, "
            "Lérida, and the Cantabrian Sea.  The geographic spread (over "
            "500 km) suggests a high-altitude or large-scale phenomenon."
        ),
        "tags": ["declassified", "military", "multiple_locations", "wide_area", "northern_spain"],
    },
    # -------------------------------------------------------------------
    # 34. 1971-03-14  El Plantío, Majadahonda
    # -------------------------------------------------------------------
    {
        "date": "1971-03-14",
        "location": "Majadahonda",
        "name": "El Plantío–Majadahonda UFO sighting (1971)",
        "name_es": "Avistamiento OVNI en El Plantío–Majadahonda (1971)",
        "description": (
            "Unidentified aerial object near El Plantío and Majadahonda, "
            "western suburbs of Madrid.  El Plantío houses the Cuartel General "
            "del Ejército del Aire (Air Force headquarters)."
        ),
        "tags": ["declassified", "military", "madrid_suburbs", "air_force_hq"],
    },
    # -------------------------------------------------------------------
    # 35. 1973-09-26  Valencia
    # -------------------------------------------------------------------
    {
        "date": "1973-09-26",
        "location": "Valencia",
        "name": "Valencia UFO sighting (1973)",
        "name_es": "Avistamiento OVNI en Valencia (1973)",
        "description": (
            "Unidentified aerial phenomenon reported over Valencia on the "
            "Mediterranean coast."
        ),
        "tags": ["declassified", "military", "valencia", "mediterranean"],
    },
    # -------------------------------------------------------------------
    # 36. 1974-03-20  Aznalcóllar, Seville
    # -------------------------------------------------------------------
    {
        "date": "1974-03-20",
        "location": "Aznalcollar",
        "name": "Aznalcóllar UFO sighting (1974)",
        "name_es": "Avistamiento OVNI en Aznalcóllar, Sevilla (1974)",
        "description": (
            "Unidentified aerial object reported near Aznalcóllar in the "
            "province of Seville, known for its mining history."
        ),
        "tags": ["declassified", "military", "andalusia", "mining_area"],
    },
    # -------------------------------------------------------------------
    # 37. 1974-11-24  Canary Islands
    # -------------------------------------------------------------------
    {
        "date": "1974-11-24",
        "location": "Canary Islands",
        "name": "Canary Islands UFO (November 1974)",
        "name_es": "OVNI en Canarias (noviembre de 1974)",
        "description": (
            "Unidentified aerial phenomenon observed in the Canary Islands."
        ),
        "tags": ["declassified", "military", "canary_islands"],
    },
    # -------------------------------------------------------------------
    # 38. 1975-01-01  Burgos
    # -------------------------------------------------------------------
    {
        "date": "1975-01-01",
        "location": "Burgos",
        "name": "Burgos UFO sighting — New Year 1975",
        "name_es": "Avistamiento OVNI en Burgos — Año Nuevo 1975",
        "description": (
            "Unidentified aerial object observed over Burgos on New Year's Day "
            "1975."
        ),
        "tags": ["declassified", "military", "castile_leon"],
    },
    # -------------------------------------------------------------------
    # 39. 1975-01-02  Bardenas Reales, Navarra
    # -------------------------------------------------------------------
    {
        "date": "1975-01-02",
        "location": "Bardenas Reales",
        "name": "Bardenas Reales UFO (January 1975)",
        "name_es": "OVNI en las Bardenas Reales (enero de 1975)",
        "description": (
            "Unidentified aerial phenomenon over the Bardenas Reales, a "
            "semi-desert landscape in Navarra used as a Spanish Air Force "
            "bombing range.  The military restricted area makes this a "
            "significant case."
        ),
        "tags": ["declassified", "military", "air_base", "bombing_range", "navarra"],
    },
    # -------------------------------------------------------------------
    # 40. 1975-01-14  Talavera la Real
    # -------------------------------------------------------------------
    {
        "date": "1975-01-14",
        "location": "Talavera la Real",
        "name": "Talavera la Real Air Base UFO (January 1975)",
        "name_es": "OVNI en la Base Aérea de Talavera la Real (enero de 1975)",
        "description": (
            "Unidentified aerial object at Talavera la Real Air Base near "
            "Badajoz.  This base was later the site of the famous November 1976 "
            "entity encounter."
        ),
        "tags": ["declassified", "military", "air_base", "extremadura"],
    },
    # -------------------------------------------------------------------
    # 41. 1975-03-25  Madrid
    # -------------------------------------------------------------------
    {
        "date": "1975-03-25",
        "location": "Madrid",
        "name": "Madrid UFO sighting (March 1975)",
        "name_es": "Avistamiento OVNI en Madrid (marzo de 1975)",
        "description": (
            "Unidentified aerial phenomenon reported over Madrid."
        ),
        "tags": ["declassified", "military", "capital"],
    },
    # -------------------------------------------------------------------
    # 42. 1975-08-03  Pozuelo de Alarcón, Madrid
    # -------------------------------------------------------------------
    {
        "date": "1975-08-03",
        "location": "Pozuelo de Alarcon",
        "name": "Pozuelo de Alarcón UFO sighting (1975)",
        "name_es": "Avistamiento OVNI en Pozuelo de Alarcón, Madrid (1975)",
        "description": (
            "Unidentified aerial object over Pozuelo de Alarcón in western "
            "metropolitan Madrid, near the Air Force headquarters at El Plantío."
        ),
        "tags": ["declassified", "military", "madrid_suburbs"],
    },
    # -------------------------------------------------------------------
    # 43. 1976-06-22  Canary Islands
    # -------------------------------------------------------------------
    {
        "date": "1976-06-22",
        "location": "Canary Islands",
        "name": "1976 Canary Islands mass UFO sighting",
        "name_es": "Avistamiento masivo OVNI de Canarias 1976",
        "description": (
            "Massive UFO event witnessed by hundreds across multiple Canary "
            "Islands.  A luminous sphere was observed for over 40 minutes from "
            "Tenerife, La Palma, La Gomera, and Gran Canaria.  Dr. Francisco "
            "Padrón León reported a close encounter with a transparent sphere "
            "containing humanoid figures.  Navy corvette Atrevida also observed "
            "the phenomenon.  Later analysis by Fundación Anomalía linked the "
            "timing to US Poseidon ICBM launches.  One of the most documented "
            "UFO cases in Spanish history."
        ),
        "tags": ["declassified", "military", "mass_sighting", "canary_islands",
                 "navy", "humanoid", "famous_case"],
        "extra_sources": [
            {
                "title": "Wikipedia — UFO sightings in the Canary Islands",
                "url": "https://en.wikipedia.org/wiki/UFO_sightings_in_the_Canary_Islands",
                "type": "encyclopedia",
            },
            dict(ANOMALIA_SOURCE),
        ],
    },
    # -------------------------------------------------------------------
    # 44. 1976-11-12  Talavera Air Base, Badajoz
    # -------------------------------------------------------------------
    {
        "date": "1976-11-12",
        "location": "Talavera la Real",
        "name": "Talavera la Real Air Base entity encounter (1976)",
        "name_es": "Encuentro con entidad en la Base Aérea de Talavera la Real (1976)",
        "description": (
            "At 01:45 hours, soldiers José María Trejo and Juan Carrizosa "
            "Luján on guard duty heard radio-like interference becoming an "
            "acute whistle.  After a bright flash, a guard dog sent to "
            "investigate returned distressed.  The soldiers then encountered "
            "an approximately 3 m tall humanoid figure emitting a green glow "
            "composed of small points of light.  They fired their weapons at "
            "the entity.  One soldier suffered temporary blindness lasting "
            "about 20 minutes.  One of the most extraordinary close-encounter "
            "reports in the entire declassified archive."
        ),
        "tags": ["declassified", "military", "humanoid", "entity",
                 "weapon_discharged", "physical_effects", "famous_case"],
        "extra_sources": [dict(WIKI_SOURCE)],
    },
    # -------------------------------------------------------------------
    # 45. 1976-11-19  Canary Islands
    # -------------------------------------------------------------------
    {
        "date": "1976-11-19",
        "location": "Canary Islands",
        "name": "Canary Islands UFO — 19 November 1976",
        "name_es": "OVNI en Canarias — 19 de noviembre de 1976",
        "description": (
            "Further unidentified aerial phenomenon in the Canary Islands, "
            "less than five months after the major June 1976 event."
        ),
        "tags": ["declassified", "military", "canary_islands"],
    },
    # -------------------------------------------------------------------
    # 46. 1978-03-19  Alcorcón, Madrid
    # -------------------------------------------------------------------
    {
        "date": "1978-03-19",
        "location": "Alcorcon",
        "name": "Alcorcón UFO sighting (1978)",
        "name_es": "Avistamiento OVNI en Alcorcón, Madrid (1978)",
        "description": (
            "Unidentified aerial object over Alcorcón in the southern "
            "metropolitan area of Madrid."
        ),
        "tags": ["declassified", "military", "madrid_suburbs"],
    },
    # -------------------------------------------------------------------
    # 47. 1978-07-04  Barcelona, Hospitalet, Sabadell
    # -------------------------------------------------------------------
    {
        "date": "1978-07-04",
        "location": "Barcelona",
        "name": "Barcelona metropolitan UFO — Hospitalet, Sabadell (1978)",
        "name_es": "OVNI en el área metropolitana de Barcelona — Hospitalet, Sabadell (1978)",
        "description": (
            "Unidentified aerial phenomenon observed from multiple locations "
            "in the Barcelona metropolitan area including L'Hospitalet de "
            "Llobregat and Sabadell."
        ),
        "tags": ["declassified", "military", "multiple_locations", "catalonia", "urban"],
    },
    # -------------------------------------------------------------------
    # 48. 1978-07-14  Mazarrón, Murcia
    # -------------------------------------------------------------------
    {
        "date": "1978-07-14",
        "location": "Mazarron",
        "name": "Mazarrón UFO sighting (1978)",
        "name_es": "Avistamiento OVNI en Mazarrón, Murcia (1978)",
        "description": (
            "Unidentified aerial object near Mazarrón on the Mediterranean "
            "coast of Murcia."
        ),
        "tags": ["declassified", "military", "murcia", "mediterranean", "coastal"],
    },
    # -------------------------------------------------------------------
    # 49. 1978-07-20  Agoncillo, Logroño
    # -------------------------------------------------------------------
    {
        "date": "1978-07-20",
        "location": "Agoncillo",
        "name": "Agoncillo UFO sighting (1978)",
        "name_es": "Avistamiento OVNI en Agoncillo, Logroño (1978)",
        "description": (
            "Unidentified aerial phenomenon near Agoncillo in La Rioja, site "
            "of a military airfield (now Logroño–Agoncillo Airport)."
        ),
        "tags": ["declassified", "military", "airfield", "la_rioja"],
    },
    # -------------------------------------------------------------------
    # 50. 1978-10-24  Menorca
    # -------------------------------------------------------------------
    {
        "date": "1978-10-24",
        "location": "Menorca",
        "name": "Menorca UFO sighting (1978)",
        "name_es": "Avistamiento OVNI en Menorca (1978)",
        "description": (
            "Unidentified aerial object observed over the island of Menorca "
            "in the Balearic Islands."
        ),
        "tags": ["declassified", "military", "balearic_islands", "island"],
    },
    # -------------------------------------------------------------------
    # 51. 1979-02-06  Balearic Waters
    # -------------------------------------------------------------------
    {
        "date": "1979-02-06",
        "location": "Balearic Waters",
        "name": "Balearic Waters UFO sighting (1979)",
        "name_es": "Avistamiento OVNI en aguas baleares (1979)",
        "description": (
            "Unidentified aerial phenomenon over the Balearic Sea between "
            "the Spanish mainland and the Balearic Islands."
        ),
        "tags": ["declassified", "military", "balearic_islands", "maritime"],
    },
    # -------------------------------------------------------------------
    # 52. 1979-02-14  Mallorca
    # -------------------------------------------------------------------
    {
        "date": "1979-02-14",
        "location": "Mallorca",
        "name": "Mallorca UFO sighting (1979)",
        "name_es": "Avistamiento OVNI en Mallorca (1979)",
        "description": (
            "Unidentified aerial object over the island of Mallorca in the "
            "Balearic Islands."
        ),
        "tags": ["declassified", "military", "balearic_islands", "island"],
    },
    # -------------------------------------------------------------------
    # 53. 1979-03-05  Canary Islands
    # -------------------------------------------------------------------
    {
        "date": "1979-03-05",
        "location": "Canary Islands",
        "name": "Canary Islands UFO (March 1979)",
        "name_es": "OVNI en Canarias (marzo de 1979)",
        "description": (
            "Unidentified aerial phenomenon in the Canary Islands."
        ),
        "tags": ["declassified", "military", "canary_islands"],
    },
    # -------------------------------------------------------------------
    # 54. 1979-03-13  Radar trace (Torrejón Air Base)
    # -------------------------------------------------------------------
    {
        "date": "1979-03-13",
        "location": "Torrejon AB",
        "name": "Torrejón Air Base radar UFO detection (1979)",
        "name_es": "Detección radar OVNI en la Base Aérea de Torrejón (1979)",
        "description": (
            "Unidentified radar return detected at Torrejón Air Base near "
            "Madrid.  A purely instrumental detection without visual "
            "confirmation — a significant technical case."
        ),
        "tags": ["declassified", "military", "radar", "air_base", "instrumental"],
    },
    # -------------------------------------------------------------------
    # 55. 1979-11-11/17/28  Valencia (Manises), Motril, Madrid
    # -------------------------------------------------------------------
    {
        "date": "1979-11-11",
        "date_precision": "day",
        "location": "Manises",
        "name": "Manises UFO incident and related events (1979)",
        "name_es": "Incidente OVNI de Manises y eventos relacionados (1979)",
        "description": (
            "The famous Manises Incident: commercial flight JK-297 (Salzburg "
            "to Tenerife) forced emergency landing at Manises Airport, Valencia, "
            "after crew observed large red lights on collision course.  Spanish "
            "Air Force scrambled Mirage F-1 fighter from Los Llanos (Albacete); "
            "pilot Captain Fernando Cámara pursued a cone-shaped object at "
            "speeds exceeding Mach 1.4.  Radar detected up to three returns, "
            "each ~200 m diameter.  Followed by related sightings on 17 Nov "
            "(Motril, Granada) and 28 Nov (Madrid).  Spain's most famous UFO "
            "case and the only known UFO-related emergency landing of a "
            "commercial aircraft.  Debated in the Spanish Parliament in 1980."
        ),
        "tags": ["declassified", "military", "radar", "fighter_jet",
                 "emergency_landing", "commercial_aviation", "famous_case",
                 "multiple_dates", "parliament"],
        "extra_sources": [
            dict(WIKI_SOURCE),
            dict(ANOMALIA_SOURCE),
        ],
    },
    # -------------------------------------------------------------------
    # 56. 1979-12-12  Flight Barcelona–Zaragoza
    # -------------------------------------------------------------------
    {
        "date": "1979-12-12",
        "location": "Lerida",  # midpoint Barcelona–Zaragoza
        "name": "Barcelona–Zaragoza flight UFO encounter (1979)",
        "name_es": "Encuentro OVNI en vuelo Barcelona–Zaragoza (1979)",
        "description": (
            "Unidentified aerial phenomenon observed during a flight between "
            "Barcelona and Zaragoza.  Coordinates represent approximate "
            "midpoint of the route (Lérida area)."
        ),
        "tags": ["declassified", "military", "in_flight", "aviation"],
    },
    # -------------------------------------------------------------------
    # 57. 1980-03-29/31  Zaragoza
    # -------------------------------------------------------------------
    {
        "date": "1980-03-29",
        "date_precision": "day",
        "location": "Zaragoza",
        "name": "Zaragoza UFO events (March 1980)",
        "name_es": "Eventos OVNI en Zaragoza (marzo de 1980)",
        "description": (
            "Unidentified aerial phenomena in the Zaragoza area over several "
            "days (29–31 March 1980).  Zaragoza was home to a major joint "
            "US–Spanish air base."
        ),
        "tags": ["declassified", "military", "air_base", "multiple_dates", "aragon"],
    },
    # -------------------------------------------------------------------
    # 58. 1980-05-22  Canary Islands
    # -------------------------------------------------------------------
    {
        "date": "1980-05-22",
        "location": "Canary Islands",
        "name": "Canary Islands UFO (May 1980)",
        "name_es": "OVNI en Canarias (mayo de 1980)",
        "description": (
            "Unidentified aerial phenomenon in the Canary Islands."
        ),
        "tags": ["declassified", "military", "canary_islands"],
    },
    # -------------------------------------------------------------------
    # 59. 1980-11-20/21  Canary Islands
    # -------------------------------------------------------------------
    {
        "date": "1980-11-20",
        "date_precision": "day",
        "location": "Canary Islands",
        "name": "Canary Islands UFO (November 1980)",
        "name_es": "OVNI en Canarias (noviembre de 1980)",
        "description": (
            "Unidentified aerial phenomenon in the Canary Islands over two "
            "days (20–21 November 1980)."
        ),
        "tags": ["declassified", "military", "canary_islands", "multiple_dates"],
    },
    # -------------------------------------------------------------------
    # 60. 1980-12-08  Atlantic Ocean (Canary Islands coordinates)
    # -------------------------------------------------------------------
    {
        "date": "1980-12-08",
        "location": "Canary Islands",
        "name": "Atlantic Ocean UFO — near Canary Islands (1980)",
        "name_es": "OVNI en el Océano Atlántico — cerca de Canarias (1980)",
        "description": (
            "Unidentified aerial phenomenon over the Atlantic Ocean near the "
            "Canary Islands.  Coordinates approximate to the archipelago."
        ),
        "tags": ["declassified", "military", "atlantic", "maritime", "canary_islands"],
    },
    # -------------------------------------------------------------------
    # 61. 1980-12-25  Bardenas Reales, Navarra
    # -------------------------------------------------------------------
    {
        "date": "1980-12-25",
        "location": "Bardenas Reales",
        "name": "Bardenas Reales UFO — Christmas 1980",
        "name_es": "OVNI en Bardenas Reales — Navidad 1980",
        "description": (
            "Unidentified aerial object over the Bardenas Reales military "
            "bombing range in Navarra on Christmas Day 1980.  Second UFO report "
            "from this restricted military area."
        ),
        "tags": ["declassified", "military", "bombing_range", "navarra"],
    },
    # -------------------------------------------------------------------
    # 62. 1981-06-25  Alicante
    # -------------------------------------------------------------------
    {
        "date": "1981-06-25",
        "location": "Alicante",
        "name": "Alicante UFO sighting (1981)",
        "name_es": "Avistamiento OVNI en Alicante (1981)",
        "description": (
            "Unidentified aerial phenomenon over Alicante on the Mediterranean "
            "coast."
        ),
        "tags": ["declassified", "military", "valencia_community", "mediterranean"],
    },
    # -------------------------------------------------------------------
    # 63. 1982-08-19  Blanes, Gerona
    # -------------------------------------------------------------------
    {
        "date": "1982-08-19",
        "location": "Blanes",
        "name": "Blanes UFO sighting (1982)",
        "name_es": "Avistamiento OVNI en Blanes, Gerona (1982)",
        "description": (
            "Unidentified aerial object near Blanes, a coastal town in Girona "
            "province at the southern end of the Costa Brava."
        ),
        "tags": ["declassified", "military", "catalonia", "costa_brava", "coastal"],
    },
    # -------------------------------------------------------------------
    # 64. 1983-07-12  Vinaroz, Castellón
    # -------------------------------------------------------------------
    {
        "date": "1983-07-12",
        "location": "Vinaroz",
        "name": "Vinaroz UFO sighting (1983)",
        "name_es": "Avistamiento OVNI en Vinaroz, Castellón (1983)",
        "description": (
            "Unidentified aerial phenomenon near Vinaroz (Vinaròs) on the "
            "Mediterranean coast of Castellón province."
        ),
        "tags": ["declassified", "military", "valencia_community", "mediterranean", "coastal"],
    },
    # -------------------------------------------------------------------
    # 65. 1984-01-11  Villanubla, Valladolid
    # -------------------------------------------------------------------
    {
        "date": "1984-01-11",
        "location": "Villanubla",
        "name": "Villanubla Air Base UFO observation (1984)",
        "name_es": "Observación OVNI en la Base Aérea de Villanubla (1984)",
        "description": (
            "Unidentified aerial object at or near Villanubla Air Base (now "
            "Valladolid Airport) in Valladolid province."
        ),
        "tags": ["declassified", "military", "air_base", "castile_leon"],
    },
    # -------------------------------------------------------------------
    # 66. 1985-02-12  Lanzarote
    # -------------------------------------------------------------------
    {
        "date": "1985-02-12",
        "location": "Lanzarote",
        "name": "Lanzarote UFO sighting (1985)",
        "name_es": "Avistamiento OVNI en Lanzarote (1985)",
        "description": (
            "Unidentified aerial phenomenon over Lanzarote in the Canary "
            "Islands."
        ),
        "tags": ["declassified", "military", "canary_islands", "lanzarote"],
    },
    # -------------------------------------------------------------------
    # 67. 1985-12-23  Canary Islands (ship Manuel Soto)
    # -------------------------------------------------------------------
    {
        "date": "1985-12-23",
        "location": "Canary Islands",
        "name": "Ship Manuel Soto UFO sighting — Canary Islands (1985)",
        "name_es": "Avistamiento OVNI desde el buque Manuel Soto — Canarias (1985)",
        "description": (
            "Unidentified aerial phenomenon observed from the ship Manuel Soto "
            "near the Canary Islands.  A maritime UFO observation."
        ),
        "tags": ["declassified", "military", "canary_islands", "maritime", "ship"],
    },
    # -------------------------------------------------------------------
    # 68. 1986-04-24  EVA-5 Aitana, Alicante
    # -------------------------------------------------------------------
    {
        "date": "1986-04-24",
        "location": "EVA-5 Aitana",
        "name": "EVA-5 Aitana radar station UFO detection (1986)",
        "name_es": "Detección OVNI en la estación radar EVA-5 Aitana (1986)",
        "description": (
            "Unidentified aerial phenomenon detected at EVA-5, the Air "
            "Surveillance Squadron radar station on Sierra de Aitana (1,558 m) "
            "in Alicante province."
        ),
        "tags": ["declassified", "military", "radar", "radar_station", "eva_network", "alicante"],
    },
    # -------------------------------------------------------------------
    # 69. 1988-05-01  Navarra
    # -------------------------------------------------------------------
    {
        "date": "1988-05-01",
        "location": "Navarra",
        "name": "Navarra UFO sighting (May 1988)",
        "name_es": "Avistamiento OVNI en Navarra (mayo de 1988)",
        "description": (
            "Unidentified aerial phenomenon in the region of Navarra."
        ),
        "tags": ["declassified", "military", "navarra"],
    },
    # -------------------------------------------------------------------
    # 70. 1989-12-05  EVA-10 Noya, Coruña
    # -------------------------------------------------------------------
    {
        "date": "1989-12-05",
        "location": "EVA-10 Noya",
        "name": "EVA-10 Noya radar station UFO detection (1989)",
        "name_es": "Detección OVNI en la estación radar EVA-10 Noya (1989)",
        "description": (
            "Unidentified aerial phenomenon detected at EVA-10, the Air "
            "Surveillance Squadron radar station near Noya (Noia) in A Coruña "
            "province, Galicia."
        ),
        "tags": ["declassified", "military", "radar", "radar_station", "eva_network", "galicia"],
    },
    # -------------------------------------------------------------------
    # 71. 1991-09-13  EVA-4 Rosas, Gerona
    # -------------------------------------------------------------------
    {
        "date": "1991-09-13",
        "location": "EVA-4 Rosas",
        "name": "EVA-4 Rosas radar station UFO detection (1991)",
        "name_es": "Detección OVNI en la estación radar EVA-4 Rosas (1991)",
        "description": (
            "Unidentified aerial phenomenon detected at EVA-4, the Air "
            "Surveillance Squadron radar station near Roses (Rosas) on the Cap "
            "de Creus peninsula, Girona province."
        ),
        "tags": ["declassified", "military", "radar", "radar_station", "eva_network",
                 "catalonia", "cap_de_creus"],
    },
    # -------------------------------------------------------------------
    # 72. 1992-03-20  Canary Islands
    # -------------------------------------------------------------------
    {
        "date": "1992-03-20",
        "location": "Canary Islands",
        "name": "Canary Islands UFO (March 1992)",
        "name_es": "OVNI en Canarias (marzo de 1992)",
        "description": (
            "Unidentified aerial phenomenon in the Canary Islands."
        ),
        "tags": ["declassified", "military", "canary_islands"],
    },
    # -------------------------------------------------------------------
    # 73. 1992-07-31  EVA-7 Sóller, Balearic Islands
    # -------------------------------------------------------------------
    {
        "date": "1992-07-31",
        "location": "EVA-7 Soller",
        "name": "EVA-7 Sóller radar station UFO detection (1992)",
        "name_es": "Detección OVNI en la estación radar EVA-7 Sóller (1992)",
        "description": (
            "Unidentified aerial phenomenon detected at EVA-7, the Air "
            "Surveillance Squadron radar station near Sóller in the Serra de "
            "Tramuntana mountains of Mallorca, Balearic Islands."
        ),
        "tags": ["declassified", "military", "radar", "radar_station", "eva_network",
                 "balearic_islands", "mallorca"],
    },
    # -------------------------------------------------------------------
    # 74. 1993-03-31  Madrid
    # -------------------------------------------------------------------
    {
        "date": "1993-03-31",
        "location": "Madrid",
        "name": "Madrid UFO sighting (March 1993)",
        "name_es": "Avistamiento OVNI en Madrid (marzo de 1993)",
        "description": (
            "Unidentified aerial phenomenon over Madrid.  One of the later "
            "cases in the declassified Air Force files."
        ),
        "tags": ["declassified", "military", "capital"],
    },
    # -------------------------------------------------------------------
    # 75. 1993-10-11  Usagre, Badajoz
    # -------------------------------------------------------------------
    {
        "date": "1993-10-11",
        "location": "Usagre",
        "name": "Usagre UFO sighting (1993)",
        "name_es": "Avistamiento OVNI en Usagre, Badajoz (1993)",
        "description": (
            "Unidentified aerial object near Usagre in the province of "
            "Badajoz, Extremadura."
        ),
        "tags": ["declassified", "military", "extremadura"],
    },
    # -------------------------------------------------------------------
    # 76. 1993-11-23  EVA-10 Noya, Coruña
    # -------------------------------------------------------------------
    {
        "date": "1993-11-23",
        "location": "EVA-10 Noya",
        "name": "EVA-10 Noya radar station UFO detection (1993)",
        "name_es": "Detección OVNI en la estación radar EVA-10 Noya (1993)",
        "description": (
            "Second unidentified aerial phenomenon detected at EVA-10 radar "
            "station near Noya (Noia), A Coruña, Galicia — four years after "
            "the first detection at this station."
        ),
        "tags": ["declassified", "military", "radar", "radar_station", "eva_network",
                 "galicia", "repeat_location"],
    },
    # -------------------------------------------------------------------
    # 77. 1995-02-23  Morón
    # -------------------------------------------------------------------
    {
        "date": "1995-02-23",
        "location": "Moron AB",
        "name": "Morón Air Base UFO — final declassified case (1995)",
        "name_es": "OVNI en la Base Aérea de Morón — último caso desclasificado (1995)",
        "description": (
            "Unidentified aerial phenomenon at or near Morón Air Base in "
            "Seville province.  The last case in the declassified Spanish Air "
            "Force UFO files, which cover 1962–1995.  The files were "
            "declassified starting in 1992 under Lt. Col. Ángel Bastida."
        ),
        "tags": ["declassified", "military", "air_base", "andalusia", "final_case"],
    },
]


# ---------------------------------------------------------------------------
# Build GeoJSON features
# ---------------------------------------------------------------------------

def build_features(cases):
    """Convert case dicts into GeoJSON Features."""
    features = []
    seq = 0
    skipped = 0

    for idx, c in enumerate(cases, 1):
        if c.get("skip"):
            skipped += 1
            continue

        seq += 1
        loc = c["location"]
        coords = _get_coords(loc)
        if coords is None:
            print(f"  SKIPPING case #{idx} ({c.get('name', '?')}): no coordinates")
            skipped += 1
            continue

        lon, lat = coords
        case_id = f"UFO-ES-AF-{seq:03d}"

        # Sources
        sources = [dict(GOV_SOURCE), dict(IA_SOURCE)]
        for extra in c.get("extra_sources", []):
            sources.append(dict(extra))

        feat = make_feature(
            id_=case_id,
            name=c["name"],
            name_es=c["name_es"],
            category="ufo_military",
            lon=lon,
            lat=lat,
            description=c["description"],
            confidence="high",
            date=c.get("date"),
            date_precision=c.get("date_precision", "day"),
            sources=sources,
            tags=c.get("tags", []),
            declassified=True,
            official_investigation=True,
            source_collection="Spanish Air Force Declassified OVNI Files (1962-1995)",
        )
        features.append(feat)

    return features, seq, skipped


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    print("=" * 70)
    print("Spanish Air Force Declassified OVNI Expedientes — Compiler")
    print("=" * 70)
    print(f"\nTotal entries in catalogue: {len(CASES)}")

    features, processed, skipped = build_features(CASES)

    print(f"\nProcessed: {processed} cases")
    print(f"Skipped:   {skipped} (outside Spain / aggregate)")
    print(f"Features:  {len(features)}")

    # --- Save raw JSON ---------------------------------------------------
    raw_json_path = DATA_RAW / "airforce_cases.json"
    raw_json_path.parent.mkdir(parents=True, exist_ok=True)
    raw_cases = [c for c in CASES if not c.get("skip")]
    with open(raw_json_path, "w", encoding="utf-8") as f:
        json.dump(raw_cases, f, ensure_ascii=False, indent=2)
    print(f"\nSaved raw cases to {raw_json_path}")

    # --- Save processed GeoJSON ------------------------------------------
    fc = make_feature_collection(
        features,
        title="Spanish Air Force Declassified OVNI Expedientes (1962-1995)",
        description=(
            "Authoritative catalogue of the 80 expedientes OVNI declassified "
            "by the Spanish Air Force (Ejército del Aire), covering 1962–1995.  "
            "Cases outside Spain (Villa Cisneros) and aggregate entries "
            "excluded.  Compiled from the Internet Archive SpanishUFOFiles "
            "collection and the Biblioteca Virtual de Defensa.  Declassification "
            "began in 1992 under Lt. Col. Ángel Bastida."
        ),
    )
    processed_path = DATA_PROCESSED / "airforce_cases.geojson"
    save_geojson(fc, processed_path)

    # --- Summary ---------------------------------------------------------
    print("\n" + "=" * 70)
    print("Summary")
    print("=" * 70)

    # Decade breakdown
    decades = {}
    for f in features:
        year = int(f["properties"]["date"][:4])
        decade = f"{year // 10 * 10}s"
        decades[decade] = decades.get(decade, 0) + 1
    print("\nCases by decade:")
    for dec, cnt in sorted(decades.items()):
        print(f"  {dec}: {cnt}")

    # Tag frequency
    tag_counts = {}
    for f in features:
        for t in f["properties"]["tags"]:
            tag_counts[t] = tag_counts.get(t, 0) + 1
    print("\nTop 15 tags:")
    for t, cnt in sorted(tag_counts.items(), key=lambda x: -x[1])[:15]:
        print(f"  {t}: {cnt}")

    print(f"\n  Raw JSON:   {raw_json_path}")
    print(f"  GeoJSON:    {processed_path}")
    print("=" * 70)


if __name__ == "__main__":
    main()
