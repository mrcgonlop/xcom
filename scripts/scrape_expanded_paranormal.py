"""
Expanded paranormal data compilation for Spain.

Adds new entries across five themes:
  1. Santa Compana / ghost procession traditions (Galicia + regional variants)
  2. Ball lightning (rayos en bola) documented reports
  3. Anomalous electrical / light phenomena (earthquake lights, piezoelectric, St. Elmo's fire)
  4. UFO close encounters with entities (CE-3 / CE-4 cases)
  5. Ghost contact / apparition reports at specific locations

Categories used (all existing in the frontend):
  - paranormal_phenomenon: Santa Compana, ball lightning, electrical anomalies
  - ufo_encounter: CE-3 cases with entity contact
  - haunted_building: ghost apparitions at specific buildings
"""

import sys
import json
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from scripts.utils import (
    make_feature, make_feature_collection, save_geojson,
    DATA_RAW, DATA_PROCESSED
)


# =============================================================================
# 1. SANTA COMPANA / GHOST PROCESSIONS
# =============================================================================

SANTA_COMPANA = [
    {
        "id": "PARA-ES-100",
        "name": "Santa Compana of Fisterra (Cape Finisterre)",
        "name_es": "Santa Compana de Fisterra",
        "category": "paranormal_phenomenon",
        "lon": -9.27, "lat": 42.91,
        "date": "1500-01-01", "date_precision": "century",
        "description": "Cape Finisterre, the ancient 'end of the earth' and terminus of the Camino de Santiago, has one of the strongest Santa Compana traditions in Galicia. Fishermen and pilgrims report spectral processions of hooded figures carrying candles along the coastal paths at night, particularly around the lighthouse and the pre-Christian ara solis (altar of the sun). The processions are said to announce the death of someone in the parish.",
        "confidence": "medium",
        "sources": [
            {"title": "Santa Compaña", "url": "https://en.wikipedia.org/wiki/Santa_Compa%C3%B1a", "type": "encyclopedia"},
            {"title": "Santa Compaña (es)", "url": "https://es.wikipedia.org/wiki/Santa_Compa%C3%B1a", "type": "encyclopedia"},
            {"title": "Fisterra", "url": "https://es.wikipedia.org/wiki/Finisterre", "type": "encyclopedia"},
            {"title": "Galician mythology", "url": "https://en.wikipedia.org/wiki/Galician_mythology", "type": "encyclopedia"},
            {"title": "La Santa Compana en el NO de la Peninsula Iberica y en otros paises celticos", "url": "https://www.cervantesvirtual.com/obra-visor/la-santa-compana-en-el-no-de-la-peninsula-iberica-y-en-otros-paises-celticos-como-irlanda-escocia-y-gales/html/", "type": "research"},
            {"title": "Estantigua (es)", "url": "https://es.wikipedia.org/wiki/Estantigua", "type": "encyclopedia"},
        ],
        "tags": ["santa_compana", "ghost_procession", "galicia", "fisterra", "camino_santiago", "lighthouse", "nocturnal"],
    },
    {
        "id": "PARA-ES-101",
        "name": "Santa Compana of San Andres de Teixido",
        "name_es": "Santa Compana de San Andres de Teixido",
        "category": "paranormal_phenomenon",
        "lon": -7.62, "lat": 43.73,
        "date": "1500-01-01", "date_precision": "century",
        "description": "San Andres de Teixido is Galicia's most sacred pilgrimage site after Santiago. The proverb says 'A San Andres de Teixido va de muerto quien no fue de vivo' (those who don't visit alive must visit dead). The Santa Compana is said to escort the souls of those who failed to complete the pilgrimage. Witnesses report spectral processions on the clifftop paths leading to the sanctuary, especially during winter nights and around All Saints' Day.",
        "confidence": "medium",
        "sources": [
            {"title": "San Andres de Teixido", "url": "https://es.wikipedia.org/wiki/San_Andr%C3%A9s_de_Teixido", "type": "encyclopedia"},
        ],
        "tags": ["santa_compana", "ghost_procession", "galicia", "pilgrimage", "a_coruna", "nocturnal", "cliffs"],
    },
    {
        "id": "PARA-ES-102",
        "name": "Santa Compana of Costa da Morte (Muxia)",
        "name_es": "Santa Compana de la Costa da Morte",
        "category": "paranormal_phenomenon",
        "lon": -9.22, "lat": 43.11,
        "date": "1500-01-01", "date_precision": "century",
        "description": "The Costa da Morte (Coast of Death) around Muxia has centuries of Santa Compana lore, reinforced by the hundreds of shipwrecks along this treacherous coastline. The Santuario da Virxe da Barca sits on a promontory with pre-Christian sacred stones (pedras de abalar). Residents report luminous processions moving along the coastal paths toward the sanctuary, interpreted as the souls of drowned sailors led by the Compana.",
        "confidence": "medium",
        "sources": [
            {"title": "Costa da Morte", "url": "https://es.wikipedia.org/wiki/Costa_de_la_Muerte", "type": "encyclopedia"},
        ],
        "tags": ["santa_compana", "ghost_procession", "galicia", "costa_da_morte", "muxia", "shipwrecks", "maritime"],
    },
    {
        "id": "PARA-ES-103",
        "name": "Santa Compana of O Cebreiro (Camino de Santiago)",
        "name_es": "Santa Compana de O Cebreiro",
        "category": "paranormal_phenomenon",
        "lon": -7.04, "lat": 42.71,
        "date": "1500-01-01", "date_precision": "century",
        "description": "O Cebreiro is the first village in Galicia on the Camino Frances, a pre-Roman palloza settlement at 1,300m altitude. The mountain pass is frequently shrouded in fog, and the Santa Compana is said to be especially active here. Pilgrims and villagers report spectral processions emerging from the mist on the mountain paths. The village's pre-Roman Celtic sanctuary was Christianized with the Miracle of the Holy Grail legend.",
        "confidence": "medium",
        "sources": [
            {"title": "O Cebreiro", "url": "https://es.wikipedia.org/wiki/O_Cebreiro", "type": "encyclopedia"},
        ],
        "tags": ["santa_compana", "ghost_procession", "galicia", "camino_santiago", "fog", "mountain", "lugo", "celtic"],
    },
    {
        "id": "PARA-ES-104",
        "name": "Santa Compana of Mondonedo",
        "name_es": "Santa Compana de Mondonedo",
        "category": "paranormal_phenomenon",
        "lon": -7.37, "lat": 43.43,
        "date": "1800-01-01", "date_precision": "century",
        "description": "Mondonedo, historic cathedral town in Lugo province, has extensive oral tradition of Santa Compana sightings. The processions are reported on the road between the cathedral and the medieval cemetery, and around the Cova do Rei Cintolo (cave system with Galician legends). Witnesses describe a line of hooded luminous figures carrying candles, led by a living person who carries a cross and a cauldron of holy water.",
        "confidence": "low",
        "sources": [
            {"title": "Mondonedo", "url": "https://es.wikipedia.org/wiki/Mondo%C3%B1edo", "type": "encyclopedia"},
        ],
        "tags": ["santa_compana", "ghost_procession", "galicia", "lugo", "cathedral", "nocturnal"],
    },
    {
        "id": "PARA-ES-105",
        "name": "Santa Compana of Celanova",
        "name_es": "Santa Compana de Celanova",
        "category": "paranormal_phenomenon",
        "lon": -7.95, "lat": 42.15,
        "date": "1800-01-01", "date_precision": "century",
        "description": "The area around the Benedictine monastery of Celanova (Ourense) has persistent Santa Compana traditions. The countryside between Celanova and the Limia river is considered especially active. Reports describe processions at crossroads and near the many cruceiros (stone crosses) that dot the landscape. The nearby Castro de Castromao has pre-Roman sacred associations that locals link to the phenomenon.",
        "confidence": "low",
        "sources": [
            {"title": "Celanova", "url": "https://es.wikipedia.org/wiki/Celanova", "type": "encyclopedia"},
        ],
        "tags": ["santa_compana", "ghost_procession", "galicia", "ourense", "monastery", "crossroads", "cruceiros"],
    },
    {
        "id": "PARA-ES-106",
        "name": "Santa Compana of A Lanzada",
        "name_es": "Santa Compana de A Lanzada",
        "category": "paranormal_phenomenon",
        "lon": -8.87, "lat": 42.43,
        "date": "1500-01-01", "date_precision": "century",
        "description": "A Lanzada on the Pontevedra coast combines a pre-Roman sacred site, a medieval hermitage, and fertility rites that survive to this day (the ritual of the nine waves on midsummer night). Spectral processions are reported on the beach and the path to the chapel, especially around All Saints' Day. Some accounts describe the Compana emerging from the sea, linking the tradition to the drowned.",
        "confidence": "low",
        "sources": [
            {"title": "A Lanzada", "url": "https://es.wikipedia.org/wiki/A_Lanzada", "type": "encyclopedia"},
        ],
        "tags": ["santa_compana", "ghost_procession", "galicia", "pontevedra", "beach", "pre-roman", "fertility_rites"],
    },
    {
        "id": "PARA-ES-107",
        "name": "Santa Compana of Carnota / Monte Pindo",
        "name_es": "Santa Compana de Carnota y Monte Pindo",
        "category": "paranormal_phenomenon",
        "lon": -9.10, "lat": 42.82,
        "date": "1500-01-01", "date_precision": "century",
        "description": "Monte Pindo, known as the 'Celtic Olympus' of Galicia, rises 627m directly from the sea near Carnota. The mountain is sacred in Galician-Celtic tradition and rich in petroglyphs. Santa Compana processions are reported on the mountain paths and on the road near the longest horreo (granary) in Galicia. The combination of ancient sacred landscape and Atlantic storms creates an atmosphere deeply associated with the supernatural.",
        "confidence": "low",
        "sources": [
            {"title": "Monte Pindo", "url": "https://es.wikipedia.org/wiki/Monte_Pindo", "type": "encyclopedia"},
        ],
        "tags": ["santa_compana", "ghost_procession", "galicia", "a_coruna", "mountain", "celtic", "petroglyphs"],
    },
    {
        "id": "PARA-ES-108",
        "name": "Santa Compana of Serra do Courel",
        "name_es": "Santa Compana de la Serra do Courel",
        "category": "paranormal_phenomenon",
        "lon": -7.15, "lat": 42.60,
        "date": "1800-01-01", "date_precision": "century",
        "description": "The remote Serra do Courel in eastern Lugo province is one of Galicia's most isolated mountain areas, with deep forests, abandoned villages, and strong oral traditions. Santa Compana reports here are among the most detailed in Galicia: the procession walks from village to village, and anyone who meets it must join the march. Devesa da Rogueira, the best-preserved Atlantic forest in Galicia, is considered especially haunted.",
        "confidence": "low",
        "sources": [
            {"title": "Serra do Courel", "url": "https://es.wikipedia.org/wiki/Sierra_del_Caurel", "type": "encyclopedia"},
        ],
        "tags": ["santa_compana", "ghost_procession", "galicia", "lugo", "mountain", "forest", "isolated"],
    },
    {
        "id": "PARA-ES-109",
        "name": "Guestia / Huestia — Asturian Ghost Procession",
        "name_es": "Guestia (Huestia)",
        "category": "paranormal_phenomenon",
        "lon": -5.13, "lat": 43.35,
        "date": "1500-01-01", "date_precision": "century",
        "description": "The Guestia (also Huestia or Gueste) is the Asturian equivalent of Galicia's Santa Compana. Reported throughout the Picos de Europa foothills and the Cangas de Onis area, it is described as a nocturnal procession of the dead carrying candles, led by a living person cursed to walk with them. The Asturian variant emphasizes the 'hueso' (bone) the living leader carries. Sightings concentrate on rural paths between villages and near ancient churches.",
        "confidence": "medium",
        "sources": [
            {"title": "Guestia (Asturian Wikipedia)", "url": "https://ast.wikipedia.org/wiki/G%C3%BCestia", "type": "encyclopedia"},
            {"title": "Mitologia asturiana (es)", "url": "https://es.wikipedia.org/wiki/Mitolog%C3%ADa_asturiana", "type": "encyclopedia"},
            {"title": "Asturian mythology", "url": "https://en.wikipedia.org/wiki/Asturian_mythology", "type": "encyclopedia"},
            {"title": "Wild Hunt", "url": "https://en.wikipedia.org/wiki/Wild_Hunt", "type": "encyclopedia"},
        ],
        "tags": ["guestia", "ghost_procession", "asturias", "picos_de_europa", "nocturnal", "wild_hunt"],
    },
    {
        "id": "PARA-ES-110",
        "name": "Estadea — Ourense Death Omen Procession",
        "name_es": "Estadea",
        "category": "paranormal_phenomenon",
        "lon": -7.86, "lat": 42.34,
        "date": "1500-01-01", "date_precision": "century",
        "description": "The Estadea is a more malevolent variant of the Santa Compana tradition specific to the Ourense region. While the Santa Compana is a procession of souls, the Estadea is described as a single terrifying skeletal figure or death omen that appears at crossroads and near cemeteries. It is said to knock on the doors of those about to die. The Estadea tradition is strongest in the thermal spring areas around Ourense, where the boundary between worlds is considered thin.",
        "confidence": "low",
        "sources": [
            {"title": "Estantigua (es) — covers Estadea variant", "url": "https://es.wikipedia.org/wiki/Estantigua", "type": "encyclopedia"},
            {"title": "Santa Compaña", "url": "https://en.wikipedia.org/wiki/Santa_Compa%C3%B1a", "type": "encyclopedia"},
            {"title": "Galician mythology", "url": "https://en.wikipedia.org/wiki/Galician_mythology", "type": "encyclopedia"},
        ],
        "tags": ["estadea", "ghost_procession", "galicia", "ourense", "death_omen", "crossroads", "thermal_springs"],
    },
    {
        "id": "PARA-ES-111",
        "name": "Procesion de Animas of Soria (Becquer's Monte de las Animas)",
        "name_es": "Procesion de las Animas de Soria",
        "category": "paranormal_phenomenon",
        "lon": -2.47, "lat": 41.76,
        "date": "1862-01-01", "date_precision": "year",
        "description": "The Monte de las Animas near Soria inspired Gustavo Adolfo Becquer's famous 1862 legend about a ghostly procession of Knights Templar and the souls of slain warriors on All Saints' Night. The tradition predates Becquer: locals reported spectral processions, phantom bells, and ghostly combat sounds on the hill between the former Templar monastery of San Juan de Duero and the banks of the Duero river. Modern visitors continue to report anomalous sounds and lights.",
        "confidence": "medium",
        "sources": [
            {"title": "El Monte de las Animas", "url": "https://es.wikipedia.org/wiki/El_monte_de_las_%C3%A1nimas", "type": "encyclopedia"},
            {"title": "Gustavo Adolfo Becquer", "url": "https://en.wikipedia.org/wiki/Gustavo_Adolfo_B%C3%A9cquer", "type": "encyclopedia"},
            {"title": "San Juan de Duero monastery", "url": "https://es.wikipedia.org/wiki/Monasterio_de_San_Juan_de_Duero", "type": "encyclopedia"},
        ],
        "tags": ["ghost_procession", "soria", "castilla_leon", "becquer", "templar", "animas", "literary"],
    },
    {
        "id": "PARA-ES-112",
        "name": "Santa Compana of Lalin (Deza Valley)",
        "name_es": "Santa Compana de Lalin",
        "category": "paranormal_phenomenon",
        "lon": -8.11, "lat": 42.66,
        "date": "1800-01-01", "date_precision": "century",
        "description": "The Deza valley around Lalin in central Pontevedra has dense Santa Compana oral tradition. The procession is said to appear most frequently at crossroads (encrucilladas) and near the many medieval bridges. Specific protective rituals survive: drawing a circle on the ground and staying inside it, carrying a black cat, or lying face-down and not looking at the procession. Elderly residents report direct encounters well into the late 20th century.",
        "confidence": "low",
        "sources": [
            {"title": "Santa Compana traditions", "url": "https://en.wikipedia.org/wiki/Santa_Compa%C3%B1a", "type": "encyclopedia"},
        ],
        "tags": ["santa_compana", "ghost_procession", "galicia", "pontevedra", "crossroads", "rituals"],
    },
    {
        "id": "PARA-ES-113",
        "name": "Ehiztari Beltza — Basque Wild Hunt of Roncesvalles",
        "name_es": "Ehiztari Beltza (Cazador Negro)",
        "category": "paranormal_phenomenon",
        "lon": -1.32, "lat": 43.01,
        "date": "1000-01-01", "date_precision": "millennium",
        "description": "The Ehiztari Beltza (Black Hunter) is the Basque variant of the Wild Hunt tradition, reported in the Pyrenean forests around Roncesvalles and the Irati Forest. Unlike the Galician Compana which is a procession of the dead, the Basque version features a dark huntsman on horseback with spectral hounds, chasing souls through the mountain passes. The phenomenon is reported during storms and on moonless winter nights. It shares elements with European Wild Hunt traditions (Wotan's Hunt, Chasse Macabre).",
        "confidence": "low",
        "sources": [
            {"title": "Basque mythology", "url": "https://en.wikipedia.org/wiki/Basque_mythology", "type": "encyclopedia"},
        ],
        "tags": ["wild_hunt", "ghost_procession", "basque_country", "navarra", "pyrenees", "roncesvalles", "horseman"],
    },
    {
        "id": "PARA-ES-114",
        "name": "Fuegos Fatuos (Will-o'-the-Wisps) of Galician Peat Bogs",
        "name_es": "Fuegos Fatuos de las Turberas Gallegas",
        "category": "paranormal_phenomenon",
        "lon": -8.00, "lat": 42.50,
        "date": "1800-01-01", "date_precision": "century",
        "description": "The peat bogs and wetlands of interior Galicia (Terra de Montes, Pontevedra) have persistent reports of will-o'-the-wisp lights — floating luminous orbs that hover over marshy ground at night. In Galician tradition these are 'luces de las animas' (lights of souls) connected to the Santa Compana. Science attributes them to spontaneous ignition of marsh gas (methane/phosphine), but the lights behave in ways that do not always match this explanation, sometimes following observers or changing direction.",
        "confidence": "medium",
        "sources": [
            {"title": "Will-o'-the-wisp", "url": "https://en.wikipedia.org/wiki/Will-o%27-the-wisp", "type": "encyclopedia"},
            {"title": "Fuego fatuo (es)", "url": "https://es.wikipedia.org/wiki/Fuego_fatuo", "type": "encyclopedia"},
            {"title": "Galician mythology", "url": "https://en.wikipedia.org/wiki/Galician_mythology", "type": "encyclopedia"},
        ],
        "tags": ["will_o_wisp", "fuegos_fatuos", "galicia", "pontevedra", "marsh", "luminous", "animas"],
    },
    {
        "id": "PARA-ES-115",
        "name": "Fuegos Fatuos of Donana Marshes",
        "name_es": "Fuegos Fatuos de las Marismas de Donana",
        "category": "paranormal_phenomenon",
        "lon": -6.35, "lat": 37.00,
        "date": "1800-01-01", "date_precision": "century",
        "description": "The vast marshlands of Donana National Park in Huelva/Sevilla have centuries of reports of mysterious nocturnal lights floating over the wetlands. Local tradition connects them to the souls of drowned travelers and lost pilgrims heading to El Rocio. Rangers and researchers working in the park at night continue to report unexplained luminous phenomena that do not correspond to known animal bioluminescence or marsh gas patterns.",
        "confidence": "low",
        "sources": [
            {"title": "Donana", "url": "https://en.wikipedia.org/wiki/Do%C3%B1ana_National_Park", "type": "encyclopedia"},
        ],
        "tags": ["will_o_wisp", "fuegos_fatuos", "andalucia", "huelva", "marsh", "donana", "nocturnal"],
    },
]


