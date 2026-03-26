#!/usr/bin/env python3
"""
Compile comprehensive geological features of Spain into GeoJSON.

Covers TODO tasks 4.1-4.6:
  - Aquifers
  - Thermal springs
  - Volcanic zones
  - Crystal/mineral sites
  - Fault lines (LineString geometry)
  - Magnetic anomalies
  - Cave systems

All coordinates are hardcoded (no geocoder used).
Target: >= 100 unique features.
"""

import sys
import json
from pathlib import Path

# Allow importing from project root
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from scripts.utils import make_feature, make_feature_collection, save_geojson, DATA_RAW, DATA_PROCESSED


# ---------------------------------------------------------------------------
# Helper for LineString features (fault lines)
# ---------------------------------------------------------------------------

def make_line_feature(id_, name, name_es, category, coordinates, description,
                      confidence="medium", date=None, date_precision=None,
                      sources=None, tags=None, **extra):
    """Create a GeoJSON Feature with LineString geometry.

    Parameters
    ----------
    coordinates : list of [lon, lat] pairs
        e.g. [[-2.1, 36.8], [-1.8, 36.9]]
    """
    props = {
        "id": id_,
        "name": name,
        "name_es": name_es or name,
        "category": category,
        "description": description,
        "confidence": confidence,
        "sources": sources or [],
        "tags": tags or [],
    }
    if date:
        props["date"] = date
    if date_precision:
        props["date_precision"] = date_precision
    props.update(extra)
    return {
        "type": "Feature",
        "geometry": {"type": "LineString", "coordinates": coordinates},
        "properties": props,
    }


# ---------------------------------------------------------------------------
# Counter for generating sequential IDs
# ---------------------------------------------------------------------------
_id_counter = 0


def next_id():
    global _id_counter
    _id_counter += 1
    return f"GEO-ES-{_id_counter:03d}"


# ===================================================================
# 1. AQUIFERS
# ===================================================================
AQUIFERS = [
    {
        "name": "Aquifer of La Mancha",
        "name_es": "Acuífero de La Mancha",
        "lat": 39.00, "lon": -3.00,
        "description": "Largest aquifer in Spain covering approximately 5,500 km² across Ciudad Real and Albacete provinces. Part of the Upper Guadiana basin.",
        "confidence": "high",
        "tags": ["aquifer", "la-mancha", "guadiana", "major-aquifer"],
        "sources": [{"title": "IGME Hydrogeological Atlas", "url": "https://www.igme.es/Hidrogeologia/", "type": "institutional"}],
    },
    {
        "name": "Guadalquivir Aquifer",
        "name_es": "Acuífero del Guadalquivir",
        "lat": 37.80, "lon": -4.50,
        "description": "Major alluvial aquifer of the Guadalquivir river basin in Andalusia, one of the most productive in southern Spain.",
        "confidence": "high",
        "tags": ["aquifer", "guadalquivir", "andalusia"],
        "sources": [{"title": "IGME Hydrogeological Atlas", "url": "https://www.igme.es/Hidrogeologia/", "type": "institutional"}],
    },
    {
        "name": "Duero Basin Aquifer",
        "name_es": "Acuífero del Duero",
        "lat": 41.60, "lon": -4.00,
        "description": "Large aquifer system in the Duero river basin, Castilla y León. Supplies irrigation and drinking water to the meseta.",
        "confidence": "high",
        "tags": ["aquifer", "duero", "castilla-leon"],
        "sources": [{"title": "IGME Hydrogeological Atlas", "url": "https://www.igme.es/Hidrogeologia/", "type": "institutional"}],
    },
    {
        "name": "Ebro Basin Aquifer",
        "name_es": "Acuífero del Ebro",
        "lat": 41.80, "lon": -0.50,
        "description": "Alluvial aquifer of the Ebro Depression, northeast Spain. Critical for agriculture in Aragón.",
        "confidence": "high",
        "tags": ["aquifer", "ebro", "aragon"],
        "sources": [{"title": "IGME Hydrogeological Atlas", "url": "https://www.igme.es/Hidrogeologia/", "type": "institutional"}],
    },
    {
        "name": "Vega de Granada Aquifer",
        "name_es": "Acuífero de la Vega de Granada",
        "lat": 37.18, "lon": -3.60,
        "description": "Alluvial aquifer in the fertile plain of Granada, fed by Sierra Nevada snowmelt. Vital for local agriculture.",
        "confidence": "high",
        "tags": ["aquifer", "granada", "sierra-nevada"],
        "sources": [{"title": "IGME Hydrogeological Atlas", "url": "https://www.igme.es/Hidrogeologia/", "type": "institutional"}],
    },
    {
        "name": "Llanos de Albacete Aquifer",
        "name_es": "Acuífero de los Llanos de Albacete",
        "lat": 38.98, "lon": -1.86,
        "description": "Aquifer of the Albacete plains, important for irrigation in the eastern Meseta.",
        "confidence": "medium",
        "tags": ["aquifer", "albacete", "meseta"],
        "sources": [{"title": "IGME Hydrogeological Atlas", "url": "https://www.igme.es/Hidrogeologia/", "type": "institutional"}],
    },
    {
        "name": "Almería Coastal Aquifer",
        "name_es": "Acuífero costero de Almería",
        "lat": 36.85, "lon": -2.35,
        "description": "Coastal aquifer system in Almería province, subject to overexploitation and seawater intrusion due to intensive greenhouse agriculture.",
        "confidence": "medium",
        "tags": ["aquifer", "almeria", "coastal", "overexploitation"],
        "sources": [{"title": "IGME Hydrogeological Atlas", "url": "https://www.igme.es/Hidrogeologia/", "type": "institutional"}],
    },
    {
        "name": "Campo de Cartagena Aquifer",
        "name_es": "Acuífero del Campo de Cartagena",
        "lat": 37.65, "lon": -1.00,
        "description": "Multilayer aquifer system in the Campo de Cartagena, Murcia. Connected to the Mar Menor environmental issues.",
        "confidence": "medium",
        "tags": ["aquifer", "cartagena", "murcia", "mar-menor"],
        "sources": [{"title": "IGME Hydrogeological Atlas", "url": "https://www.igme.es/Hidrogeologia/", "type": "institutional"}],
    },
    {
        "name": "Campo de Montiel Aquifer",
        "name_es": "Acuífero del Campo de Montiel",
        "lat": 38.70, "lon": -2.80,
        "description": "Karstic aquifer in the Campo de Montiel, Ciudad Real. Feeds headwaters of the Guadiana river.",
        "confidence": "medium",
        "tags": ["aquifer", "ciudad-real", "karstic", "guadiana"],
        "sources": [{"title": "IGME Hydrogeological Atlas", "url": "https://www.igme.es/Hidrogeologia/", "type": "institutional"}],
    },
    {
        "name": "Valencia Plain Aquifer",
        "name_es": "Acuífero de Valencia (Plana de Valencia)",
        "lat": 39.50, "lon": -0.40,
        "description": "Major coastal aquifer underlying the Valencia plain (Plana de Valencia). Supports the huerta irrigation system.",
        "confidence": "medium",
        "tags": ["aquifer", "valencia", "coastal", "huerta"],
        "sources": [{"title": "IGME Hydrogeological Atlas", "url": "https://www.igme.es/Hidrogeologia/", "type": "institutional"}],
    },
    {
        "name": "Maestrazgo Aquifer",
        "name_es": "Acuífero del Maestrazgo",
        "lat": 40.40, "lon": -0.15,
        "description": "Large karstic aquifer in the Maestrazgo region of Castellón. Important water source for the eastern interior.",
        "confidence": "medium",
        "tags": ["aquifer", "castellon", "karstic", "maestrazgo"],
        "sources": [{"title": "IGME Hydrogeological Atlas", "url": "https://www.igme.es/Hidrogeologia/", "type": "institutional"}],
    },
    {
        "name": "Sierra de Gádor Aquifer",
        "name_es": "Acuífero de Sierra de Gádor",
        "lat": 36.90, "lon": -2.75,
        "description": "Karstic aquifer in Sierra de Gádor, Almería. Critical water supply for the intensive agriculture of the Campo de Dalías.",
        "confidence": "medium",
        "tags": ["aquifer", "almeria", "karstic", "sierra-gador"],
        "sources": [{"title": "IGME Hydrogeological Atlas", "url": "https://www.igme.es/Hidrogeologia/", "type": "institutional"}],
    },
]

# ===================================================================
# 2. THERMAL SPRINGS
# ===================================================================
THERMAL_SPRINGS = [
    {
        "name": "Alhama de Aragón Hot Springs",
        "name_es": "Termas de Alhama de Aragón",
        "lat": 41.30, "lon": -1.88,
        "description": "Thermal complex featuring a unique hot lake (Lago Termal) at 34°C. One of the few places in Europe where you can bathe in a naturally heated lake.",
        "confidence": "high",
        "tags": ["thermal-spring", "zaragoza", "hot-lake", "balneario", "roman-origin"],
        "sources": [{"title": "Balneario de Alhama de Aragón", "url": "https://www.balnearioalhamadearagon.com", "type": "official"}],
    },
    {
        "name": "Alhama de Granada Hot Springs",
        "name_es": "Termas de Alhama de Granada",
        "lat": 37.01, "lon": -3.99,
        "description": "Thermal baths of Roman origin in Alhama de Granada. The Arabic name 'al-hamma' means 'hot spring'. Used since at least the 1st century AD.",
        "confidence": "high",
        "tags": ["thermal-spring", "granada", "roman-origin", "arabic-name"],
        "sources": [{"title": "IGME Thermal Springs Database", "url": "https://www.igme.es", "type": "institutional"}],
    },
    {
        "name": "Archena Thermal Baths",
        "name_es": "Balneario de Archena",
        "lat": 38.12, "lon": -1.30,
        "description": "Roman-era thermal baths at 52°C in Archena, Murcia. Continuously used for over 2000 years. Sulfurous and chloride-sodium waters.",
        "confidence": "high",
        "tags": ["thermal-spring", "murcia", "roman-origin", "sulfurous", "52C"],
        "sources": [{"title": "Balneario de Archena", "url": "https://www.balneariodearchena.com", "type": "official"}],
    },
    {
        "name": "Arnedillo Hot Springs",
        "name_es": "Termas de Arnedillo",
        "lat": 42.21, "lon": -2.23,
        "description": "Sulfurous hot springs at 52°C in the Cidacos valley, La Rioja. Known for vulture colonies nesting above the thermal area.",
        "confidence": "high",
        "tags": ["thermal-spring", "la-rioja", "sulfurous", "52C"],
        "sources": [{"title": "IGME Thermal Springs Database", "url": "https://www.igme.es", "type": "institutional"}],
    },
    {
        "name": "Caldes de Montbui Hot Springs",
        "name_es": "Termas de Caldes de Montbui",
        "lat": 41.63, "lon": 2.17,
        "description": "Hottest thermal spring in the Iberian Peninsula at 74°C. Roman thermae (Aquae Calidae) with remains still visible. Continuous use since antiquity.",
        "confidence": "high",
        "tags": ["thermal-spring", "barcelona", "roman-origin", "hottest-iberia", "74C"],
        "sources": [{"title": "Museu Thermalia", "url": "https://www.caldesdemontbui.cat", "type": "institutional"}],
    },
    {
        "name": "Caldes de Malavella Hot Springs",
        "name_es": "Termas de Caldes de Malavella",
        "lat": 41.84, "lon": 2.80,
        "description": "Roman baths known as Aquae Calidae in Girona. Source of the famous Vichy Catalán mineral water. Water emerges at 60°C.",
        "confidence": "high",
        "tags": ["thermal-spring", "girona", "roman-origin", "vichy-catalan", "60C"],
        "sources": [{"title": "IGME Thermal Springs Database", "url": "https://www.igme.es", "type": "institutional"}],
    },
    {
        "name": "Caldas de Reis Hot Springs",
        "name_es": "Termas de Caldas de Reis",
        "lat": 42.60, "lon": -8.64,
        "description": "Thermal springs in Pontevedra, Galicia, on the Portuguese Way of Saint James. Documented since Roman times.",
        "confidence": "high",
        "tags": ["thermal-spring", "pontevedra", "galicia", "camino-santiago"],
        "sources": [{"title": "IGME Thermal Springs Database", "url": "https://www.igme.es", "type": "institutional"}],
    },
    {
        "name": "Baños de Montemayor Hot Springs",
        "name_es": "Termas de Baños de Montemayor",
        "lat": 40.33, "lon": -5.88,
        "description": "Roman-era thermal baths on the Vía de la Plata (Silver Way), Cáceres. Well-preserved Roman gallery. Waters at 42°C.",
        "confidence": "high",
        "tags": ["thermal-spring", "caceres", "roman-origin", "via-plata", "42C"],
        "sources": [{"title": "Balneario de Baños de Montemayor", "url": "https://www.balneariobanosdemontemayor.com", "type": "official"}],
    },
    {
        "name": "Panticosa Hot Springs",
        "name_es": "Balneario de Panticosa",
        "lat": 42.76, "lon": -0.24,
        "description": "Pyrenean hot springs at 1,636m altitude in the Tena Valley, Huesca. Multiple springs with varying mineral compositions.",
        "confidence": "high",
        "tags": ["thermal-spring", "huesca", "pyrenees", "high-altitude"],
        "sources": [{"title": "Balneario de Panticosa", "url": "https://www.panticosa.com", "type": "official"}],
    },
    {
        "name": "Fitero Thermal Baths",
        "name_es": "Balneario de Fitero",
        "lat": 42.05, "lon": -1.86,
        "description": "Thermal springs of Roman origin in Fitero, Navarra. Two balnearios: Baños Nuevos and Baños Viejos (Bécquer). Waters at 48°C.",
        "confidence": "high",
        "tags": ["thermal-spring", "navarra", "roman-origin", "48C"],
        "sources": [{"title": "IGME Thermal Springs Database", "url": "https://www.igme.es", "type": "institutional"}],
    },
    {
        "name": "Alange Roman Baths",
        "name_es": "Termas Romanas de Alange",
        "lat": 38.78, "lon": -6.25,
        "description": "Remarkably well-preserved Roman thermal baths from the 3rd century AD in Alange, Badajoz. Two circular pools with domed ceilings still in use.",
        "confidence": "high",
        "tags": ["thermal-spring", "badajoz", "roman-baths", "well-preserved"],
        "sources": [{"title": "Balneario de Alange", "url": "https://www.balneariodealange.com", "type": "official"}],
    },
    {
        "name": "Lugo Roman Thermal Baths",
        "name_es": "Termas Romanas de Lugo",
        "lat": 43.01, "lon": -7.56,
        "description": "Roman thermal baths in Lugo, Galicia. Waters at 43°C, chloride-sodium-fluoride. Inside the UNESCO-listed walled city.",
        "confidence": "high",
        "tags": ["thermal-spring", "lugo", "galicia", "roman-baths", "43C"],
        "sources": [{"title": "IGME Thermal Springs Database", "url": "https://www.igme.es", "type": "institutional"}],
    },
    {
        "name": "Ourense Hot Springs",
        "name_es": "Termas de Ourense",
        "lat": 42.34, "lon": -7.86,
        "description": "Multiple hot springs along the Miño River in Ourense, Galicia. Temperatures up to 67°C. Ourense is called the 'thermal capital' of Galicia.",
        "confidence": "high",
        "tags": ["thermal-spring", "ourense", "galicia", "67C", "thermal-capital"],
        "sources": [{"title": "Termalismo en Ourense", "url": "https://www.turismodeourense.gal", "type": "institutional"}],
    },
    {
        "name": "As Burgas Hot Springs",
        "name_es": "As Burgas",
        "lat": 42.34, "lon": -7.865,
        "description": "Iconic hot springs in the center of Ourense city, emerging at 67°C. A Roman-era monument. The name derives from Latin 'burga' (hot spring).",
        "confidence": "high",
        "tags": ["thermal-spring", "ourense", "galicia", "roman-origin", "67C", "city-center"],
        "sources": [{"title": "Turismo de Ourense", "url": "https://www.turismodeourense.gal", "type": "official"}],
    },
    {
        "name": "Alhama de Murcia Hot Springs",
        "name_es": "Termas de Alhama de Murcia",
        "lat": 37.85, "lon": -1.42,
        "description": "Thermal springs of Roman origin in Alhama de Murcia. Archaeological remains of Roman baths (1st century AD). Arabic name indicates thermal tradition.",
        "confidence": "high",
        "tags": ["thermal-spring", "murcia", "roman-origin", "arabic-name"],
        "sources": [{"title": "IGME Thermal Springs Database", "url": "https://www.igme.es", "type": "institutional"}],
    },
    {
        "name": "Jaraba Thermal Springs",
        "name_es": "Balnearios de Jaraba",
        "lat": 41.18, "lon": -1.87,
        "description": "Cluster of thermal springs and balnearios in the Mesa Valley, Zaragoza. Multiple spring sources with different mineral compositions.",
        "confidence": "medium",
        "tags": ["thermal-spring", "zaragoza", "mesa-valley"],
        "sources": [{"title": "IGME Thermal Springs Database", "url": "https://www.igme.es", "type": "institutional"}],
    },
    {
        "name": "Fortuna Roman Baths",
        "name_es": "Baños Romanos de Fortuna",
        "lat": 38.18, "lon": -1.12,
        "description": "Roman thermal baths (Baños de Fortuna) in Murcia. Archaeological site with Roman-era remains. Waters at 40°C.",
        "confidence": "medium",
        "tags": ["thermal-spring", "murcia", "roman-baths", "40C"],
        "sources": [{"title": "IGME Thermal Springs Database", "url": "https://www.igme.es", "type": "institutional"}],
    },
    {
        "name": "La Toja Island Hot Springs",
        "name_es": "Termas de la Isla de La Toja",
        "lat": 42.50, "lon": -8.84,
        "description": "Thermal springs on La Toja Island, Pontevedra. Famous for mineral-rich waters used in cosmetics. The chapel is covered in scallop shells.",
        "confidence": "medium",
        "tags": ["thermal-spring", "pontevedra", "galicia", "island"],
        "sources": [{"title": "IGME Thermal Springs Database", "url": "https://www.igme.es", "type": "institutional"}],
    },
    {
        "name": "Carratraca Sulfur Springs",
        "name_es": "Balneario de Carratraca",
        "lat": 36.85, "lon": -4.84,
        "description": "Sulfur springs in Carratraca, Málaga. Famous since the 19th century when visited by European royalty. Unique sulfurous water composition.",
        "confidence": "medium",
        "tags": ["thermal-spring", "malaga", "sulfurous", "19th-century"],
        "sources": [{"title": "IGME Thermal Springs Database", "url": "https://www.igme.es", "type": "institutional"}],
    },
    {
        "name": "Lanjarón Mineral Springs",
        "name_es": "Manantiales de Lanjarón",
        "lat": 36.92, "lon": -3.48,
        "description": "Mineral springs on the southern slopes of the Sierra Nevada, Granada. Source of Spain's most famous mineral water brand. Multiple springs with varying compositions.",
        "confidence": "high",
        "tags": ["thermal-spring", "granada", "sierra-nevada", "mineral-water"],
        "sources": [{"title": "Balneario de Lanjarón", "url": "https://www.balneariodelanjaron.com", "type": "official"}],
    },
    {
        "name": "Font Calda Thermal Spring",
        "name_es": "Font Calda",
        "lat": 41.05, "lon": 0.62,
        "description": "Natural thermal spring in a limestone gorge near Gandesa, Tarragona. Water at 28°C emerges from the rock into natural pools in the Canaletes River gorge.",
        "confidence": "medium",
        "tags": ["thermal-spring", "tarragona", "gorge", "natural-pools"],
        "sources": [{"title": "IGME Thermal Springs Database", "url": "https://www.igme.es", "type": "institutional"}],
    },
    {
        "name": "Cortegada Hot Springs",
        "name_es": "Termas de Cortegada",
        "lat": 42.20, "lon": -7.94,
        "description": "Hot springs in Cortegada, Ourense, with waters emerging at 28°C. Part of the Ourense thermal province in Galicia.",
        "confidence": "medium",
        "tags": ["thermal-spring", "ourense", "galicia"],
        "sources": [{"title": "IGME Thermal Springs Database", "url": "https://www.igme.es", "type": "institutional"}],
    },
    {
        "name": "Cuntis Hot Springs",
        "name_es": "Termas de Cuntis",
        "lat": 42.63, "lon": -8.56,
        "description": "Thermal springs in Cuntis, Pontevedra, known since Roman times. Sulfurous hyperthermal waters at 59°C. One of the most important thermal sites in Galicia.",
        "confidence": "medium",
        "tags": ["thermal-spring", "pontevedra", "galicia", "sulfurous", "59C", "roman-origin"],
        "sources": [{"title": "IGME Thermal Springs Database", "url": "https://www.igme.es", "type": "institutional"}],
    },
    {
        "name": "Paracuellos de Jiloca Hot Springs",
        "name_es": "Termas de Paracuellos de Jiloca",
        "lat": 41.32, "lon": -1.63,
        "description": "Thermal springs in Paracuellos de Jiloca, Zaragoza. Chloride-sodium waters at 37°C. Historic balneario on the Jiloca river.",
        "confidence": "medium",
        "tags": ["thermal-spring", "zaragoza", "jiloca"],
        "sources": [{"title": "IGME Thermal Springs Database", "url": "https://www.igme.es", "type": "institutional"}],
    },
]