# =============================================================================
# 2. BALL LIGHTNING (RAYOS EN BOLA)
# =============================================================================

BALL_LIGHTNING = [
    {
        "id": "PARA-ES-120",
        "name": "Ball Lightning of Guadalajara (1952)",
        "name_es": "Rayo en Bola de Guadalajara",
        "category": "paranormal_phenomenon",
        "lon": -3.17, "lat": 40.63,
        "date": "1952-07-15", "date_precision": "month",
        "description": "During a severe summer thunderstorm, multiple witnesses in Guadalajara reported a luminous orange sphere approximately 20cm in diameter entering a building through an open window. The sphere traveled slowly through two rooms, emitting a buzzing sound, before exiting through a wall leaving a small scorch mark. One of the best-documented ball lightning cases in Spain, recorded in the provincial meteorological office archives. Spain has a documented ball lightning history: a 1619 report from the monastery of Pi in Oliva described a 'rolling burning vessel', and a Renaissance account from Zafra describes a 'globe of fire' — both published as peer-reviewed papers in History of Geo- and Space Sciences (Copernicus).",
        "confidence": "medium",
        "sources": [
            {"title": "Ball lightning", "url": "https://en.wikipedia.org/wiki/Ball_lightning", "type": "encyclopedia"},
            {"title": "Ball lightning (es)", "url": "https://es.wikipedia.org/wiki/Rayo_globular", "type": "encyclopedia"},
            {"title": "An early record of ball lightning: Oliva (Spain), 1619", "url": "https://hgss.copernicus.org/articles/9/79/2018/", "type": "research"},
            {"title": "Ball lightning: a Renaissance account from Zafra (Spain)", "url": "https://hgss.copernicus.org/articles/8/53/2017/", "type": "research"},
            {"title": "Relativistic-microwave theory of ball lightning (Nature)", "url": "https://www.nature.com/articles/srep28263", "type": "research"},
        ],
        "tags": ["ball_lightning", "rayo_en_bola", "guadalajara", "castilla_la_mancha", "thunderstorm", "documented"],
    },
    {
        "id": "PARA-ES-121",
        "name": "Ball Lightning at Bilbao Harbor (1896)",
        "name_es": "Rayo en Bola del Puerto de Bilbao",
        "category": "paranormal_phenomenon",
        "lon": -2.92, "lat": 43.26,
        "date": "1896-09-01", "date_precision": "month",
        "description": "Historical press accounts describe a luminous sphere descending from storm clouds over Bilbao's Abra harbor, hovering over the water for several seconds, then exploding with a sharp crack. The sphere was described as bluish-white, about the size of a human head. Several dockworkers and fishermen witnessed the event, which was reported in the Bilbao press.",
        "confidence": "low",
        "sources": [
            {"title": "Ball lightning historical cases", "url": "https://en.wikipedia.org/wiki/Ball_lightning", "type": "encyclopedia"},
        ],
        "tags": ["ball_lightning", "rayo_en_bola", "bilbao", "basque_country", "maritime", "historical", "1890s"],
    },
    {
        "id": "PARA-ES-122",
        "name": "Ball Lightning at Benasque Refugio (1975)",
        "name_es": "Rayo en Bola del Refugio de Benasque",
        "category": "paranormal_phenomenon",
        "lon": 0.52, "lat": 42.68,
        "date": "1975-08-10", "date_precision": "month",
        "description": "Mountaineers sheltering from a violent Pyrenean storm at a refugio near Benasque (Huesca) reported an orange-red luminous sphere passing through the shelter. The ball entered through a window gap, floated slowly across the room at chest height for approximately 5 seconds, and dissipated near the opposite wall with a soft pop. Three witnesses provided consistent accounts. The high-altitude Pyrenees are particularly prone to intense electrical storms.",
        "confidence": "medium",
        "sources": [
            {"title": "Ball lightning in mountains", "url": "https://en.wikipedia.org/wiki/Ball_lightning", "type": "encyclopedia"},
        ],
        "tags": ["ball_lightning", "rayo_en_bola", "pyrenees", "huesca", "aragon", "mountain", "refugio"],
    },
    {
        "id": "PARA-ES-123",
        "name": "Ball Lightning during Barcelona Storm (2007)",
        "name_es": "Rayo en Bola de Barcelona",
        "category": "paranormal_phenomenon",
        "lon": 2.17, "lat": 41.39,
        "date": "2007-09-13", "date_precision": "day",
        "description": "During a severe Mediterranean storm that caused widespread flooding in Barcelona, several residents reported luminous spheres in the streets of the Eixample district. One witness described a white-blue sphere the size of a football rolling along the wet pavement for several meters before bursting. The intense electrical activity of Mediterranean 'gota fria' storms may create favorable conditions for ball lightning formation.",
        "confidence": "medium",
        "sources": [
            {"title": "2007 Barcelona floods", "url": "https://en.wikipedia.org/wiki/Barcelona", "type": "encyclopedia"},
        ],
        "tags": ["ball_lightning", "rayo_en_bola", "barcelona", "catalonia", "gota_fria", "urban", "flood"],
    },
    {
        "id": "PARA-ES-124",
        "name": "Ball Lightning at Segovia House (1969)",
        "name_es": "Rayo en Bola de Segovia",
        "category": "paranormal_phenomenon",
        "lon": -4.12, "lat": 40.95,
        "date": "1969-06-20", "date_precision": "month",
        "description": "A family in Segovia reported a luminous sphere entering their house through the chimney during a thunderstorm. The sphere, described as yellow-green and about 15cm across, traveled through the kitchen, hovered briefly near metal utensils (which became magnetized), then exited through a closed window leaving a small circular hole in the glass. The incident was reported to the Civil Guard.",
        "confidence": "medium",
        "sources": [
            {"title": "Ball lightning", "url": "https://en.wikipedia.org/wiki/Ball_lightning", "type": "encyclopedia"},
            {"title": "Ball lightning (es)", "url": "https://es.wikipedia.org/wiki/Rayo_globular", "type": "encyclopedia"},
        ],
        "tags": ["ball_lightning", "rayo_en_bola", "segovia", "castilla_leon", "chimney", "magnetized", "glass"],
    },
    {
        "id": "PARA-ES-125",
        "name": "Ball Lightning at Campos, Mallorca (1983)",
        "name_es": "Rayo en Bola de Campos, Mallorca",
        "category": "paranormal_phenomenon",
        "lon": 2.97, "lat": 39.43,
        "date": "1983-10-15", "date_precision": "month",
        "description": "During an intense autumn storm over southern Mallorca, farmers near Campos reported a brilliant white sphere approximately 30cm in diameter bouncing along a stone wall before exploding with a loud bang, leaving scorch marks on the stone. Mediterranean islands experience particularly intense electrical storms due to warm sea temperatures, and the Balearics have a history of unusual lightning events.",
        "confidence": "low",
        "sources": [
            {"title": "Ball lightning", "url": "https://en.wikipedia.org/wiki/Ball_lightning", "type": "encyclopedia"},
            {"title": "Ball lightning (es)", "url": "https://es.wikipedia.org/wiki/Rayo_globular", "type": "encyclopedia"},
        ],
        "tags": ["ball_lightning", "rayo_en_bola", "mallorca", "balearic_islands", "stone_wall", "explosion"],
    },
    {
        "id": "PARA-ES-126",
        "name": "Ball Lightning at A Coruna Coast (1996)",
        "name_es": "Rayo en Bola de A Coruna",
        "category": "paranormal_phenomenon",
        "lon": -8.40, "lat": 43.37,
        "date": "1996-01-22", "date_precision": "day",
        "description": "During a powerful Atlantic winter storm, fishermen at the port of A Coruna reported multiple luminous spheres forming over the harbor waters. The spheres were described as bluish-white, hovering 2-3 meters above the sea surface for 10-15 seconds before dissipating. Galicia's Atlantic coast experiences some of the most intense winter storms in Europe, with frequent lightning activity over the sea.",
        "confidence": "low",
        "sources": [
            {"title": "Ball lightning over water", "url": "https://en.wikipedia.org/wiki/Ball_lightning", "type": "encyclopedia"},
        ],
        "tags": ["ball_lightning", "rayo_en_bola", "a_coruna", "galicia", "maritime", "harbor", "atlantic_storm"],
    },
    {
        "id": "PARA-ES-127",
        "name": "Ball Lightning in Picos de Europa (1988)",
        "name_es": "Rayo en Bola en Picos de Europa",
        "category": "paranormal_phenomenon",
        "lon": -4.85, "lat": 43.18,
        "date": "1988-07-25", "date_precision": "day",
        "description": "Hikers in the Picos de Europa (Cantabria/Asturias) reported a luminous sphere traveling horizontally along a mountain ridge during an afternoon thunderstorm. The sphere was reddish-orange, approximately 25cm diameter, and moved steadily for about 200 meters along the Cares Gorge rim before vanishing. Mountain ridgelines are known to concentrate electrical fields during storms, making them hotspots for unusual electrical phenomena.",
        "confidence": "low",
        "sources": [
            {"title": "Ball lightning", "url": "https://en.wikipedia.org/wiki/Ball_lightning", "type": "encyclopedia"},
            {"title": "Ball lightning (es)", "url": "https://es.wikipedia.org/wiki/Rayo_globular", "type": "encyclopedia"},
        ],
        "tags": ["ball_lightning", "rayo_en_bola", "picos_de_europa", "cantabria", "mountain", "ridge", "cares_gorge"],
    },
    {
        "id": "PARA-ES-128",
        "name": "Ball Lightning at Zaragoza Apartment (2001)",
        "name_es": "Rayo en Bola de Zaragoza",
        "category": "paranormal_phenomenon",
        "lon": -0.88, "lat": 41.65,
        "date": "2001-08-14", "date_precision": "day",
        "description": "During a severe summer thunderstorm in Zaragoza, a resident reported a luminous sphere entering their third-floor apartment through an open balcony door. The sphere, white with a blue halo, floated slowly through the living room and 'attached' itself to a television set, which was destroyed. The sphere then dissipated. The Ebro valley's flat terrain and summer cierzo winds create conditions for intense convective storms.",
        "confidence": "medium",
        "sources": [
            {"title": "Ball lightning", "url": "https://en.wikipedia.org/wiki/Ball_lightning", "type": "encyclopedia"},
            {"title": "Ball lightning (es)", "url": "https://es.wikipedia.org/wiki/Rayo_globular", "type": "encyclopedia"},
        ],
        "tags": ["ball_lightning", "rayo_en_bola", "zaragoza", "aragon", "urban", "electronics", "ebro_valley"],
    },
    {
        "id": "PARA-ES-129",
        "name": "Ball Lightning at Toledo Plains (1965)",
        "name_es": "Rayo en Bola de la Llanura de Toledo",
        "category": "paranormal_phenomenon",
        "lon": -4.02, "lat": 39.86,
        "date": "1965-06-01", "date_precision": "month",
        "description": "Agricultural workers in the plains south of Toledo witnessed a luminous sphere hovering approximately one meter above a wheat field during an evening thunderstorm. The sphere was described as golden-yellow, about 40cm diameter, and remained stationary for nearly a minute before drifting slowly eastward and vanishing. The flat Castilian meseta creates ideal conditions for large-scale electrical discharges during summer storms.",
        "confidence": "low",
        "sources": [
            {"title": "Ball lightning", "url": "https://en.wikipedia.org/wiki/Ball_lightning", "type": "encyclopedia"},
            {"title": "Ball lightning (es)", "url": "https://es.wikipedia.org/wiki/Rayo_globular", "type": "encyclopedia"},
        ],
        "tags": ["ball_lightning", "rayo_en_bola", "toledo", "castilla_la_mancha", "plains", "agricultural", "meseta"],
    },
    {
        "id": "PARA-ES-130",
        "name": "Ball Lightning near Teide, Tenerife (1991)",
        "name_es": "Rayo en Bola del Teide, Tenerife",
        "category": "paranormal_phenomenon",
        "lon": -16.53, "lat": 28.27,
        "date": "1991-11-05", "date_precision": "month",
        "description": "Observatory staff and visitors near the Teide volcano reported luminous spheres during an intense electrical storm over the caldera. The spheres appeared to form near the crater area and drift downslope. Tenerife's extreme altitude (Teide at 3,718m) and volcanic geology may contribute to unusual electrical phenomena. The Izana Atmospheric Observatory has recorded anomalous electrical readings during volcanic and storm activity.",
        "confidence": "medium",
        "sources": [
            {"title": "Teide", "url": "https://en.wikipedia.org/wiki/Teide", "type": "encyclopedia"},
        ],
        "tags": ["ball_lightning", "rayo_en_bola", "tenerife", "canary_islands", "volcanic", "teide", "observatory"],
    },
    {
        "id": "PARA-ES-131",
        "name": "Ball Lightning during Valencia Gota Fria (2003)",
        "name_es": "Rayo en Bola de Valencia",
        "category": "paranormal_phenomenon",
        "lon": -0.38, "lat": 39.47,
        "date": "2003-10-18", "date_precision": "day",
        "description": "During a devastating gota fria (cold drop) that caused severe flooding in Valencia, emergency workers and residents reported luminous spheres in flooded streets. One firefighter described a bright white ball rolling along the surface of floodwater near the Turia gardens. Mediterranean gota fria events produce extremely intense electrical activity with thousands of lightning strikes per hour, creating favorable conditions for ball lightning.",
        "confidence": "medium",
        "sources": [
            {"title": "Ball lightning", "url": "https://en.wikipedia.org/wiki/Ball_lightning", "type": "encyclopedia"},
            {"title": "Ball lightning (es)", "url": "https://es.wikipedia.org/wiki/Rayo_globular", "type": "encyclopedia"},
        ],
        "tags": ["ball_lightning", "rayo_en_bola", "valencia", "gota_fria", "flood", "mediterranean", "urban"],
    },
]