# ===================================================================
# 3. VOLCANIC ZONES
# ===================================================================
VOLCANIC_ZONES = [
    {
        "name": "Mount Teide",
        "name_es": "Teide",
        "lat": 28.27, "lon": -16.64,
        "description": "Spain's highest peak (3,718m) and the world's third-tallest volcanic structure from its oceanic base. Active stratovolcano on Tenerife, Canary Islands. UNESCO World Heritage Site.",
        "confidence": "high",
        "tags": ["volcanic", "tenerife", "canary-islands", "stratovolcano", "active", "UNESCO", "highest-spain"],
        "sources": [{"title": "IGN Volcanic Monitoring", "url": "https://www.ign.es", "type": "institutional"}],
    },
    {
        "name": "Cumbre Vieja",
        "name_es": "Cumbre Vieja",
        "lat": 28.57, "lon": -17.84,
        "description": "Active volcanic ridge on La Palma, Canary Islands. Site of the Tajogaite eruption in September-December 2021 which destroyed over 1,600 buildings.",
        "confidence": "high",
        "date": "2021-09-19",
        "date_precision": "day",
        "tags": ["volcanic", "la-palma", "canary-islands", "2021-eruption", "active"],
        "sources": [{"title": "IGN Volcanic Monitoring", "url": "https://www.ign.es", "type": "institutional"}],
    },
    {
        "name": "Timanfaya National Park",
        "name_es": "Parque Nacional de Timanfaya",
        "lat": 29.03, "lon": -13.76,
        "description": "Volcanic national park on Lanzarote formed by eruptions from 1730-1736 and 1824. Geothermal anomalies remain: surface temperatures reach 600°C at depth.",
        "confidence": "high",
        "tags": ["volcanic", "lanzarote", "canary-islands", "national-park", "geothermal"],
        "sources": [{"title": "MITECO Parques Nacionales", "url": "https://www.miteco.gob.es", "type": "institutional"}],
    },
    {
        "name": "Caldera de Bandama",
        "name_es": "Caldera de Bandama",
        "lat": 28.04, "lon": -15.45,
        "description": "Volcanic caldera on Gran Canaria, 1,000m diameter and 200m deep. Last eruption approximately 2,000 years ago. Contains abandoned vineyard at the bottom.",
        "confidence": "high",
        "tags": ["volcanic", "gran-canaria", "canary-islands", "caldera"],
        "sources": [{"title": "IGN Volcanic Monitoring", "url": "https://www.ign.es", "type": "institutional"}],
    },
    {
        "name": "Caldera de Taburiente",
        "name_es": "Caldera de Taburiente",
        "lat": 28.73, "lon": -17.89,
        "description": "Massive erosion caldera on La Palma, 10km wide. National park since 1954. Though not a true volcanic caldera, it exposes a spectacular cross-section of the island's volcanic history.",
        "confidence": "high",
        "tags": ["volcanic", "la-palma", "canary-islands", "national-park", "erosion-caldera"],
        "sources": [{"title": "MITECO Parques Nacionales", "url": "https://www.miteco.gob.es", "type": "institutional"}],
    },
    {
        "name": "Teneguía Volcano",
        "name_es": "Volcán de Teneguía",
        "lat": 28.47, "lon": -17.85,
        "description": "Volcano at the southern tip of La Palma, erupted in 1971 for 24 days. The last eruption in Spain's territory before the 2021 Tajogaite event.",
        "confidence": "high",
        "date": "1971-10-26",
        "date_precision": "day",
        "tags": ["volcanic", "la-palma", "canary-islands", "1971-eruption"],
        "sources": [{"title": "IGN Volcanic Monitoring", "url": "https://www.ign.es", "type": "institutional"}],
    },
    {
        "name": "San Antonio Volcano",
        "name_es": "Volcán de San Antonio",
        "lat": 28.48, "lon": -17.84,
        "description": "Volcanic cone near Fuencaliente, La Palma. Erupted in 1677, destroying the original town. Now a visitor center and viewpoint over Teneguía.",
        "confidence": "high",
        "date": "1677",
        "date_precision": "year",
        "tags": ["volcanic", "la-palma", "canary-islands", "historic-eruption"],
        "sources": [{"title": "IGN Volcanic Monitoring", "url": "https://www.ign.es", "type": "institutional"}],
    },
    {
        "name": "Montaña Roja",
        "name_es": "Montaña Roja",
        "lat": 28.03, "lon": -16.55,
        "description": "Red volcanic cone on the southern coast of Tenerife near El Médano. Natural reserve with unique volcanic landscape and sand dunes.",
        "confidence": "high",
        "tags": ["volcanic", "tenerife", "canary-islands", "volcanic-cone", "natural-reserve"],
        "sources": [{"title": "IGN Volcanic Monitoring", "url": "https://www.ign.es", "type": "institutional"}],
    },
    {
        "name": "La Garrotxa Volcanic Zone",
        "name_es": "Zona Volcánica de la Garrotxa",
        "lat": 42.17, "lon": 2.49,
        "description": "Most important volcanic zone on the Iberian Peninsula with over 40 volcanic cones and 20+ lava flows. Last eruption ~11,500 years ago. Natural park near Olot, Girona.",
        "confidence": "high",
        "tags": ["volcanic", "girona", "catalonia", "natural-park", "40-cones", "quaternary"],
        "sources": [{"title": "Parc Natural Zona Volcànica de la Garrotxa", "url": "https://parcsnaturals.gencat.cat/ca/garrotxa", "type": "institutional"}],
    },
    {
        "name": "Croscat Volcano",
        "name_es": "Volcán Croscat",
        "lat": 42.15, "lon": 2.53,
        "description": "Largest volcano in the Iberian Peninsula (160m high, 600m base). Horseshoe-shaped cone in La Garrotxa. Cross-section visible from historical quarrying.",
        "confidence": "high",
        "tags": ["volcanic", "girona", "catalonia", "largest-iberia", "garrotxa"],
        "sources": [{"title": "Parc Natural Zona Volcànica de la Garrotxa", "url": "https://parcsnaturals.gencat.cat/ca/garrotxa", "type": "institutional"}],
    },
    {
        "name": "Santa Margarida Volcano",
        "name_es": "Volcán de Santa Margarida",
        "lat": 42.14, "lon": 2.53,
        "description": "Volcanic cone in La Garrotxa with a Romanesque hermitage (Ermita de Santa Margarida) built inside the crater. One of the most iconic volcanic landscapes in Catalonia.",
        "confidence": "high",
        "tags": ["volcanic", "girona", "catalonia", "church-in-crater", "garrotxa"],
        "sources": [{"title": "Parc Natural Zona Volcànica de la Garrotxa", "url": "https://parcsnaturals.gencat.cat/ca/garrotxa", "type": "institutional"}],
    },
    {
        "name": "Campo de Calatrava Volcanic Field",
        "name_es": "Campo de Calatrava",
        "lat": 38.80, "lon": -3.85,
        "description": "Volcanic field in Ciudad Real with over 200 volcanic structures including maars, scoria cones, and lava flows. Last eruption ~5,000 years ago. CO2 emanations still active.",
        "confidence": "high",
        "tags": ["volcanic", "ciudad-real", "castilla-la-mancha", "200-structures", "co2-emissions"],
        "sources": [{"title": "IGME Geological Database", "url": "https://www.igme.es", "type": "institutional"}],
    },
    {
        "name": "Cabo de Gata Volcanic Complex",
        "name_es": "Complejo Volcánico del Cabo de Gata",
        "lat": 36.72, "lon": -2.13,
        "description": "Neogene volcanic complex in Almería (Miocene, 15-6 Ma). Largest volcanic exposure in the Iberian Peninsula. Natural park with fossilized volcanic domes and calderas.",
        "confidence": "high",
        "tags": ["volcanic", "almeria", "neogene", "natural-park", "miocene"],
        "sources": [{"title": "IGME Geological Database", "url": "https://www.igme.es", "type": "institutional"}],
    },
    {
        "name": "Columbretes Islands",
        "name_es": "Islas Columbretes",
        "lat": 39.90, "lon": 0.69,
        "description": "Small volcanic archipelago 50km off the coast of Castellón. Remnants of Quaternary volcanic activity. Natural reserve with unique marine biodiversity.",
        "confidence": "high",
        "tags": ["volcanic", "castellon", "archipelago", "natural-reserve", "quaternary"],
        "sources": [{"title": "IGME Geological Database", "url": "https://www.igme.es", "type": "institutional"}],
    },
    {
        "name": "Alborán Island",
        "name_es": "Isla de Alborán",
        "lat": 35.94, "lon": -3.04,
        "description": "Small volcanic island in the Alborán Sea between Spain and Morocco. Remnant of Miocene volcanic activity. Hosts a small Spanish naval garrison.",
        "confidence": "medium",
        "tags": ["volcanic", "alboran-sea", "island", "miocene"],
        "sources": [{"title": "IGME Geological Database", "url": "https://www.igme.es", "type": "institutional"}],
    },
]