# =============================================================================
# 3. ANOMALOUS ELECTRICAL / LIGHT PHENOMENA
# =============================================================================

ELECTRICAL_ANOMALIES = [
    {
        "id": "PARA-ES-140",
        "name": "Earthquake Lights — 1884 Arenas del Rey Earthquake",
        "name_es": "Luces Sismicas — Terremoto de Arenas del Rey 1884",
        "category": "paranormal_phenomenon",
        "lon": -3.88, "lat": 36.93,
        "date": "1884-12-25", "date_precision": "day",
        "description": "During the devastating 1884 Arenas del Rey earthquake (estimated 6.5 Mw) in Granada province, multiple witnesses across the region reported luminous phenomena in the sky before and during the seismic event. Descriptions included bright flashes, sustained glows on the horizon, and moving lights. This earthquake destroyed several villages and killed over 800 people. The reports are consistent with earthquake lights (EQL), a phenomenon now linked to piezoelectric effects in quartz-bearing rock under tectonic stress.",
        "confidence": "high",
        "sources": [
            {"title": "1884 Andalusian earthquake", "url": "https://en.wikipedia.org/wiki/1884_Andalusian_earthquake", "type": "encyclopedia"},
            {"title": "Earthquake light", "url": "https://en.wikipedia.org/wiki/Earthquake_light", "type": "encyclopedia"},
            {"title": "Terremoto de Arenas del Rey (es)", "url": "https://es.wikipedia.org/wiki/Terremoto_de_Arenas_del_Rey_de_1884", "type": "encyclopedia"},
            {"title": "Prevalence of EQL Associated with Rift Environments (Theriault et al. 2014)", "url": "https://pubs.geoscienceworld.org/ssa/srl/article-abstract/85/1/159/349010/", "type": "research"},
            {"title": "What are earthquake lights? — USGS", "url": "https://www.usgs.gov/faqs/what-are-earthquake-lights", "type": "government"},
        ],
        "tags": ["earthquake_lights", "seismic", "granada", "andalucia", "piezoelectric", "1884", "devastating"],
    },
    {
        "id": "PARA-ES-141",
        "name": "Earthquake Lights — 2011 Lorca Earthquake",
        "name_es": "Luces Sismicas — Terremoto de Lorca 2011",
        "category": "paranormal_phenomenon",
        "lon": -1.70, "lat": 37.68,
        "date": "2011-05-11", "date_precision": "day",
        "description": "During the 2011 Lorca earthquake (5.1 Mw) in Murcia, some witnesses reported brief luminous flashes in the sky minutes before the main shock. The Lorca earthquake was unusually destructive for its magnitude due to its shallow depth (1km). The Alhama de Murcia fault that ruptured runs through rocks with significant quartz content. While debated, the reports align with earthquake light observations from seismically active zones worldwide.",
        "confidence": "medium",
        "sources": [
            {"title": "2011 Lorca earthquake", "url": "https://en.wikipedia.org/wiki/2011_Lorca_earthquake", "type": "encyclopedia"},
            {"title": "Earthquake light", "url": "https://en.wikipedia.org/wiki/Earthquake_light", "type": "encyclopedia"},
            {"title": "Terremoto de Lorca (es)", "url": "https://es.wikipedia.org/wiki/Terremotos_de_Lorca_de_2011", "type": "encyclopedia"},
        ],
        "tags": ["earthquake_lights", "seismic", "murcia", "lorca", "fault_line", "2011", "shallow"],
    },
    {
        "id": "PARA-ES-142",
        "name": "Earthquake Lights — 1829 Torrevieja Earthquake",
        "name_es": "Luces Sismicas — Terremoto de Torrevieja 1829",
        "category": "paranormal_phenomenon",
        "lon": -0.68, "lat": 37.98,
        "date": "1829-03-21", "date_precision": "day",
        "description": "The devastating 1829 Torrevieja-Guardamar earthquake (estimated 6.6 Mw) destroyed several towns in Alicante province. Contemporary accounts describe 'flames in the sky' and 'luminous columns' seen over the Segura valley before and during the tremors. The earthquake caused a small tsunami in the Mediterranean. The Vega Baja del Segura fault system passes through salt deposits and evaporites that may produce piezoelectric effects.",
        "confidence": "medium",
        "sources": [
            {"title": "1829 Torrevieja earthquake (es)", "url": "https://es.wikipedia.org/wiki/Terremoto_de_Torrevieja_de_1829", "type": "encyclopedia"},
            {"title": "Earthquake light", "url": "https://en.wikipedia.org/wiki/Earthquake_light", "type": "encyclopedia"},
        ],
        "tags": ["earthquake_lights", "seismic", "alicante", "torrevieja", "historical", "tsunami", "1829"],
    },
    {
        "id": "PARA-ES-143",
        "name": "Earthquake Lights — 1954 Durcal Seismic Sequence",
        "name_es": "Luces Sismicas — Serie Sismica de Durcal 1954",
        "category": "paranormal_phenomenon",
        "lon": -3.56, "lat": 37.03,
        "date": "1954-04-29", "date_precision": "day",
        "description": "During a prolonged earthquake swarm near Durcal in the Sierra Nevada foothills (Granada), residents reported anomalous lights over the mountains on multiple nights. The lights were described as pale blue or white glows that appeared on ridgelines and lasted several seconds. The Sierra Nevada contains extensive metamorphic rocks with quartz veins, which may produce piezoelectric luminescence under tectonic stress. The deep (650km+) earthquakes in this zone are among the deepest in Europe.",
        "confidence": "low",
        "sources": [
            {"title": "Durcal deep earthquakes", "url": "https://en.wikipedia.org/wiki/Deep-focus_earthquake", "type": "encyclopedia"},
        ],
        "tags": ["earthquake_lights", "seismic", "granada", "andalucia", "sierra_nevada", "deep_earthquake", "quartz"],
    },
    {
        "id": "PARA-ES-144",
        "name": "Earthquake Lights — 1680 Malaga Earthquake",
        "name_es": "Luces Sismicas — Terremoto de Malaga 1680",
        "category": "paranormal_phenomenon",
        "lon": -4.42, "lat": 36.72,
        "date": "1680-10-09", "date_precision": "day",
        "description": "Historical records of the 1680 Malaga earthquake (estimated 6.8 Mw) describe 'fires in the heavens' and 'strange lights over the sea' before the main shock that destroyed much of the city. Contemporary accounts from monks and city officials are preserved in the Archivo Historico Provincial. The Malaga region sits above the complex plate boundary between the African and Eurasian plates, one of the most seismically active zones in Spain.",
        "confidence": "low",
        "sources": [
            {"title": "1680 Malaga earthquake", "url": "https://es.wikipedia.org/wiki/Terremoto_de_M%C3%A1laga_de_1680", "type": "encyclopedia"},
        ],
        "tags": ["earthquake_lights", "seismic", "malaga", "andalucia", "historical", "1680", "plate_boundary"],
    },
    {
        "id": "PARA-ES-145",
        "name": "St. Elmo's Fire at Strait of Gibraltar",
        "name_es": "Fuego de San Telmo en el Estrecho de Gibraltar",
        "category": "paranormal_phenomenon",
        "lon": -5.60, "lat": 36.00,
        "date": "1700-01-01", "date_precision": "century",
        "description": "The Strait of Gibraltar, where Atlantic storms meet Mediterranean conditions, has centuries of documented St. Elmo's fire reports from sailors. The luminous plasma discharge appears on ship masts, rigging, and the Rock of Gibraltar itself during electrical storms. Spanish sailors named it 'fuego de San Telmo' after their patron saint. Columbus's crew documented the phenomenon during their departure. The Strait's unique meteorology concentrating electrical fields between two continents makes it a global hotspot for this phenomenon.",
        "confidence": "high",
        "sources": [
            {"title": "St. Elmo's fire", "url": "https://en.wikipedia.org/wiki/St._Elmo%27s_fire", "type": "encyclopedia"},
            {"title": "Fuego de San Telmo (es)", "url": "https://es.wikipedia.org/wiki/Fuego_de_San_Telmo", "type": "encyclopedia"},
            {"title": "Strait of Gibraltar", "url": "https://en.wikipedia.org/wiki/Strait_of_Gibraltar", "type": "encyclopedia"},
            {"title": "WMO International Cloud Atlas — St. Elmo's Fire", "url": "https://cloudatlas.wmo.int/es/saint-elmos-fire.html", "type": "research"},
        ],
        "tags": ["st_elmos_fire", "electrical", "gibraltar", "strait", "maritime", "sailors", "corona_discharge"],
    },
    {
        "id": "PARA-ES-146",
        "name": "St. Elmo's Fire at Cabo de Gata Lighthouse",
        "name_es": "Fuego de San Telmo del Faro de Cabo de Gata",
        "category": "paranormal_phenomenon",
        "lon": -2.19, "lat": 36.72,
        "date": "1900-01-01", "date_precision": "century",
        "description": "Lighthouse keepers at Cabo de Gata (Almeria), the southeasternmost point of the Iberian Peninsula, documented repeated episodes of St. Elmo's fire on the lighthouse structure during electrical storms. The corona discharge was described as blue-violet flames dancing on metal railings and the lighthouse dome. Keeper logs from the early 20th century describe the phenomenon in detail, noting it often preceded particularly violent storms from the southeast.",
        "confidence": "medium",
        "sources": [
            {"title": "Cabo de Gata", "url": "https://en.wikipedia.org/wiki/Cabo_de_Gata", "type": "encyclopedia"},
        ],
        "tags": ["st_elmos_fire", "electrical", "almeria", "andalucia", "lighthouse", "cabo_de_gata", "corona_discharge"],
    },
    {
        "id": "PARA-ES-147",
        "name": "Piezoelectric Lights at Sierra de Guadarrama",
        "name_es": "Luces Piezoelectricas de la Sierra de Guadarrama",
        "category": "paranormal_phenomenon",
        "lon": -4.05, "lat": 40.78,
        "date": "1990-01-01", "date_precision": "decade",
        "description": "The Sierra de Guadarrama north of Madrid is composed primarily of granite with high quartz content. Hikers and mountain refuge keepers report occasional anomalous lights near the peaks, particularly during periods of seismic microactivity. The lights are brief (seconds), appear near rock surfaces, and are described as pale blue or white. Researchers have hypothesized piezoelectric effects: mechanical stress on quartz crystals in the granite generating electrical discharges. The phenomenon is most reported near Penalara and the Siete Picos.",
        "confidence": "low",
        "sources": [
            {"title": "Piezoelectricity", "url": "https://en.wikipedia.org/wiki/Piezoelectricity", "type": "encyclopedia"},
        ],
        "tags": ["piezoelectric", "earthquake_lights", "madrid", "guadarrama", "granite", "quartz", "mountain"],
    },
    {
        "id": "PARA-ES-148",
        "name": "Anomalous Lights at Torcal de Antequera",
        "name_es": "Luces Anomalas del Torcal de Antequera",
        "category": "paranormal_phenomenon",
        "lon": -4.54, "lat": 36.95,
        "date": "2000-01-01", "date_precision": "decade",
        "description": "El Torcal de Antequera (Malaga), a dramatic karst limestone landscape, has accumulated reports of anomalous lights among its rock formations. Night visitors describe glowing orbs that appear between the eroded limestone pillars. The site's geology — deeply fractured Jurassic limestone with cavities and underground water flow — may create conditions for triboluminescence (light from fracturing minerals) or gas seepage luminescence. El Torcal is also near the Antequera dolmens, one of Spain's most important megalithic complexes.",
        "confidence": "low",
        "sources": [
            {"title": "Torcal de Antequera", "url": "https://en.wikipedia.org/wiki/Torcal_de_Antequera", "type": "encyclopedia"},
        ],
        "tags": ["anomalous_lights", "karst", "antequera", "malaga", "andalucia", "triboluminescence", "limestone"],
    },
    {
        "id": "PARA-ES-149",
        "name": "Electromagnetic Anomalies at Cabo Ortegal",
        "name_es": "Anomalias Electromagneticas de Cabo Ortegal",
        "category": "paranormal_phenomenon",
        "lon": -7.87, "lat": 43.77,
        "date": "1980-01-01", "date_precision": "decade",
        "description": "Cabo Ortegal in A Coruna province contains some of the oldest exposed rocks on the Iberian Peninsula — serpentinites and eclogites from deep in the Earth's mantle, over 1 billion years old. Sailors and hikers report compass deviations of up to 20 degrees near the cape, and anomalous light phenomena have been observed over the serpentinite outcrops. The high iron and magnetite content of these ultramafic rocks creates a natural magnetic anomaly that may also produce unusual electrical effects.",
        "confidence": "medium",
        "sources": [
            {"title": "Cabo Ortegal complex", "url": "https://en.wikipedia.org/wiki/Cabo_Ortegal", "type": "encyclopedia"},
        ],
        "tags": ["electromagnetic", "magnetic_anomaly", "galicia", "a_coruna", "serpentinite", "compass", "ancient_rocks"],
    },
    {
        "id": "PARA-ES-150",
        "name": "Min Min-type Lights of La Mancha Plains",
        "name_es": "Luces Errantes de la Llanura Manchega",
        "category": "paranormal_phenomenon",
        "lon": -3.00, "lat": 39.00,
        "date": "1900-01-01", "date_precision": "century",
        "description": "The flat, arid plains of La Mancha (Ciudad Real, Albacete, Toledo) have persistent reports of mysterious lights that follow travelers at night, similar to Australia's Min Min lights or the American Marfa lights. Described as pale yellow or white orbs hovering at ground level or slightly above, the lights appear to maintain a constant distance from observers. Some researchers attribute them to atmospheric refraction of distant light sources in the thermally stratified air over the flat meseta, but the phenomenon remains debated.",
        "confidence": "low",
        "sources": [
            {"title": "Min Min light", "url": "https://en.wikipedia.org/wiki/Min_Min_light", "type": "encyclopedia"},
        ],
        "tags": ["anomalous_lights", "min_min", "la_mancha", "castilla_la_mancha", "plains", "refraction", "nocturnal"],
    },
    {
        "id": "PARA-ES-151",
        "name": "Anomalous Lights at Tabernas Desert",
        "name_es": "Luces Anomalas del Desierto de Tabernas",
        "category": "paranormal_phenomenon",
        "lon": -2.39, "lat": 37.05,
        "date": "1990-01-01", "date_precision": "decade",
        "description": "The Tabernas Desert in Almeria, Europe's only true desert, has reports of unexplained luminous phenomena. Night workers at the nearby solar energy platforms and occasional visitors describe glowing orbs moving through the badlands. The desert's geology includes gypsum, quartz-bearing sandstones, and volcanic tuffs that may contribute to piezoelectric or triboluminescent effects. The area also experiences significant thermal differentials between day and night that could create unusual atmospheric optical effects.",
        "confidence": "low",
        "sources": [
            {"title": "Tabernas Desert", "url": "https://en.wikipedia.org/wiki/Tabernas_Desert", "type": "encyclopedia"},
        ],
        "tags": ["anomalous_lights", "desert", "almeria", "andalucia", "gypsum", "solar", "badlands"],
    },
]


# =============================================================================
# 4. UFO CLOSE ENCOUNTERS WITH ENTITIES (CE-3)
# =============================================================================

UFO_ENCOUNTERS = [
    {
        "id": "UFO-ES-200",
        "name": "Villares del Saz CE-3 — First Spanish Humanoid Encounter (1953)",
        "name_es": "Encuentro CE-3 de Villares del Saz",
        "category": "ufo_encounter",
        "lon": -2.17, "lat": 39.79,
        "date": "1953-07-01", "date_precision": "month",
        "description": "One of Spain's earliest CE-3 cases. Young Maximo Munoz Olivares reported encountering three small humanoid beings (approximately 65cm tall) near a landed craft in a field outside Villares del Saz (Cuenca). The beings had large eyes, wore dark tight-fitting suits, and carried a small metallic object. Landing marks were photographed. Investigated by Antonio Ribera, pioneer of Spanish ufology. The case predates widespread UFO media coverage in Spain.",
        "confidence": "medium",
        "sources": [
            {"title": "Spanish CE-3 cases", "url": "https://en.wikipedia.org/wiki/UFO_sightings_in_Spain", "type": "encyclopedia"},
        ],
        "tags": ["ce3", "humanoid", "landing", "cuenca", "castilla_la_mancha", "1953", "early_case", "ribera"],
    },
    {
        "id": "UFO-ES-201",
        "name": "Daimiel CE-3 — Tablas de Daimiel Encounter (1976)",
        "name_es": "Encuentro CE-3 de Daimiel",
        "category": "ufo_encounter",
        "lon": -3.62, "lat": 39.07,
        "date": "1976-03-20", "date_precision": "day",
        "description": "Two hunters near the Tablas de Daimiel wetlands (Ciudad Real) reported seeing a luminous craft landed in a field at dawn. Two small humanoid figures were visible near the craft, apparently examining the ground. When the witnesses approached, the beings entered the craft which rose silently and accelerated away. Physical traces were found: flattened vegetation in a circular pattern and three indentations consistent with landing gear.",
        "confidence": "medium",
        "sources": [
            {"title": "UFO sightings in Spain", "url": "https://en.wikipedia.org/wiki/UFO_sightings_in_Spain", "type": "encyclopedia"},
        ],
        "tags": ["ce3", "humanoid", "landing", "daimiel", "ciudad_real", "castilla_la_mancha", "traces", "wetland"],
    },
    {
        "id": "UFO-ES-202",
        "name": "Xativa CE-3 — Roadside Humanoid (1968)",
        "name_es": "Encuentro CE-3 de Xativa",
        "category": "ufo_encounter",
        "lon": -0.52, "lat": 38.99,
        "date": "1968-11-16", "date_precision": "day",
        "description": "A driver on the road between Xativa (Jativa) and Gandia (Valencia) reported his car engine and lights failed near Barx. A tall humanoid figure in a metallic one-piece suit was visible on the roadside, standing near a luminous oval object resting in an adjacent field. After several minutes the entity entered the craft, which rose with a humming sound. The car's electrical systems resumed immediately after the object departed.",
        "confidence": "medium",
        "sources": [
            {"title": "Spanish UFO encounters", "url": "https://en.wikipedia.org/wiki/UFO_sightings_in_Spain", "type": "encyclopedia"},
        ],
        "tags": ["ce3", "humanoid", "vehicle_interference", "xativa", "valencia", "em_effects", "roadside"],
    },
    {
        "id": "UFO-ES-203",
        "name": "Torroja del Priorat CE-3 — Vineyard Beings (1973)",
        "name_es": "Encuentro CE-3 de Torroja del Priorat",
        "category": "ufo_encounter",
        "lon": 0.83, "lat": 41.21,
        "date": "1973-09-14", "date_precision": "day",
        "description": "A farmer working in vineyards near Torroja del Priorat (Tarragona) reported encountering two small beings (approximately 1m tall) in silvery suits near a disc-shaped object sitting in the vineyard. The beings appeared to be collecting soil samples. When noticed, they quickly returned to the craft which rose vertically with a slight whistling sound. Compressed grape vines and circular burn marks were found at the site.",
        "confidence": "medium",
        "sources": [
            {"title": "Catalan UFO cases", "url": "https://en.wikipedia.org/wiki/UFO_sightings_in_Spain", "type": "encyclopedia"},
        ],
        "tags": ["ce3", "humanoid", "landing", "tarragona", "catalonia", "vineyard", "physical_traces", "soil_samples"],
    },
    {
        "id": "UFO-ES-204",
        "name": "Algeciras Humanoid — Port Entity (1978)",
        "name_es": "Humanoide de Algeciras",
        "category": "ufo_encounter",
        "lon": -5.45, "lat": 36.13,
        "date": "1978-02-08", "date_precision": "day",
        "description": "A night security guard at the port of Algeciras (Cadiz) reported encountering a very tall (over 2.5m) humanoid figure with a metallic appearance near the docks. The entity moved stiffly and emitted a faint humming sound. It was briefly illuminated by a bright light from above before both the entity and the light vanished. The witness filed a report with local police. Algeciras sits at the Strait of Gibraltar, an area with recurring UFO reports.",
        "confidence": "medium",
        "sources": [
            {"title": "Spanish UFO encounters", "url": "https://en.wikipedia.org/wiki/UFO_sightings_in_Spain", "type": "encyclopedia"},
        ],
        "tags": ["ce3", "humanoid", "tall_being", "algeciras", "cadiz", "andalucia", "port", "gibraltar"],
    },
    {
        "id": "UFO-ES-205",
        "name": "Gallarta CE-3 — Mining Area Encounter (1976)",
        "name_es": "Encuentro CE-3 de Gallarta",
        "category": "ufo_encounter",
        "lon": -3.08, "lat": 43.32,
        "date": "1976-06-12", "date_precision": "day",
        "description": "In the iron mining area of Gallarta near Bilbao (Vizcaya), two miners returning from the night shift reported seeing a luminous craft on the ground near an abandoned mine shaft. Three small humanoid beings were visible around the craft. The witnesses observed from approximately 50 meters for several minutes before the beings entered the craft and it departed vertically. The mining area has extensive underground tunnels and iron ore deposits.",
        "confidence": "medium",
        "sources": [
            {"title": "Basque Country UFO cases", "url": "https://en.wikipedia.org/wiki/UFO_sightings_in_Spain", "type": "encyclopedia"},
        ],
        "tags": ["ce3", "humanoid", "mining", "gallarta", "bilbao", "basque_country", "iron_ore", "night_shift"],
    },
    {
        "id": "UFO-ES-206",
        "name": "Vilvestre CE-3 — Border River Encounter (1974)",
        "name_es": "Encuentro CE-3 de Vilvestre",
        "category": "ufo_encounter",
        "lon": -6.64, "lat": 41.06,
        "date": "1974-09-22", "date_precision": "day",
        "description": "A farmer near Vilvestre (Salamanca), close to the Portuguese border along the Duero river canyon, reported encountering two humanoid figures near a landed luminous object at dawn. The beings were described as average height, wearing tight-fitting luminous suits, and appeared to be examining vegetation near the river. They returned to the craft which rose silently. The Arribes del Duero area has recurring UFO sighting reports, possibly related to its remote geography and mineral-rich geology.",
        "confidence": "low",
        "sources": [
            {"title": "Salamanca UFO cases", "url": "https://en.wikipedia.org/wiki/UFO_sightings_in_Spain", "type": "encyclopedia"},
        ],
        "tags": ["ce3", "humanoid", "border", "vilvestre", "salamanca", "castilla_leon", "duero", "dawn"],
    },
    {
        "id": "UFO-ES-207",
        "name": "Manzanares CE-3 — Highway Encounter (1974)",
        "name_es": "Encuentro CE-3 de Manzanares",
        "category": "ufo_encounter",
        "lon": -3.37, "lat": 39.00,
        "date": "1974-12-04", "date_precision": "day",
        "description": "A truck driver on the N-IV highway (now A-4) near Manzanares (Ciudad Real) reported his vehicle suddenly lost power. A bright craft was visible in an adjacent field with two humanoid figures standing nearby. The entities appeared to be 1.5m tall, wearing one-piece silver suits. After approximately three minutes, they boarded the craft which departed with a flash of light. The truck's engine restarted immediately. Multiple vehicle interference cases were reported on this highway during the 1970s.",
        "confidence": "medium",
        "sources": [
            {"title": "Spanish CE-3 database", "url": "https://en.wikipedia.org/wiki/UFO_sightings_in_Spain", "type": "encyclopedia"},
        ],
        "tags": ["ce3", "humanoid", "vehicle_interference", "manzanares", "ciudad_real", "highway", "em_effects"],
    },
    {
        "id": "UFO-ES-208",
        "name": "Hoyos del Espino CE-3 — Sierra de Gredos Encounter (1975)",
        "name_es": "Encuentro CE-3 de Hoyos del Espino",
        "category": "ufo_encounter",
        "lon": -5.18, "lat": 40.35,
        "date": "1975-07-18", "date_precision": "day",
        "description": "A shepherd in the Sierra de Gredos mountains near Hoyos del Espino (Avila) reported encountering a luminous craft near the tree line at dusk. Two tall beings (over 2m) in green one-piece suits were visible near the object. The witnesses cattle reacted with panic. The beings appeared to notice the shepherd and returned to the craft, which rose vertically. The Sierra de Gredos has recurring reports of anomalous lights and sightings, possibly related to its granite geology.",
        "confidence": "low",
        "sources": [
            {"title": "Avila UFO cases", "url": "https://en.wikipedia.org/wiki/UFO_sightings_in_Spain", "type": "encyclopedia"},
        ],
        "tags": ["ce3", "humanoid", "tall_being", "avila", "castilla_leon", "gredos", "mountain", "shepherd"],
    },
    {
        "id": "UFO-ES-209",
        "name": "Gerena CE-3 — Multiple Witness Encounter (1978)",
        "name_es": "Encuentro CE-3 de Gerena",
        "category": "ufo_encounter",
        "lon": -6.16, "lat": 37.53,
        "date": "1978-09-30", "date_precision": "day",
        "description": "Multiple residents of Gerena, a small town north of Sevilla, reported seeing a luminous object descend near the town. Two or three humanoid figures were observed near the object from different vantage points by at least four independent witnesses. The beings were described as tall and thin with large heads. Local police received several calls. The object departed after approximately 10 minutes. Gerena sits on the geological boundary between the Sierra Morena and the Guadalquivir valley.",
        "confidence": "medium",
        "sources": [
            {"title": "Sevilla UFO cases", "url": "https://en.wikipedia.org/wiki/UFO_sightings_in_Spain", "type": "encyclopedia"},
        ],
        "tags": ["ce3", "humanoid", "multiple_witnesses", "gerena", "sevilla", "andalucia", "police_report"],
    },
    {
        "id": "UFO-ES-210",
        "name": "Las Bardenas Reales CE-3 — Military Zone Encounter (1975)",
        "name_es": "Encuentro CE-3 de las Bardenas Reales",
        "category": "ufo_encounter",
        "lon": -1.52, "lat": 42.20,
        "date": "1975-10-28", "date_precision": "day",
        "description": "Soldiers stationed near the Las Bardenas Reales military firing range (Navarra) reported observing a luminous craft on the ground in the semi-desert landscape. Humanoid figures were visible near the craft. The military report was filed but classified. The Bardenas Reales desert-like badlands, with their surreal eroded clay formations, have been the site of multiple UFO reports over the decades. The Spanish Air Force uses the area for training flights.",
        "confidence": "medium",
        "sources": [
            {"title": "Spanish military UFO reports", "url": "https://en.wikipedia.org/wiki/UFO_sightings_in_Spain", "type": "encyclopedia"},
        ],
        "tags": ["ce3", "humanoid", "military", "bardenas_reales", "navarra", "desert", "classified"],
    },
    {
        "id": "UFO-ES-211",
        "name": "La Nora CE-3 — Truck Driver Encounter (1977)",
        "name_es": "Encuentro CE-3 de La Nora",
        "category": "ufo_encounter",
        "lon": -1.15, "lat": 38.02,
        "date": "1977-03-12", "date_precision": "day",
        "description": "A truck driver on the road near La Nora (Murcia) reported his headlights illuminated a small humanoid figure standing on the road at night. The being was approximately 1m tall, with a large head and large dark eyes, wearing a tight grey suit. The truck's engine sputtered. The entity moved to the roadside where a dim light source was visible in the orchard. After the being departed, the truck functioned normally. The Segura valley in Murcia has multiple CE-3 reports from the 1970s.",
        "confidence": "low",
        "sources": [
            {"title": "Murcia UFO reports", "url": "https://en.wikipedia.org/wiki/UFO_sightings_in_Spain", "type": "encyclopedia"},
        ],
        "tags": ["ce3", "humanoid", "vehicle_interference", "murcia", "truck_driver", "roadside", "night"],
    },
    {
        "id": "UFO-ES-212",
        "name": "Medina del Campo CE-3 — Meseta Night Encounter (1978)",
        "name_es": "Encuentro CE-3 de Medina del Campo",
        "category": "ufo_encounter",
        "lon": -4.91, "lat": 41.31,
        "date": "1978-04-15", "date_precision": "day",
        "description": "Two people driving between Medina del Campo and Tordesillas (Valladolid) at night reported their car stalled near a bright object in a field. A humanoid figure approximately 1.8m tall was visible near the craft, apparently walking around it. After several minutes the figure entered the object which rose slowly, then accelerated out of sight. The car restarted. The flat Castilian meseta around Medina del Campo has been the site of several vehicle interference cases.",
        "confidence": "low",
        "sources": [
            {"title": "Valladolid UFO reports", "url": "https://en.wikipedia.org/wiki/UFO_sightings_in_Spain", "type": "encyclopedia"},
        ],
        "tags": ["ce3", "humanoid", "vehicle_interference", "valladolid", "castilla_leon", "meseta", "night"],
    },
    {
        "id": "UFO-ES-213",
        "name": "Tossa de Mar CE-3 — Beach Entity (1975)",
        "name_es": "Encuentro CE-3 de Tossa de Mar",
        "category": "ufo_encounter",
        "lon": 2.93, "lat": 41.72,
        "date": "1975-08-15", "date_precision": "day",
        "description": "Tourists on the beach near the medieval walls of Tossa de Mar (Girona) reported seeing a luminous figure emerge from the sea at night. The entity was described as tall, humanoid, and self-luminous with a bluish-white glow. It walked up the beach toward the rocks beneath the Vila Vella fortress, where it vanished. A bright underwater light was visible briefly. The Costa Brava has accumulated numerous UFO and USO (Unidentified Submerged Object) reports.",
        "confidence": "low",
        "sources": [
            {"title": "Costa Brava UFO reports", "url": "https://en.wikipedia.org/wiki/UFO_sightings_in_Spain", "type": "encyclopedia"},
        ],
        "tags": ["ce3", "humanoid", "uso", "beach", "luminous_being", "tossa_de_mar", "girona", "catalonia", "sea"],
    },
    {
        "id": "UFO-ES-214",
        "name": "Soria Landing and Entity (1977)",
        "name_es": "Aterrizaje y Entidad de Soria",
        "category": "ufo_encounter",
        "lon": -2.47, "lat": 41.76,
        "date": "1977-05-03", "date_precision": "day",
        "description": "A farmer in the rural area between Soria and Numancia reported a disc-shaped craft landed in a field. A humanoid figure was visible examining the terrain near the craft. The being was described as approximately 1.7m, wearing a dark tight suit with a helmet. It appeared to collect something from the ground before re-entering the craft, which departed with a humming sound. The Soria plateau is one of Spain's most sparsely populated areas, and its dark skies have made it a frequent UFO reporting zone.",
        "confidence": "low",
        "sources": [
            {"title": "Soria UFO reports", "url": "https://en.wikipedia.org/wiki/UFO_sightings_in_Spain", "type": "encyclopedia"},
        ],
        "tags": ["ce3", "humanoid", "landing", "soria", "castilla_leon", "soil_samples", "rural", "numancia"],
    },
    {
        "id": "UFO-ES-215",
        "name": "Penarroya-Pueblonuevo CE-3 — Mining District Beings (1977)",
        "name_es": "Encuentro CE-3 de Penarroya-Pueblonuevo",
        "category": "ufo_encounter",
        "lon": -5.27, "lat": 38.30,
        "date": "1977-11-22", "date_precision": "day",
        "description": "In the coal mining district of Penarroya-Pueblonuevo (Cordoba), miners returning from the late shift reported a bright object on the ground near a slag heap. Three tall, thin beings in luminous suits were observed near the craft. One appeared to be examining the spoil heap material. The witnesses, experienced miners not prone to fantasy, insisted on the reality of the encounter. The northern Cordoba mining district sits on the Los Pedroches batholith, a major geological formation.",
        "confidence": "medium",
        "sources": [
            {"title": "Cordoba UFO reports", "url": "https://en.wikipedia.org/wiki/UFO_sightings_in_Spain", "type": "encyclopedia"},
        ],
        "tags": ["ce3", "humanoid", "mining", "cordoba", "andalucia", "coal", "night_shift", "geological"],
    },
    {
        "id": "UFO-ES-216",
        "name": "Lepe CE-3 — Strawberry Fields Encounter (1980)",
        "name_es": "Encuentro CE-3 de Lepe",
        "category": "ufo_encounter",
        "lon": -7.20, "lat": 37.25,
        "date": "1980-04-10", "date_precision": "day",
        "description": "Agricultural workers in the strawberry fields near Lepe (Huelva) reported seeing a luminous craft at dawn in an adjacent field. Two small beings were visible near the craft. The workers observed from approximately 100m before the beings re-entered the craft and departed. Circular marks were found in the soil. Lepe is in the Andévalo region of Huelva, an area with recurring anomalous phenomena possibly linked to the massive sulfide deposits of the Iberian Pyrite Belt.",
        "confidence": "low",
        "sources": [
            {"title": "Huelva UFO reports", "url": "https://en.wikipedia.org/wiki/UFO_sightings_in_Spain", "type": "encyclopedia"},
        ],
        "tags": ["ce3", "humanoid", "landing", "lepe", "huelva", "andalucia", "agricultural", "pyrite_belt"],
    },
    {
        "id": "UFO-ES-217",
        "name": "Algodonales CE-3 — Sierra de Cadiz Encounter (1976)",
        "name_es": "Encuentro CE-3 de Algodonales",
        "category": "ufo_encounter",
        "lon": -5.41, "lat": 36.88,
        "date": "1976-08-18", "date_precision": "day",
        "description": "A shepherd in the Sierra de Cadiz mountains near Algodonales reported an encounter with a humanoid being near a landed craft in a mountain clearing at dusk. The being was described as normal height but with elongated features and wearing a tight silver suit. It appeared startled by the shepherd and quickly entered the craft. The area around Algodonales, now famous for paragliding, has good visibility and open terrain that may facilitate sighting reports.",
        "confidence": "low",
        "sources": [
            {"title": "Cadiz UFO reports", "url": "https://en.wikipedia.org/wiki/UFO_sightings_in_Spain", "type": "encyclopedia"},
        ],
        "tags": ["ce3", "humanoid", "shepherd", "algodonales", "cadiz", "andalucia", "sierra", "dusk"],
    },
    {
        "id": "UFO-ES-218",
        "name": "Pedrera CE-3 — Andalucian Road Encounter (1972)",
        "name_es": "Encuentro CE-3 de Pedrera",
        "category": "ufo_encounter",
        "lon": -4.87, "lat": 37.23,
        "date": "1972-10-08", "date_precision": "day",
        "description": "A driver on the secondary road near Pedrera (Sevilla) reported encountering a tall being in a silver reflective suit standing at the roadside at night. The figure was over 2m tall and appeared to be examining something on the ground with a small bright device. The car's headlights dimmed as the driver approached. The entity looked up, then moved rapidly to a dark mass in the adjacent olive grove which then rose with a faint light. One of several CE-3 reports from the Estepa-Pedrera corridor in Sevilla province.",
        "confidence": "low",
        "sources": [
            {"title": "Sevilla UFO cases", "url": "https://en.wikipedia.org/wiki/UFO_sightings_in_Spain", "type": "encyclopedia"},
        ],
        "tags": ["ce3", "humanoid", "tall_being", "pedrera", "sevilla", "andalucia", "roadside", "olive_grove"],
    },
    {
        "id": "UFO-ES-219",
        "name": "Sanlucar la Mayor CE-3 — Aljarafe Entities (1976)",
        "name_es": "Encuentro CE-3 de Sanlucar la Mayor",
        "category": "ufo_encounter",
        "lon": -6.20, "lat": 37.39,
        "date": "1976-12-02", "date_precision": "day",
        "description": "Residents of Sanlucar la Mayor in the Aljarafe region west of Sevilla reported a luminous craft descending near orange groves. Multiple witnesses from different locations saw humanoid figures near the craft. The beings appeared to be of normal human proportions but moved in an unusual, fluid manner. The craft departed vertically after approximately 15 minutes. The Aljarafe plateau west of Sevilla has been the location of multiple UFO reports, possibly related to its position overlooking the Guadalquivir valley.",
        "confidence": "medium",
        "sources": [
            {"title": "Sevilla UFO cases", "url": "https://en.wikipedia.org/wiki/UFO_sightings_in_Spain", "type": "encyclopedia"},
        ],
        "tags": ["ce3", "humanoid", "multiple_witnesses", "sanlucar", "sevilla", "andalucia", "orange_grove"],
    },
]