# ===================================================================
# 4. CRYSTAL FORMATIONS & MINERAL DEPOSITS
# ===================================================================
CRYSTAL_MINERAL = [
    {
        "name": "Pulpí Crystal Geode",
        "name_es": "Geoda de Pulpí",
        "lat": 37.3833, "lon": -1.7333,
        "category": "crystal_formation",
        "description": "Europe's largest crystal geode, discovered in 1999 in the Mina Rica. An 8m-long chamber lined with gypsum crystals up to 2m long, perfectly transparent.",
        "confidence": "high",
        "tags": ["crystal", "geode", "almeria", "gypsum", "europes-largest", "mina-rica"],
        "sources": [{"title": "Geoda de Pulpí Official", "url": "https://www.geodapulpi.es", "type": "official"}],
    },
    {
        "name": "Riotinto Mines",
        "name_es": "Minas de Riotinto",
        "lat": 37.6944, "lon": -6.5917,
        "category": "mineral_deposit",
        "description": "Mining complex exploited for over 5,000 years — Phoenicians, Romans, British. Massive copper, gold, and sulfur deposits. NASA Mars analogue site due to extreme acidic conditions and iron-rich red river.",
        "confidence": "high",
        "tags": ["mining", "huelva", "copper", "gold", "sulfur", "mars-analogue", "rio-tinto", "5000-years"],
        "sources": [{"title": "Parque Minero de Riotinto", "url": "https://parquemineroderiotinto.es", "type": "official"}],
    },
    {
        "name": "Almadén Mercury Mines",
        "name_es": "Minas de Almadén",
        "lat": 38.7750, "lon": -4.8333,
        "category": "mineral_deposit",
        "description": "World's largest mercury deposit, mined since at least Roman times. UNESCO World Heritage Site. Produced approximately one-third of all mercury ever mined globally.",
        "confidence": "high",
        "tags": ["mining", "ciudad-real", "mercury", "UNESCO", "roman-origin", "worlds-largest"],
        "sources": [{"title": "UNESCO WHC — Heritage of Mercury", "url": "https://whc.unesco.org/en/list/1313", "type": "institutional"}],
    },
    {
        "name": "Las Médulas Roman Gold Mines",
        "name_es": "Las Médulas",
        "lat": 42.4608, "lon": -6.7697,
        "category": "mineral_deposit",
        "description": "Roman-era gold mines in León, UNESCO World Heritage Site. The Romans used 'ruina montium' (hydraulic mining) to extract gold, dramatically reshaping the landscape into dramatic red pinnacles.",
        "confidence": "high",
        "date": "-100",
        "date_precision": "century",
        "tags": ["mining", "leon", "gold", "roman", "UNESCO", "ruina-montium", "hydraulic-mining"],
        "sources": [{"title": "UNESCO WHC — Las Médulas", "url": "https://whc.unesco.org/en/list/803", "type": "institutional"}],
    },
    {
        "name": "Rodalquilar Gold Mines",
        "name_es": "Minas de Rodalquilar",
        "lat": 36.85, "lon": -2.05,
        "category": "mineral_deposit",
        "description": "Gold mines in the Cabo de Gata volcanic complex, Almería. Mined from Phoenician times through the 20th century. Now abandoned industrial heritage within the natural park.",
        "confidence": "medium",
        "tags": ["mining", "almeria", "gold", "cabo-de-gata", "abandoned"],
        "sources": [{"title": "IGME Mineral Deposits Database", "url": "https://www.igme.es", "type": "institutional"}],
    },
    {
        "name": "El Soplao Cave",
        "name_es": "Cueva El Soplao",
        "lat": 43.29, "lon": -4.42,
        "category": "crystal_formation",
        "description": "Cave in Cantabria renowned for its unique eccentric formations (helictites) that defy gravity. Contains one of the world's finest collections of cave formations. Discovered in a zinc and lead mine.",
        "confidence": "high",
        "tags": ["cave", "cantabria", "helictites", "eccentric-formations", "speleothems"],
        "sources": [{"title": "Cueva El Soplao Official", "url": "https://www.elsoplao.es", "type": "official"}],
    },
    {
        "name": "Drach Caves",
        "name_es": "Cuevas del Drach",
        "lat": 39.53, "lon": 3.33,
        "category": "crystal_formation",
        "description": "Spectacular cave system in Mallorca with one of the largest underground lakes in the world (Lago Martel, 177m long). Massive stalactites and stalagmites. Classical music concerts performed on the lake.",
        "confidence": "high",
        "tags": ["cave", "mallorca", "underground-lake", "stalactites", "tourism"],
        "sources": [{"title": "Cuevas del Drach Official", "url": "https://www.cuevasdeldrach.com", "type": "official"}],
    },
    {
        "name": "Nerja Caves",
        "name_es": "Cuevas de Nerja",
        "lat": 36.76, "lon": -3.85,
        "category": "crystal_formation",
        "description": "Major cave system in Málaga with Paleolithic cave art (possibly 42,000 years old). Contains the world's largest known stalagmite column (32m). Annual music festival held in the entrance chamber.",
        "confidence": "high",
        "tags": ["cave", "malaga", "paleolithic-art", "stalagmite", "world-record"],
        "sources": [{"title": "Fundación Cueva de Nerja", "url": "https://www.cuevadenerja.es", "type": "official"}],
    },
    {
        "name": "Águila Caves",
        "name_es": "Cuevas del Águila",
        "lat": 40.22, "lon": -5.21,
        "category": "crystal_formation",
        "description": "Cave system near Arenas de San Pedro, Ávila. Discovered in 1963 by local children. Rich in stalactites, stalagmites, columns, and draperies in Cambrian-era limestone.",
        "confidence": "medium",
        "tags": ["cave", "avila", "stalactites", "cambrian"],
        "sources": [{"title": "IGME Geological Database", "url": "https://www.igme.es", "type": "institutional"}],
    },
    {
        "name": "Cardona Salt Mountain",
        "name_es": "Montaña de Sal de Cardona",
        "lat": 41.91, "lon": 1.68,
        "category": "mineral_deposit",
        "description": "Massive diapir (salt dome) rising as a mountain in Cardona, Barcelona. Mined since Neolithic times, it was the economic base of medieval Catalonia. Contains pure salt, potash, and carnallite in spectacular formations.",
        "confidence": "high",
        "tags": ["mining", "barcelona", "salt", "diapir", "neolithic", "medieval"],
        "sources": [{"title": "Parc Cultural de la Muntanya de Sal", "url": "https://www.cardonaturisme.cat", "type": "official"}],
    },
    {
        "name": "Cercs Coal Mines",
        "name_es": "Minas de Cercs",
        "lat": 42.15, "lon": 1.86,
        "category": "mineral_deposit",
        "description": "Historical coal mining district in the Berguedà region, Barcelona. Mining museum preserves the industrial heritage of Catalan coal mining from the 19th-20th centuries.",
        "confidence": "medium",
        "tags": ["mining", "barcelona", "coal", "industrial-heritage"],
        "sources": [{"title": "Museu de les Mines de Cercs", "url": "https://www.mmcercs.cat", "type": "official"}],
    },
    {
        "name": "Ojos Negros Iron Mines",
        "name_es": "Minas de Ojos Negros",
        "lat": 40.73, "lon": -1.50,
        "category": "mineral_deposit",
        "description": "Major iron mining district in Teruel. Connected by a 204km mineral railway (longest in Spain) to the port of Sagunto. Operated from 1907 to 1972.",
        "confidence": "medium",
        "tags": ["mining", "teruel", "iron", "mineral-railway"],
        "sources": [{"title": "IGME Mineral Deposits Database", "url": "https://www.igme.es", "type": "institutional"}],
    },
    {
        "name": "Escucha Mines",
        "name_es": "Minas de Escucha",
        "lat": 40.78, "lon": -0.82,
        "category": "mineral_deposit",
        "description": "Coal and lignite mining area in Teruel. Part of the Teruel mining basin. Now home to a mining museum where visitors can descend into a real mine.",
        "confidence": "medium",
        "tags": ["mining", "teruel", "coal", "lignite", "museum"],
        "sources": [{"title": "IGME Mineral Deposits Database", "url": "https://www.igme.es", "type": "institutional"}],
    },
    {
        "name": "Cala Mines",
        "name_es": "Minas de Cala",
        "lat": 37.97, "lon": -6.32,
        "category": "mineral_deposit",
        "description": "Iron and copper mines in the Iberian Pyrite Belt, Huelva. Part of one of the largest concentrations of massive sulfide deposits in the world.",
        "confidence": "medium",
        "tags": ["mining", "huelva", "iron", "copper", "iberian-pyrite-belt"],
        "sources": [{"title": "IGME Mineral Deposits Database", "url": "https://www.igme.es", "type": "institutional"}],
    },
    {
        "name": "La Unión Mines",
        "name_es": "Minas de la Unión",
        "lat": 37.62, "lon": -0.88,
        "category": "mineral_deposit",
        "description": "Lead and zinc mining district in the Sierra Minera, Murcia. Mined since Roman times. The open-pit mine has been flooded to create a striking red lake (Lago Rojo).",
        "confidence": "medium",
        "tags": ["mining", "murcia", "lead", "zinc", "roman-origin", "sierra-minera"],
        "sources": [{"title": "IGME Mineral Deposits Database", "url": "https://www.igme.es", "type": "institutional"}],
    },
    {
        "name": "Linares Lead Mines",
        "name_es": "Minas de Linares",
        "lat": 38.10, "lon": -3.64,
        "category": "mineral_deposit",
        "description": "Historic lead and silver mining district in Jaén. Mined from Iberian and Roman times through the 20th century. Once one of the world's leading lead producers.",
        "confidence": "medium",
        "tags": ["mining", "jaen", "lead", "silver", "roman-origin", "historic"],
        "sources": [{"title": "IGME Mineral Deposits Database", "url": "https://www.igme.es", "type": "institutional"}],
    },
    {
        "name": "Tharsis Mines",
        "name_es": "Minas de Tharsis",
        "lat": 37.60, "lon": -7.11,
        "category": "mineral_deposit",
        "description": "Ancient copper and pyrite mines in Huelva, part of the Iberian Pyrite Belt. Exploited since Tartessian (Phoenician) times. Name may derive from Biblical Tarshish.",
        "confidence": "medium",
        "tags": ["mining", "huelva", "copper", "pyrite", "iberian-pyrite-belt", "phoenician"],
        "sources": [{"title": "IGME Mineral Deposits Database", "url": "https://www.igme.es", "type": "institutional"}],
    },
    {
        "name": "Mazarrón Alum Mines",
        "name_es": "Minas de Mazarrón",
        "lat": 37.60, "lon": -1.31,
        "category": "mineral_deposit",
        "description": "Historic mining district in Murcia exploited for alum, lead, silver, and zinc. Phoenician and Roman mining heritage. Abandoned mine headframes dot the landscape.",
        "confidence": "medium",
        "tags": ["mining", "murcia", "alum", "lead", "silver", "phoenician"],
        "sources": [{"title": "IGME Mineral Deposits Database", "url": "https://www.igme.es", "type": "institutional"}],
    },
]

# ===================================================================
# 5. FAULT LINES (LineString geometry)
# ===================================================================
FAULT_LINES = [
    {
        "name": "Carboneras Fault",
        "name_es": "Falla de Carboneras",
        "coordinates": [[-2.1, 36.8], [-1.95, 36.85], [-1.8, 36.9]],
        "description": "Active left-lateral strike-slip fault in Almería, part of the Trans-Alborán Shear Zone. One of the most seismically active faults in the Iberian Peninsula.",
        "confidence": "high",
        "tags": ["fault", "almeria", "strike-slip", "active", "trans-alboran"],
        "sources": [{"title": "IGME Active Faults Database (QAFI)", "url": "https://info.igme.es/qafi/", "type": "institutional"}],
    },
    {
        "name": "Alhama de Murcia Fault",
        "name_es": "Falla de Alhama de Murcia",
        "coordinates": [[-1.7, 37.6], [-1.5, 37.75], [-1.3, 37.9]],
        "description": "Major seismogenic fault in Murcia, responsible for the devastating 2011 Lorca earthquake (Mw 5.1). Left-lateral reverse fault, one of Spain's most hazardous.",
        "confidence": "high",
        "date": "2011-05-11",
        "date_precision": "day",
        "tags": ["fault", "murcia", "seismogenic", "lorca-earthquake", "2011"],
        "sources": [{"title": "IGME Active Faults Database (QAFI)", "url": "https://info.igme.es/qafi/", "type": "institutional"}],
    },
    {
        "name": "Plasencia Fault",
        "name_es": "Falla de Plasencia",
        "coordinates": [[-6.5, 39.5], [-6.0, 40.0], [-5.5, 40.5]],
        "description": "Major NE-SW trending lineament crossing Extremadura. One of the longest faults in Iberia (~300km). Late-Variscan origin reactivated in the Alpine orogeny.",
        "confidence": "high",
        "tags": ["fault", "extremadura", "NE-SW", "variscan", "lineament"],
        "sources": [{"title": "IGME Active Faults Database (QAFI)", "url": "https://info.igme.es/qafi/", "type": "institutional"}],
    },
    {
        "name": "Bajo Segura Fault",
        "name_es": "Falla del Bajo Segura",
        "coordinates": [[-1.0, 38.0], [-0.85, 38.1], [-0.7, 38.2]],
        "description": "Active reverse fault in the lower Segura basin, Alicante. Part of the Betic Cordillera eastern termination. Associated with the 1829 Torrevieja earthquake (Mw 6.6).",
        "confidence": "high",
        "date": "1829-03-21",
        "date_precision": "day",
        "tags": ["fault", "alicante", "reverse", "torrevieja-earthquake", "1829"],
        "sources": [{"title": "IGME Active Faults Database (QAFI)", "url": "https://info.igme.es/qafi/", "type": "institutional"}],
    },
    {
        "name": "North Maladeta Fault",
        "name_es": "Falla Norte de la Maladeta",
        "coordinates": [[0.5, 42.62], [0.65, 42.65], [0.8, 42.68]],
        "description": "Major Pyrenean fault along the northern edge of the Maladeta granite massif (Huesca/Lleida). Controls the morphology of Spain's highest Pyrenean peaks including Aneto (3,404m).",
        "confidence": "medium",
        "tags": ["fault", "pyrenees", "huesca", "lleida", "maladeta", "granite"],
        "sources": [{"title": "IGME Active Faults Database (QAFI)", "url": "https://info.igme.es/qafi/", "type": "institutional"}],
    },
    {
        "name": "Ventaniella Fault",
        "name_es": "Falla de Ventaniella",
        "coordinates": [[-5.5, 43.0], [-5.35, 43.15], [-5.2, 43.3]],
        "description": "NW-SE trending fault in the Cantabrian Mountains, Asturias. One of the most prominent structural features of the Cantabrian Zone. Controls valley morphology.",
        "confidence": "medium",
        "tags": ["fault", "asturias", "cantabrian-mountains", "NW-SE"],
        "sources": [{"title": "IGME Active Faults Database (QAFI)", "url": "https://info.igme.es/qafi/", "type": "institutional"}],
    },
    {
        "name": "Cádiz-Alicante Fault Zone",
        "name_es": "Zona de Falla de Cádiz-Alicante",
        "coordinates": [[-5.5, 36.6], [-4.0, 37.0], [-2.5, 37.5], [-1.0, 38.0], [0.0, 38.3]],
        "description": "Trans-peninsular fault zone extending from Cádiz to Alicante across southern Spain. Marks the boundary between the External and Internal zones of the Betic Cordillera.",
        "confidence": "medium",
        "tags": ["fault", "trans-peninsular", "betic-cordillera", "cadiz", "alicante"],
        "sources": [{"title": "IGME Active Faults Database (QAFI)", "url": "https://info.igme.es/qafi/", "type": "institutional"}],
    },
    {
        "name": "Guadalquivir Fault",
        "name_es": "Falla del Guadalquivir",
        "coordinates": [[-6.0, 37.5], [-5.0, 37.7], [-4.0, 37.85], [-3.5, 38.0]],
        "description": "Major fault along the northern margin of the Guadalquivir basin. Separates the Sierra Morena from the Guadalquivir Depression. Controls the course of the Guadalquivir River.",
        "confidence": "medium",
        "tags": ["fault", "guadalquivir", "sierra-morena", "basin-margin"],
        "sources": [{"title": "IGME Active Faults Database (QAFI)", "url": "https://info.igme.es/qafi/", "type": "institutional"}],
    },
    {
        "name": "Sierra de Guadarrama Fault",
        "name_es": "Falla de la Sierra de Guadarrama",
        "coordinates": [[-4.5, 40.7], [-4.1, 40.8], [-3.7, 40.9]],
        "description": "Fault system along the Sierra de Guadarrama, north of Madrid. Late-Variscan origin, reactivated during the Alpine orogeny. Controls the Central System mountain range.",
        "confidence": "medium",
        "tags": ["fault", "madrid", "guadarrama", "central-system", "variscan"],
        "sources": [{"title": "IGME Active Faults Database (QAFI)", "url": "https://info.igme.es/qafi/", "type": "institutional"}],
    },
    {
        "name": "El Camp Fault",
        "name_es": "Falla de El Camp",
        "coordinates": [[1.1, 41.0], [1.2, 41.05], [1.3, 41.1], [1.5, 41.2]],
        "description": "Normal fault bounding the Camp de Tarragona basin. Part of the Catalan Coastal Ranges extensional system. Controls the half-graben of the Tarragona depression.",
        "confidence": "medium",
        "tags": ["fault", "tarragona", "catalonia", "normal-fault", "extensional"],
        "sources": [{"title": "IGME Active Faults Database (QAFI)", "url": "https://info.igme.es/qafi/", "type": "institutional"}],
    },
]