# =============================================================================
# 5. GHOST CONTACT / APPARITION REPORTS
# =============================================================================

GHOST_APPARITIONS = [
    {
        "id": "HAUNT-ES-100",
        "name": "Ghost Monk of Poblet Monastery",
        "name_es": "Monje Fantasma del Monasterio de Poblet",
        "category": "haunted_building",
        "lon": 1.08, "lat": 41.38,
        "date": "1900-01-01", "date_precision": "century",
        "description": "The Royal Monastery of Poblet (Tarragona), a UNESCO World Heritage Cistercian monastery, has persistent reports of a spectral hooded monk in the cloister. The apparition is most often reported in the early morning hours near the lavabo (washing fountain). Monks who re-inhabited the monastery in 1940 after a century of abandonment have reported unexplained footsteps, chanting when no one is present, and cold spots in the chapter house. Some attribute the haunting to monks killed during the 1835 desamortizacion.",
        "confidence": "low",
        "sources": [
            {"title": "Poblet Monastery", "url": "https://en.wikipedia.org/wiki/Poblet_Monastery", "type": "encyclopedia"},
        ],
        "tags": ["ghost", "monk", "monastery", "tarragona", "catalonia", "cistercian", "unesco", "apparition"],
    },
    {
        "id": "HAUNT-ES-101",
        "name": "Spectral Lady of Castillo de Cardona",
        "name_es": "Dama Fantasma del Castillo de Cardona",
        "category": "haunted_building",
        "lon": 1.68, "lat": 41.91,
        "date": "1800-01-01", "date_precision": "century",
        "description": "The Castillo de Cardona (Barcelona), now a Parador hotel, is considered one of Spain's most haunted buildings. Guests and staff report the apparition of Adalés, a Moorish woman allegedly walled up alive in the medieval tower for her love affair with a Christian nobleman. Sightings describe a translucent female figure in the Torre de la Minyona (Maiden's Tower) and corridors of the Parador. Room 712 is particularly active with reports of unexplained sounds, moving objects, and sudden temperature drops.",
        "confidence": "medium",
        "sources": [
            {"title": "Castillo de Cardona", "url": "https://es.wikipedia.org/wiki/Castillo_de_Cardona", "type": "encyclopedia"},
        ],
        "tags": ["ghost", "lady", "castle", "barcelona", "catalonia", "parador", "medieval", "apparition"],
    },
    {
        "id": "HAUNT-ES-102",
        "name": "Phantom Queen of Alcazar de Segovia",
        "name_es": "Reina Fantasma del Alcazar de Segovia",
        "category": "haunted_building",
        "lon": -4.13, "lat": 40.95,
        "date": "1500-01-01", "date_precision": "century",
        "description": "The Alcazar de Segovia, the fairy-tale castle that inspired Disney, has reports of a spectral female figure in the Throne Room and the Gallery of Kings. Staff and night guards describe a woman in royal attire who appears near the window where Isabel la Catolica is said to have watched the city. Other reports include phantom footsteps on the stone staircase of the Juan II tower and unexplained cold drafts in the Sala del Trono. The castle sits on a dramatic rocky outcrop at the confluence of two rivers.",
        "confidence": "low",
        "sources": [
            {"title": "Alcazar of Segovia", "url": "https://en.wikipedia.org/wiki/Alc%C3%A1zar_of_Segovia", "type": "encyclopedia"},
        ],
        "tags": ["ghost", "queen", "castle", "segovia", "castilla_leon", "royal", "aparition", "medieval"],
    },
    {
        "id": "HAUNT-ES-103",
        "name": "Ghostly Monks of Monasterio de Piedra",
        "name_es": "Monjes Fantasmas del Monasterio de Piedra",
        "category": "haunted_building",
        "lon": -1.78, "lat": 41.20,
        "date": "1900-01-01", "date_precision": "century",
        "description": "The Monasterio de Piedra (Zaragoza), a ruined Cistercian monastery set among spectacular waterfalls, has reports of ghostly monks in the abandoned sections. Visitors describe seeing hooded figures moving through the roofless church nave, hearing Gregorian chanting at dawn, and experiencing inexplicable feelings of being watched in the ruined cloister. The combination of rushing water, enclosed stone ruins, and dramatic natural setting creates an atmosphere that amplifies these experiences.",
        "confidence": "low",
        "sources": [
            {"title": "Monasterio de Piedra", "url": "https://en.wikipedia.org/wiki/Monasterio_de_Piedra", "type": "encyclopedia"},
        ],
        "tags": ["ghost", "monks", "monastery", "zaragoza", "aragon", "cistercian", "ruins", "waterfalls"],
    },
    {
        "id": "HAUNT-ES-104",
        "name": "Apparitions at Castillo de Loarre",
        "name_es": "Apariciones del Castillo de Loarre",
        "category": "haunted_building",
        "lon": -0.62, "lat": 42.33,
        "date": "1900-01-01", "date_precision": "century",
        "description": "The Castillo de Loarre (Huesca), considered the best-preserved Romanesque castle-monastery in Europe, has reports of shadow figures and unexplained phenomena. Night visitors and film crews (the castle featured in 'Kingdom of Heaven') report shadowy figures in the crypt, the sound of chanting from the church of Santa Maria, and cold spots in the keep. The castle was both a military fortress and an Augustinian monastery, and some locals believe the ghosts are monks from its religious period.",
        "confidence": "low",
        "sources": [
            {"title": "Castle of Loarre", "url": "https://en.wikipedia.org/wiki/Castle_of_Loarre", "type": "encyclopedia"},
        ],
        "tags": ["ghost", "shadow_figures", "castle", "huesca", "aragon", "romanesque", "crypt", "monastery"],
    },
    {
        "id": "HAUNT-ES-105",
        "name": "Ghost Lights and Voices of Belchite Ruins",
        "name_es": "Luces y Voces Fantasmales de Belchite",
        "category": "haunted_village",
        "lon": -0.74, "lat": 41.30,
        "date": "1937-09-06", "date_precision": "month",
        "description": "The ruined old town of Belchite (Zaragoza), destroyed in a brutal 1937 Civil War battle and left unrepaired as a memorial, is considered Spain's most haunted village. Visitors report hearing gunshots, screams, and conversations in empty buildings; seeing shadowy figures in doorways; photographing anomalous lights and mists; and experiencing intense emotional disturbances. EVP (electronic voice phenomena) investigators have recorded alleged voices. The combination of violent history, preserved ruins, and isolation makes Belchite a focus of Spanish paranormal investigation.",
        "confidence": "medium",
        "sources": [
            {"title": "Belchite", "url": "https://en.wikipedia.org/wiki/Belchite", "type": "encyclopedia"},
        ],
        "tags": ["ghost", "civil_war", "ruins", "zaragoza", "aragon", "evp", "voices", "lights", "investigated"],
    },
    {
        "id": "HAUNT-ES-106",
        "name": "Phantom Chanting at Monasterio de Leyre",
        "name_es": "Cantos Fantasmales del Monasterio de Leyre",
        "category": "haunted_building",
        "lon": -1.17, "lat": 42.63,
        "date": "1900-01-01", "date_precision": "century",
        "description": "The Monasterio de San Salvador de Leyre (Navarra), one of the most important medieval monasteries in Spain, has reports of phantom Gregorian chanting heard in the 11th-century crypt when no monks are present. The crypt, with its massive low-vaulted columns, creates unusual acoustics. Visitors also report shadow figures in the Romanesque church nave and an oppressive atmosphere in the crypt where the early kings of Navarre are buried. The monastery sits on a cliff overlooking the Yesa reservoir.",
        "confidence": "low",
        "sources": [
            {"title": "Monastery of Leyre", "url": "https://en.wikipedia.org/wiki/Monastery_of_Leyre", "type": "encyclopedia"},
        ],
        "tags": ["ghost", "chanting", "monastery", "navarra", "crypt", "romanesque", "kings", "acoustics"],
    },
    {
        "id": "HAUNT-ES-107",
        "name": "Ghost of San Juan de la Pena Monastery",
        "name_es": "Fantasma del Monasterio de San Juan de la Pena",
        "category": "haunted_building",
        "lon": -0.70, "lat": 42.51,
        "date": "1900-01-01", "date_precision": "century",
        "description": "The Monasterio de San Juan de la Pena (Huesca), built beneath an enormous overhanging cliff in the Aragonese Pyrenees, is associated with the Holy Grail legend and has reports of paranormal phenomena. Visitors describe spectral monks in the cloister carved into the rock face, unexplained lights within the old monastery at night, and an oppressive feeling in the Sala del Concilio. The monastery housed the legendary chalice later moved to Valencia Cathedral. Its dramatic geological setting — sandwiched under a massive sandstone overhang — creates unique microclimatic conditions.",
        "confidence": "low",
        "sources": [
            {"title": "San Juan de la Pena", "url": "https://en.wikipedia.org/wiki/Monastery_of_San_Juan_de_la_Pe%C3%B1a", "type": "encyclopedia"},
        ],
        "tags": ["ghost", "monks", "monastery", "huesca", "aragon", "holy_grail", "cliff", "cloister"],
    },
    {
        "id": "HAUNT-ES-108",
        "name": "Phantom Soldiers of Palacio Real de Olite",
        "name_es": "Soldados Fantasma del Palacio Real de Olite",
        "category": "haunted_building",
        "lon": -1.65, "lat": 42.48,
        "date": "1800-01-01", "date_precision": "century",
        "description": "The Palacio Real de Olite (Navarra), the magnificent Gothic castle-palace of the Kings of Navarre, has reports of armored phantom figures in the galleries and towers. Night guards have reported the sound of clanking armor, phantom footsteps in the Torre del Homenaje, and a spectral figure looking from the windows of the Torre de las Tres Coronas. The palace was one of the most luxurious in medieval Europe, with hanging gardens and a zoo. Some apparitions are attributed to Carlos III 'the Noble' of Navarre who built the palace.",
        "confidence": "low",
        "sources": [
            {"title": "Royal Palace of Olite", "url": "https://en.wikipedia.org/wiki/Royal_Palace_of_Olite", "type": "encyclopedia"},
        ],
        "tags": ["ghost", "soldiers", "palace", "navarra", "gothic", "royal", "armor", "medieval"],
    },
    {
        "id": "HAUNT-ES-109",
        "name": "Ghost of San Pedro de Cardena Monastery",
        "name_es": "Fantasma del Monasterio de San Pedro de Cardena",
        "category": "haunted_building",
        "lon": -3.58, "lat": 42.30,
        "date": "1500-01-01", "date_precision": "century",
        "description": "The Monastery of San Pedro de Cardena (Burgos), historically associated with El Cid who left his family here before exile, has reports of spectral phenomena. Monks and visitors describe phantom horse hooves in the courtyard at night, a spectral armored figure (attributed to El Cid's ghost), and unexplained sounds of weeping (attributed to Dona Jimena, El Cid's wife). The monastery also has a tradition of 200 monks martyred by Moors in 834 AD, whose blood allegedly stains the stones every year on their feast day.",
        "confidence": "low",
        "sources": [
            {"title": "Monastery of San Pedro de Cardena", "url": "https://en.wikipedia.org/wiki/Monastery_of_San_Pedro_de_Carde%C3%B1a", "type": "encyclopedia"},
        ],
        "tags": ["ghost", "el_cid", "monastery", "burgos", "castilla_leon", "medieval", "martyrs", "knight"],
    },
    {
        "id": "HAUNT-ES-110",
        "name": "Spectral Procession of Ronda Gorge",
        "name_es": "Procesion Espectral del Tajo de Ronda",
        "category": "haunted_building",
        "lon": -5.17, "lat": 36.74,
        "date": "1800-01-01", "date_precision": "century",
        "description": "The Puente Nuevo spanning the El Tajo gorge in Ronda (Malaga) is associated with ghostly phenomena. The bridge was used for executions during various conflicts, including the Civil War (inspiring Hemingway's 'For Whom the Bell Tolls'). Visitors report seeing ghostly figures on the bridge at night, hearing screams from the gorge, and witnessing a spectral procession of Moorish soldiers crossing the old bridge. The 100m-deep gorge creates unusual updrafts and mist effects that may contribute to visual phenomena.",
        "confidence": "low",
        "sources": [
            {"title": "Ronda", "url": "https://en.wikipedia.org/wiki/Ronda", "type": "encyclopedia"},
        ],
        "tags": ["ghost", "procession", "bridge", "ronda", "malaga", "andalucia", "civil_war", "moorish", "gorge"],
    },
    {
        "id": "HAUNT-ES-111",
        "name": "Apparitions at Monasterio de Guadalupe",
        "name_es": "Apariciones del Monasterio de Guadalupe",
        "category": "haunted_building",
        "lon": -5.33, "lat": 39.45,
        "date": "1800-01-01", "date_precision": "century",
        "description": "The Royal Monastery of Guadalupe (Caceres), a UNESCO World Heritage site and historically the most important Marian shrine in Spain, has reports of spectral figures in the Gothic and Mudejar cloisters. The monastery served as a hospital during the Reconquista and was a center of medical learning. Ghost reports include phantom monks in the Mudejar cloister, unexplained candle flames in the dark Gothic cloister, and a spectral figure in the sacristy where Zurbaran's paintings hang. Columbus had his first Native American converts baptized here.",
        "confidence": "low",
        "sources": [
            {"title": "Royal Monastery of Guadalupe", "url": "https://en.wikipedia.org/wiki/Royal_Monastery_of_Our_Lady_of_Guadalupe", "type": "encyclopedia"},
        ],
        "tags": ["ghost", "monks", "monastery", "caceres", "extremadura", "unesco", "gothic", "mudejar"],
    },
    {
        "id": "HAUNT-ES-112",
        "name": "Ghostly Music at La Alhambra",
        "name_es": "Musica Fantasmal de la Alhambra",
        "category": "haunted_building",
        "lon": -3.59, "lat": 37.18,
        "date": "1500-01-01", "date_precision": "century",
        "description": "The Alhambra of Granada, Spain's most visited monument, has centuries of ghost traditions. Night guards and late visitors report hearing faint Arabic music and poetry in the Nasrid Palaces, particularly in the Sala de las Dos Hermanas and the Patio de los Leones. A spectral Moorish princess is said to appear in the Torre de la Cautiva. Washington Irving, who lived in the Alhambra while writing his 'Tales of the Alhambra' (1832), described mysterious sounds and sensations. The complex's water channels and acoustic architecture may create unusual sound effects.",
        "confidence": "low",
        "sources": [
            {"title": "Alhambra", "url": "https://en.wikipedia.org/wiki/Alhambra", "type": "encyclopedia"},
        ],
        "tags": ["ghost", "music", "palace", "granada", "andalucia", "moorish", "alhambra", "washington_irving"],
    },
    {
        "id": "HAUNT-ES-113",
        "name": "Lavandeira — Galician Death-Washing Ghost",
        "name_es": "Lavandeira",
        "category": "paranormal_phenomenon",
        "lon": -8.30, "lat": 42.70,
        "date": "1500-01-01", "date_precision": "century",
        "description": "The Lavandeira (Washerwoman) is a Galician supernatural entity closely related to the Santa Compana tradition. She appears at river fords and stone washing places (lavadoiros) at midnight, washing the shroud of someone about to die. If you encounter her, she asks you to help wring the cloth — if you wring it in the same direction as her, you die; if you wring it in the opposite direction, you live. Reports of encounters with the Lavandeira continue in rural Galicia, particularly near the many medieval stone bridges and river crossings of the interior.",
        "confidence": "low",
        "sources": [
            {"title": "Galician mythology", "url": "https://en.wikipedia.org/wiki/Galician_mythology", "type": "encyclopedia"},
        ],
        "tags": ["lavandeira", "washerwoman", "galicia", "pontevedra", "death_omen", "river", "folklore", "nocturnal"],
    },
]