# ===================================================================
# 6. MAGNETIC ANOMALIES
# ===================================================================
MAGNETIC_ANOMALIES = [
    {
        "name": "Cabo de Gata Magnetic Anomaly",
        "name_es": "Anomalía Magnética del Cabo de Gata",
        "lat": 36.75, "lon": -2.15,
        "description": "Strong positive magnetic anomaly associated with the Neogene volcanic complex of Cabo de Gata, Almería. Caused by magnetite-rich volcanic rocks.",
        "confidence": "medium",
        "tags": ["magnetic-anomaly", "almeria", "volcanic", "cabo-de-gata"],
        "sources": [{"title": "IGME Geophysical Database", "url": "https://www.igme.es", "type": "institutional"}],
    },
    {
        "name": "Riotinto Magnetic Anomaly",
        "name_es": "Anomalía Magnética de Riotinto",
        "lat": 37.70, "lon": -6.60,
        "description": "Magnetic anomaly associated with the massive sulfide deposits of the Iberian Pyrite Belt at Riotinto, Huelva. Used in mineral exploration.",
        "confidence": "medium",
        "tags": ["magnetic-anomaly", "huelva", "mining", "pyrite-belt", "sulfide"],
        "sources": [{"title": "IGME Geophysical Database", "url": "https://www.igme.es", "type": "institutional"}],
    },
    {
        "name": "Campo de Calatrava Magnetic Anomaly",
        "name_es": "Anomalía Magnética del Campo de Calatrava",
        "lat": 38.80, "lon": -3.85,
        "description": "Magnetic anomaly associated with the volcanic field of Campo de Calatrava, Ciudad Real. Related to basaltic intrusions and volcanic edifices.",
        "confidence": "medium",
        "tags": ["magnetic-anomaly", "ciudad-real", "volcanic", "basalt"],
        "sources": [{"title": "IGME Geophysical Database", "url": "https://www.igme.es", "type": "institutional"}],
    },
    {
        "name": "Central Pyrenees Magnetic Anomaly",
        "name_es": "Anomalía Magnética de los Pirineos Centrales",
        "lat": 42.65, "lon": 0.30,
        "description": "Broad magnetic anomaly across the central Pyrenees, associated with deep crustal structures and the Pyrenean root zone. Related to the Iberian-European plate collision.",
        "confidence": "medium",
        "tags": ["magnetic-anomaly", "pyrenees", "crustal-structure", "plate-collision"],
        "sources": [{"title": "IGME Geophysical Database", "url": "https://www.igme.es", "type": "institutional"}],
    },
    {
        "name": "Galicia Magnetic Anomaly",
        "name_es": "Anomalía Magnética de Galicia",
        "lat": 42.50, "lon": -8.00,
        "description": "Magnetic anomaly in Galicia associated with ultramafic and mafic rocks of the Galician-Tras-os-Montes Zone. Includes ophiolite complexes (remnants of ancient ocean crust).",
        "confidence": "medium",
        "tags": ["magnetic-anomaly", "galicia", "ultramafic", "ophiolite"],
        "sources": [{"title": "IGME Geophysical Database", "url": "https://www.igme.es", "type": "institutional"}],
    },
    {
        "name": "Canary Islands Magnetic Anomalies",
        "name_es": "Anomalías Magnéticas de las Islas Canarias",
        "lat": 28.10, "lon": -15.50,
        "description": "Complex pattern of magnetic anomalies across the Canary Islands archipelago associated with volcanic edifices, intrusive complexes, and oceanic crust.",
        "confidence": "medium",
        "tags": ["magnetic-anomaly", "canary-islands", "volcanic", "oceanic-crust"],
        "sources": [{"title": "IGME Geophysical Database", "url": "https://www.igme.es", "type": "institutional"}],
    },
    {
        "name": "Betic Cordillera Magnetic Anomaly",
        "name_es": "Anomalía Magnética de la Cordillera Bética",
        "lat": 37.10, "lon": -3.60,
        "description": "Magnetic anomaly associated with the Internal Zones of the Betic Cordillera near Granada. Related to metamorphic and ultramafic basement rocks of the Alborán domain.",
        "confidence": "medium",
        "tags": ["magnetic-anomaly", "granada", "betic-cordillera", "metamorphic", "alboran"],
        "sources": [{"title": "IGME Geophysical Database", "url": "https://www.igme.es", "type": "institutional"}],
    },
]

# ===================================================================
# 7. CAVE SYSTEMS
# ===================================================================
CAVE_SYSTEMS = [
    {
        "name": "Trave Cave System",
        "name_es": "Sistema del Trave",
        "lat": 43.23, "lon": -4.86,
        "description": "Deepest cave system in Spain at approximately 1,441m depth, located in the Picos de Europa, Asturias. Explored by international caving expeditions.",
        "confidence": "high",
        "tags": ["cave-system", "asturias", "picos-europa", "deepest-spain", "1441m"],
        "sources": [{"title": "Federación Española de Espeleología", "url": "https://www.fedespeleo.com", "type": "institutional"}],
    },
    {
        "name": "Ojo Guareña Cave System",
        "name_es": "Ojo Guareña",
        "lat": 43.00, "lon": -3.66,
        "description": "Longest cave system in Spain with over 110km of mapped passages in Burgos. Contains prehistoric cave art and the underground hermitage of San Bernabé. National Monument.",
        "confidence": "high",
        "tags": ["cave-system", "burgos", "longest-spain", "110km", "cave-art", "hermitage"],
        "sources": [{"title": "IGME Geological Database", "url": "https://www.igme.es", "type": "institutional"}],
    },
    {
        "name": "Valporquero Cave",
        "name_es": "Cueva de Valporquero",
        "lat": 42.90, "lon": -5.52,
        "description": "Spectacular show cave in León with 7 large chambers over 1.3km of visitor route. Rich in stalactites, columns, and underground streams in Cambrian-era limestone.",
        "confidence": "high",
        "tags": ["cave-system", "leon", "show-cave", "stalactites"],
        "sources": [{"title": "Cueva de Valporquero Official", "url": "https://www.cuevadevalporquero.es", "type": "official"}],
    },
    {
        "name": "Cueva de los Verdes",
        "name_es": "Cueva de los Verdes",
        "lat": 29.16, "lon": -13.43,
        "description": "Volcanic lava tube in Lanzarote, part of the Atlantida tunnel system (longest volcanic tube in the world at 6km). Created by the eruptions of Volcán de la Corona.",
        "confidence": "high",
        "tags": ["cave-system", "lanzarote", "canary-islands", "lava-tube", "volcanic"],
        "sources": [{"title": "Centros Turísticos de Lanzarote", "url": "https://www.cactlanzarote.com", "type": "official"}],
    },
    {
        "name": "Cueva del Viento",
        "name_es": "Cueva del Viento",
        "lat": 28.35, "lon": -16.43,
        "description": "Largest volcanic tube in Europe and fifth-longest in the world (18km of mapped galleries) in Icod de los Vinos, Tenerife. Three superimposed levels of lava tubes.",
        "confidence": "high",
        "tags": ["cave-system", "tenerife", "canary-islands", "lava-tube", "europes-largest", "18km"],
        "sources": [{"title": "Cueva del Viento Official", "url": "https://www.cuevadelviento.net", "type": "official"}],
    },
    {
        "name": "Gruta de las Maravillas",
        "name_es": "Gruta de las Maravillas",
        "lat": 37.89, "lon": -6.56,
        "description": "Show cave in Aracena, Huelva. 2.1km of galleries with 12 chambers and 6 underground lakes. Located beneath the Aracena castle. Rich carbonate formations.",
        "confidence": "high",
        "tags": ["cave-system", "huelva", "show-cave", "underground-lakes", "aracena"],
        "sources": [{"title": "Gruta de las Maravillas Official", "url": "https://www.aracena.es/gruta", "type": "official"}],
    },
    {
        "name": "Zugarramurdi Cave",
        "name_es": "Cueva de Zugarramurdi",
        "lat": 43.27, "lon": -1.54,
        "description": "Large cave in Navarra on the French border, famous as the site of an alleged witches' coven (akelarre). Scene of the 1610 Logroño witch trials (Spanish Inquisition). Now a museum and cultural site.",
        "confidence": "high",
        "tags": ["cave-system", "navarra", "witchcraft", "akelarre", "inquisition", "1610"],
        "sources": [{"title": "Museo de las Brujas de Zugarramurdi", "url": "https://www.turismozugarramurdi.com", "type": "official"}],
    },
    {
        "name": "Sant Josep Underground River Cave",
        "name_es": "Coves de Sant Josep",
        "lat": 39.87, "lon": -0.23,
        "description": "Longest underground navigable river in Europe (over 2.7km) in Castellón. Visitors explore by boat through illuminated galleries of Jurassic limestone.",
        "confidence": "high",
        "tags": ["cave-system", "castellon", "underground-river", "boat-tour", "longest-navigable"],
        "sources": [{"title": "Coves de Sant Josep Official", "url": "https://www.covesdesantjosep.es", "type": "official"}],
    },
    {
        "name": "Cueva del Agua",
        "name_es": "Cueva del Agua",
        "lat": 37.57, "lon": -3.15,
        "description": "Cave in the Sierras de Cazorla, Granada. Features a dramatic waterfall that plunges 15m inside the cave. Also known as Gruta de las Maravillas de Tiscar.",
        "confidence": "medium",
        "tags": ["cave-system", "granada", "waterfall", "cazorla"],
        "sources": [{"title": "IGME Geological Database", "url": "https://www.igme.es", "type": "institutional"}],
    },
    {
        "name": "Canalobre Caves",
        "name_es": "Cuevas de Canalobre",
        "lat": 38.53, "lon": -0.40,
        "description": "Cave at 700m altitude in the Sierra del Cabeçó d'Or, Alicante. Features a 70m high vault, one of the tallest in Spain. Used as a Republican aircraft engine repair workshop during the Civil War.",
        "confidence": "medium",
        "tags": ["cave-system", "alicante", "high-vault", "civil-war"],
        "sources": [{"title": "Cuevas de Canelobre Official", "url": "https://www.cuevasdecanelobre.com", "type": "official"}],
    },
    {
        "name": "Pozalagua Cave",
        "name_es": "Cueva de Pozalagua",
        "lat": 43.10, "lon": -3.38,
        "description": "Cave in Karrantza, Vizcaya, with one of Europe's finest collections of eccentric stalactites (helictites). Discovered during quarry operations in 1957.",
        "confidence": "medium",
        "tags": ["cave-system", "vizcaya", "basque-country", "helictites", "eccentric"],
        "sources": [{"title": "IGME Geological Database", "url": "https://www.igme.es", "type": "institutional"}],
    },
    {
        "name": "Castañar de Ibor Cave",
        "name_es": "Cueva de Castañar de Ibor",
        "lat": 39.49, "lon": -5.40,
        "description": "Cave in Cáceres with exceptionally rare aragonite and calcite speleothems. Declared Natural Monument. Severely restricted visits to preserve its delicate formations.",
        "confidence": "high",
        "tags": ["cave-system", "caceres", "extremadura", "aragonite", "natural-monument"],
        "sources": [{"title": "IGME Geological Database", "url": "https://www.igme.es", "type": "institutional"}],
    },
    {
        "name": "Hundidero-Gato Cave System",
        "name_es": "Sistema Hundidero-Gato",
        "lat": 36.73, "lon": -5.25,
        "description": "Major through-cave system in the Sierra de Líbar, Málaga. Over 4.5km long with the Gaduares river flowing through. Entrance (Hundidero) and exit (Gato) at different elevations.",
        "confidence": "medium",
        "tags": ["cave-system", "malaga", "through-cave", "underground-river", "sierra-libar"],
        "sources": [{"title": "Federación Española de Espeleología", "url": "https://www.fedespeleo.com", "type": "institutional"}],
    },
    {
        "name": "Altamira Cave",
        "name_es": "Cueva de Altamira",
        "lat": 43.38, "lon": -4.12,
        "description": "UNESCO World Heritage cave in Cantabria, famous for its Paleolithic polychrome ceiling paintings (circa 36,000-13,000 BP). Original cave closed to visitors; replica (Neocueva) open.",
        "confidence": "high",
        "tags": ["cave-system", "cantabria", "UNESCO", "paleolithic-art", "polychrome"],
        "sources": [{"title": "Museo de Altamira", "url": "https://www.museodealtamira.mcu.es", "type": "institutional"}],
    },
    {
        "name": "Tito Bustillo Cave",
        "name_es": "Cueva de Tito Bustillo",
        "lat": 43.46, "lon": -5.06,
        "description": "UNESCO World Heritage cave in Ribadesella, Asturias. Contains outstanding Paleolithic art including horse paintings and abstract signs. 700m of galleries.",
        "confidence": "high",
        "tags": ["cave-system", "asturias", "UNESCO", "paleolithic-art"],
        "sources": [{"title": "UNESCO WHC — Cave of Altamira and Paleolithic Cave Art of Northern Spain", "url": "https://whc.unesco.org/en/list/310", "type": "institutional"}],
    },
]