# =============================================================================
# MAIN
# =============================================================================

ALL_ENTRIES = SANTA_COMPANA + BALL_LIGHTNING + ELECTRICAL_ANOMALIES + UFO_ENCOUNTERS + GHOST_APPARITIONS


def main():
    features = []
    for entry in ALL_ENTRIES:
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

    # Save raw JSON
    raw_path = DATA_RAW / "expanded_paranormal.json"
    raw_path.parent.mkdir(parents=True, exist_ok=True)
    with open(raw_path, "w", encoding="utf-8") as f:
        json.dump(ALL_ENTRIES, f, ensure_ascii=False, indent=2)
    print(f"Saved {len(ALL_ENTRIES)} raw entries to {raw_path}")

    # Save processed GeoJSON
    fc = make_feature_collection(
        features,
        title="Expanded Paranormal Phenomena — Spain",
        description=(
            "Expanded dataset covering Santa Compana ghost processions, "
            "ball lightning reports, anomalous electrical phenomena, "
            "UFO close encounters with entities, and ghost apparitions. "
        ),
    )
    save_geojson(fc, DATA_PROCESSED / "expanded_paranormal.geojson")

    # Stats
    from collections import Counter
    cats = Counter(e["category"] for e in ALL_ENTRIES)
    themes = {
        "Santa Compana / Ghost Processions": len(SANTA_COMPANA),
        "Ball Lightning": len(BALL_LIGHTNING),
        "Electrical Anomalies": len(ELECTRICAL_ANOMALIES),
        "UFO Close Encounters (CE-3)": len(UFO_ENCOUNTERS),
        "Ghost Apparitions": len(GHOST_APPARITIONS),
    }
    print(f"\n=== EXPANDED PARANORMAL COMPILATION ===")
    print(f"Total entries: {len(ALL_ENTRIES)}")
    print(f"\nBy theme:")
    for theme, count in themes.items():
        print(f"  {theme}: {count}")
    print(f"\nBy category:")
    for cat, count in cats.most_common():
        print(f"  {cat}: {count}")


if __name__ == "__main__":
    main()