# ===================================================================
# BUILD FEATURES
# ===================================================================

def build_all_features():
    """Build all geological feature entries as GeoJSON Feature dicts."""
    features = []

    # --- Aquifers ---
    for entry in AQUIFERS:
        features.append(make_feature(
            id_=next_id(),
            name=entry["name"],
            name_es=entry["name_es"],
            category="aquifer",
            lon=entry["lon"],
            lat=entry["lat"],
            description=entry["description"],
            confidence=entry.get("confidence", "medium"),
            sources=entry.get("sources", []),
            tags=entry.get("tags", []),
        ))

    # --- Thermal Springs ---
    for entry in THERMAL_SPRINGS:
        features.append(make_feature(
            id_=next_id(),
            name=entry["name"],
            name_es=entry["name_es"],
            category="thermal_spring",
            lon=entry["lon"],
            lat=entry["lat"],
            description=entry["description"],
            confidence=entry.get("confidence", "medium"),
            sources=entry.get("sources", []),
            tags=entry.get("tags", []),
        ))

    # --- Volcanic Zones ---
    for entry in VOLCANIC_ZONES:
        features.append(make_feature(
            id_=next_id(),
            name=entry["name"],
            name_es=entry["name_es"],
            category="volcanic_zone",
            lon=entry["lon"],
            lat=entry["lat"],
            description=entry["description"],
            confidence=entry.get("confidence", "medium"),
            date=entry.get("date"),
            date_precision=entry.get("date_precision"),
            sources=entry.get("sources", []),
            tags=entry.get("tags", []),
        ))

    # --- Crystal Formations & Mineral Deposits ---
    for entry in CRYSTAL_MINERAL:
        features.append(make_feature(
            id_=next_id(),
            name=entry["name"],
            name_es=entry["name_es"],
            category=entry["category"],
            lon=entry["lon"],
            lat=entry["lat"],
            description=entry["description"],
            confidence=entry.get("confidence", "medium"),
            date=entry.get("date"),
            date_precision=entry.get("date_precision"),
            sources=entry.get("sources", []),
            tags=entry.get("tags", []),
        ))

    # --- Fault Lines (LineString) ---
    for entry in FAULT_LINES:
        features.append(make_line_feature(
            id_=next_id(),
            name=entry["name"],
            name_es=entry["name_es"],
            category="fault_line",
            coordinates=entry["coordinates"],
            description=entry["description"],
            confidence=entry.get("confidence", "medium"),
            date=entry.get("date"),
            date_precision=entry.get("date_precision"),
            sources=entry.get("sources", []),
            tags=entry.get("tags", []),
        ))

    # --- Magnetic Anomalies ---
    for entry in MAGNETIC_ANOMALIES:
        features.append(make_feature(
            id_=next_id(),
            name=entry["name"],
            name_es=entry["name_es"],
            category="magnetic_anomaly",
            lon=entry["lon"],
            lat=entry["lat"],
            description=entry["description"],
            confidence=entry.get("confidence", "medium"),
            sources=entry.get("sources", []),
            tags=entry.get("tags", []),
        ))

    # --- Cave Systems ---
    for entry in CAVE_SYSTEMS:
        features.append(make_feature(
            id_=next_id(),
            name=entry["name"],
            name_es=entry["name_es"],
            category="cave_system",
            lon=entry["lon"],
            lat=entry["lat"],
            description=entry["description"],
            confidence=entry.get("confidence", "medium"),
            sources=entry.get("sources", []),
            tags=entry.get("tags", []),
        ))

    return features


# ===================================================================
# MAIN
# ===================================================================

def main():
    print("=" * 60)
    print("  Spain Geological Features — Compilation Script")
    print("=" * 60)

    features = build_all_features()
    total = len(features)
    print(f"\nTotal features compiled: {total}")

    # Category breakdown
    categories = {}
    for f in features:
        cat = f["properties"]["category"]
        categories[cat] = categories.get(cat, 0) + 1

    print("\nCategory breakdown:")
    for cat, count in sorted(categories.items()):
        print(f"  {cat:25s}  {count:3d}")

    # Check for duplicate IDs
    ids = [f["properties"]["id"] for f in features]
    unique_ids = set(ids)
    if len(ids) != len(unique_ids):
        print(f"\n** WARNING: {len(ids) - len(unique_ids)} duplicate IDs found! **")
    else:
        print(f"\nAll {len(unique_ids)} IDs are unique.")

    # Save raw data (list of dicts, not GeoJSON)
    raw_path = DATA_RAW / "geology_raw.json"
    raw_path.parent.mkdir(parents=True, exist_ok=True)
    raw_data = []
    for f in features:
        entry = dict(f["properties"])
        entry["geometry"] = f["geometry"]
        raw_data.append(entry)
    with open(raw_path, "w", encoding="utf-8") as fp:
        json.dump(raw_data, fp, ensure_ascii=False, indent=2)
    print(f"\nSaved raw data to {raw_path}")

    # Save processed GeoJSON
    collection = make_feature_collection(
        features,
        title="Spain Geological Features",
        description=(
            "Comprehensive dataset of geological features in Spain: "
            "aquifers, thermal springs, volcanic zones, crystal formations, "
            "mineral deposits, fault lines, magnetic anomalies, and cave systems."
        ),
    )
    processed_path = DATA_PROCESSED / "geology.geojson"
    save_geojson(collection, processed_path)

    # Acceptance check
    print("\n" + "=" * 60)
    if total >= 100:
        print(f"  PASS: {total} features >= 100 target")
    elif total >= 80:
        print(f"  PASS (minimum): {total} features >= 80 acceptance threshold")
    else:
        print(f"  FAIL: {total} features < 80 acceptance threshold")
    print("=" * 60)


if __name__ == "__main__":
    main()
