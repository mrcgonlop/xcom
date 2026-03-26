"""
Layer 4: Abandoned & Military Sites in Spain.

Categories:
  - abandoned_building: Iconic large derelict structures (hospitals, factories, hotels, asylums)
  - abandoned_village: Ghost towns and depopulated settlements (Espana vacia)
  - civil_war_fortification: Spanish Civil War bunkers, trenches, and defensive lines
  - military_base: Active or decommissioned military installations
  - underground_facility: Tunnels, shelters, and underground infrastructure
  - abandoned_mine: Derelict mining complexes and industrial archaeology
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
# 1. ABANDONED BUILDINGS — Iconic large derelict structures
# =============================================================================

ABANDONED_BUILDINGS = [
    {
        "id": "ABAN-ES-001",
        "name": "Sanatorio de la Marina (Los Molinos TB Hospital)",
        "name_es": "Sanatorio de la Marina, Los Molinos",
        "category": "abandoned_building",
        "lon": -4.10, "lat": 40.63,
        "date": "1943-01-01", "date_precision": "year",
        "description": "A massive tuberculosis sanatorium built in 1943 in the Sierra de Guadarrama near Los Molinos (Madrid). Designed by architect Eduardo Torroja, the complex features a striking rationalist design with long gallery wings for sun therapy. Closed in the 1980s when TB treatment shifted to antibiotics. Now a sprawling ruin with collapsed roofs, graffiti-covered wards, and overgrown gardens. One of Madrid's most visited urbex locations. The building sits at 1,100m altitude with views across the sierra.",
        "confidence": "high",
        "sources": [
            {"title": "Sanatorio de la Marina", "url": "https://es.wikipedia.org/wiki/Sanatorio_de_la_Marina", "type": "encyclopedia"},
        ],
        "tags": ["hospital", "tuberculosis", "sanatorium", "madrid", "sierra_guadarrama", "urbex", "rationalist"],
    },
    {
        "id": "ABAN-ES-002",
        "name": "Hospital del Torax (Terrassa TB Sanatorium)",
        "name_es": "Hospital del Torax, Terrassa",
        "category": "abandoned_building",
        "lon": 2.02, "lat": 41.57,
        "date": "1952-01-01", "date_precision": "year",
        "description": "A massive tuberculosis hospital built in 1952 on a hilltop in Terrassa (Barcelona), designed to accommodate 1,000 patients. The enormous complex features Art Deco and modernist elements with long sun-gallery wings. Closed in 1997, it became one of Spain's most famous abandoned buildings and a paranormal investigation hotspot. Shadow figures, EVP recordings, and unexplained sounds have been reported by investigators including the TV show Cuarto Milenio. Partially demolished in 2020, some wings survive.",
        "confidence": "high",
        "sources": [
            {"title": "Hospital del Torax", "url": "https://es.wikipedia.org/wiki/Hospital_del_T%C3%B3rax_de_Terrassa", "type": "encyclopedia"},
        ],
        "tags": ["hospital", "tuberculosis", "sanatorium", "barcelona", "catalonia", "urbex", "paranormal", "art_deco"],
    },
    {
        "id": "ABAN-ES-003",
        "name": "Preventorio de Aguas de Busot",
        "name_es": "Preventorio de Aguas de Busot",
        "category": "abandoned_building",
        "lon": -0.41, "lat": 38.49,
        "date": "1935-01-01", "date_precision": "year",
        "description": "A colossal Art Deco sanatorium built in 1935 as a children's tuberculosis preventorium near Busot (Alicante). The massive building dominates a hillside with its distinctive central tower and long symmetrical wings. It operated as a hospital, then a military facility, then an orphanage before being abandoned in the 1980s. The enormous empty building with its grand staircase, faded tile work, and echoing corridors is one of Spain's most photogenic ruins.",
        "confidence": "high",
        "sources": [
            {"title": "Preventorio de Aguas de Busot", "url": "https://es.wikipedia.org/wiki/Preventorio_de_Aguas_de_Busot", "type": "encyclopedia"},
        ],
        "tags": ["hospital", "tuberculosis", "preventorium", "alicante", "valencia", "art_deco", "children", "urbex"],
    },
    {
        "id": "ABAN-ES-004",
        "name": "Hotel Salto del Roldan (Abandoned Luxury Hotel)",
        "name_es": "Hotel Salto del Roldan",
        "category": "abandoned_building",
        "lon": -0.33, "lat": 42.17,
        "date": "1965-01-01", "date_precision": "decade",
        "description": "An ambitious luxury hotel built in the 1960s beneath the dramatic twin rock pinnacles of Salto de Roldan near Huesca (Aragon). The modernist concrete complex was designed to attract tourism to the Pyrenean foothills but never achieved commercial viability. Abandoned within a decade, the hotel has slowly been reclaimed by vegetation. Its dramatic setting between 300m-high rock towers, already a site of paranormal reports, makes it one of Spain's most atmospheric ruins.",
        "confidence": "medium",
        "sources": [
            {"title": "Salto de Roldan", "url": "https://es.wikipedia.org/wiki/Salto_de_Rold%C3%A1n", "type": "encyclopedia"},
        ],
        "tags": ["hotel", "luxury", "huesca", "aragon", "pyrenees", "modernist", "urbex", "dramatic_setting"],
    },
    {
        "id": "ABAN-ES-005",
        "name": "Cortijo Jurado (Haunted Estate, Malaga)",
        "name_es": "Cortijo Jurado",
        "category": "abandoned_building",
        "lon": -4.56, "lat": 36.77,
        "date": "1850-01-01", "date_precision": "decade",
        "description": "A grand 19th-century estate near Campanillas (Malaga), considered the most haunted building in Andalucia. The large white cortijo with its tower and extensive outbuildings has been abandoned for decades. Local legend associates it with disappearances of young women, Satanic rituals, and the aristocratic Heredia family. Paranormal investigators report cold spots, EVP recordings, shadow figures, and a pervasive sense of dread. The estate has been featured on numerous Spanish paranormal TV shows.",
        "confidence": "high",
        "sources": [
            {"title": "Cortijo Jurado", "url": "https://es.wikipedia.org/wiki/Cortijo_Jurado", "type": "encyclopedia"},
        ],
        "tags": ["estate", "haunted", "malaga", "andalucia", "paranormal", "19th_century", "investigated"],
    },
    {
        "id": "ABAN-ES-006",
        "name": "Fabrica de Armas de Toledo (Arms Factory Complex)",
        "name_es": "Fabrica de Armas de Toledo",
        "category": "abandoned_building",
        "lon": -4.03, "lat": 39.86,
        "date": "1780-01-01", "date_precision": "decade",
        "description": "A vast 18th-century royal arms factory on the banks of the Tagus river in Toledo. Founded by Charles III in 1780, the neoclassical complex produced swords, bayonets, and later munitions for the Spanish military for over 200 years. Much of the complex was abandoned when production ceased. Parts have been converted to university use, but extensive industrial buildings, waterworks, and underground channels remain derelict. A remarkable example of Spanish military-industrial heritage.",
        "confidence": "high",
        "sources": [
            {"title": "Fabrica de Armas de Toledo", "url": "https://es.wikipedia.org/wiki/F%C3%A1brica_de_Armas_de_Toledo", "type": "encyclopedia"},
        ],
        "tags": ["factory", "military", "arms", "toledo", "castilla_la_mancha", "neoclassical", "industrial", "tagus_river"],
    },
    {
        "id": "ABAN-ES-007",
        "name": "Estacion Internacional de Canfranc",
        "name_es": "Estacion Internacional de Canfranc",
        "category": "abandoned_building",
        "lon": -0.52, "lat": 42.75,
        "date": "1928-01-01", "date_precision": "year",
        "description": "One of Europe's grandest railway stations, built in 1928 at the Spanish-French Pyrenean border crossing. The 241m-long monumental facade — larger than most palaces — served the now-closed Canfranc international railway line. The station played a role in WWII as a route for refugees fleeing Nazi occupation, and was used for gold smuggling. After a fire and the collapse of a bridge on the French side in 1970, the international service ceased. The magnificent building stood empty for decades, becoming an icon of Spain's abandoned heritage. Currently under partial restoration as a luxury hotel.",
        "confidence": "high",
        "sources": [
            {"title": "Canfranc International railway station", "url": "https://en.wikipedia.org/wiki/Canfranc_International_railway_station", "type": "encyclopedia"},
        ],
        "tags": ["railway", "station", "canfranc", "huesca", "aragon", "pyrenees", "wwii", "monumental", "border"],
    },
    {
        "id": "ABAN-ES-008",
        "name": "Sanatorio de Agramonte (Sierra Norte TB Hospital)",
        "name_es": "Sanatorio de Agramonte",
        "category": "abandoned_building",
        "lon": -3.60, "lat": 40.96,
        "date": "1920-01-01", "date_precision": "decade",
        "description": "A tuberculosis sanatorium in the Sierra Norte of Madrid, near Agramonte. Built in the early 20th century in a secluded mountain setting for TB isolation, the complex includes pavilions, a chapel, and extensive grounds. Abandoned since the 1970s, the buildings are in advanced decay. Trees grow through the wards, and the chapel retains fragments of religious art. One of several TB sanatoriums built in Spain's mountain regions that now stand as monuments to the eradication of the disease.",
        "confidence": "medium",
        "sources": [
            {"title": "TB sanatoriums in Spain", "url": "https://es.wikipedia.org/wiki/Sanatorio_antituberculoso", "type": "encyclopedia"},
        ],
        "tags": ["hospital", "tuberculosis", "sanatorium", "madrid", "sierra_norte", "mountain", "chapel"],
    },
    {
        "id": "ABAN-ES-009",
        "name": "Balneario de Valdelateja (Abandoned Spa Hotel)",
        "name_es": "Balneario de Valdelateja",
        "category": "abandoned_building",
        "lon": -3.67, "lat": 42.72,
        "date": "1880-01-01", "date_precision": "decade",
        "description": "A grand 19th-century spa hotel in the Rudrón river canyon (Burgos), built to exploit thermal springs. The elegant stone building with its arched galleries and ballroom served wealthy visitors from Madrid and Bilbao. Access difficulties and changing tourism patterns led to closure in the mid-20th century. The building stands in a dramatic narrow canyon with the thermal springs still flowing. One of many abandoned balnearios that dot Spain's thermal regions.",
        "confidence": "medium",
        "sources": [
            {"title": "Valdelateja", "url": "https://es.wikipedia.org/wiki/Valdelateja", "type": "encyclopedia"},
        ],
        "tags": ["spa", "hotel", "thermal_spring", "burgos", "castilla_leon", "canyon", "19th_century", "balneario"],
    },
    {
        "id": "ABAN-ES-010",
        "name": "Fabrica de Cementos Asland (Castellar de n'Hug)",
        "name_es": "Fabrica de Cementos Asland",
        "category": "abandoned_building",
        "lon": 2.05, "lat": 42.27,
        "date": "1904-01-01", "date_precision": "year",
        "description": "Spain's first Portland cement factory, founded by Eusebi Guell (patron of Gaudi) in 1904 in the Pyrenean village of Castellar de n'Hug (Barcelona). The factory produced the cement used in much of Gaudi's work and Barcelona's expansion. The dramatic industrial ruins cling to a mountainside above the source of the Llobregat river, with massive kilns, silos, and conveyor structures. Now partially restored as the Museu del Ciment, the site is an outstanding example of early industrial archaeology.",
        "confidence": "high",
        "sources": [
            {"title": "Asland cement factory", "url": "https://en.wikipedia.org/wiki/Asland_cement_factory", "type": "encyclopedia"},
        ],
        "tags": ["factory", "cement", "industrial", "barcelona", "catalonia", "pyrenees", "gaudi", "guell", "museum"],
    },
]


# =============================================================================
# 2. ABANDONED VILLAGES — Ghost towns (Espana Vacia)
# =============================================================================

ABANDONED_VILLAGES = [
    {
        "id": "ABAN-ES-020",
        "name": "Belchite Viejo (Civil War Ghost Town)",
        "name_es": "Pueblo Viejo de Belchite",
        "category": "abandoned_village",
        "lon": -0.74, "lat": 41.30,
        "date": "1937-09-06", "date_precision": "day",
        "description": "Spain's most iconic ghost town. The original village of Belchite (Zaragoza) was devastated in the 1937 Battle of Belchite during the Civil War. Franco ordered it left unrepaired as a war memorial, building a new town alongside. The ruins include a bombed-out church with its tower still standing, collapsed houses with bullet-scarred walls, the destroyed Arco de la Villa gate, and the shell of the San Agustin convent. One of the most powerful Civil War memorial sites and Spain's most investigated paranormal location.",
        "confidence": "high",
        "sources": [
            {"title": "Belchite", "url": "https://en.wikipedia.org/wiki/Belchite", "type": "encyclopedia"},
            {"title": "Battle of Belchite (1937)", "url": "https://en.wikipedia.org/wiki/Battle_of_Belchite_(1937)", "type": "encyclopedia"},
        ],
        "tags": ["ghost_town", "civil_war", "zaragoza", "aragon", "battle", "memorial", "paranormal", "ruins"],
    },
    {
        "id": "ABAN-ES-021",
        "name": "Granadilla (Flooded Village, Caceres)",
        "name_es": "Granadilla",
        "category": "abandoned_village",
        "lon": -6.10, "lat": 40.26,
        "date": "1965-01-01", "date_precision": "year",
        "description": "A medieval walled village in northern Caceres, forcibly evacuated in 1965 when the Gabriel y Galan reservoir was built. The village was never actually flooded — the waters stopped just below its walls — but the population was never allowed to return. The intact medieval castle, church, and streets stand perfectly preserved but empty within their defensive walls, surrounded by water on three sides. A haunting monument to Spain's aggressive dam-building era. Listed as a Conjunto Historico-Artistico.",
        "confidence": "high",
        "sources": [
            {"title": "Granadilla", "url": "https://es.wikipedia.org/wiki/Granadilla_(%C3%81vila)", "type": "encyclopedia"},
        ],
        "tags": ["ghost_town", "medieval", "walled", "caceres", "extremadura", "reservoir", "evacuated", "castle"],
    },
    {
        "id": "ABAN-ES-022",
        "name": "Ochate (Cursed Ghost Village, Burgos)",
        "name_es": "Ochate",
        "category": "abandoned_village",
        "lon": -2.78, "lat": 42.80,
        "date": "1920-01-01", "date_precision": "decade",
        "description": "An abandoned village in the Condado de Trevino (Burgos enclave within Alava), known as Spain's 'cursed village'. Three epidemics (smallpox 1860, typhus 1885, unknown 1920s) progressively depopulated the village. Only roofless stone walls and a church tower remain. In 1981, photographer Prudencio Muguruza documented anomalous lights here, triggering decades of paranormal investigation. Compass anomalies, unexplained lights, unusual fog, and equipment failures are consistently reported. Geological surveys reveal unusual mineral deposits beneath the village.",
        "confidence": "high",
        "sources": [
            {"title": "Ochate", "url": "https://es.wikipedia.org/wiki/Ochate", "type": "encyclopedia"},
        ],
        "tags": ["ghost_town", "cursed", "burgos", "basque_region", "paranormal", "epidemics", "lights", "investigated"],
    },
    {
        "id": "ABAN-ES-023",
        "name": "Aceredo (Drowned Village Re-Emerged, Ourense)",
        "name_es": "Aceredo",
        "category": "abandoned_village",
        "lon": -8.15, "lat": 41.88,
        "date": "1992-01-01", "date_precision": "year",
        "description": "A Galician village submerged when the Lindoso reservoir was filled in 1992. During the 2022 drought, the village dramatically re-emerged from the receding waters — stone houses, the church, streets, and a fountain appeared like a ghost town rising from the dead. The images went viral worldwide as a symbol of climate change and rural abandonment. Located on the Spanish-Portuguese border in Ourense province. The village re-submerges when water levels rise.",
        "confidence": "high",
        "sources": [
            {"title": "Aceredo drought 2022", "url": "https://en.wikipedia.org/wiki/Aceredo", "type": "encyclopedia"},
        ],
        "tags": ["ghost_town", "submerged", "reservoir", "ourense", "galicia", "drought", "climate_change", "border"],
    },
    {
        "id": "ABAN-ES-024",
        "name": "Salto de Castro (Ghost Village, Zamora)",
        "name_es": "Salto de Castro",
        "category": "abandoned_village",
        "lon": -5.87, "lat": 41.64,
        "date": "1960-01-01", "date_precision": "decade",
        "description": "An abandoned village in Zamora province, part of Spain's 'empty Spain' (Espana vacía). The village was progressively depopulated during the rural exodus of the 1950s-1970s as young people moved to cities. Intact stone houses, a church with its bell still in the tower, a school, and threshing floors remain frozen in time. Vegetation grows through windows and roofs. One of thousands of villages abandoned during Spain's modernization, representing one of Europe's largest rural-to-urban migrations.",
        "confidence": "high",
        "sources": [
            {"title": "Espana vacia", "url": "https://es.wikipedia.org/wiki/Espa%C3%B1a_vaciada", "type": "encyclopedia"},
        ],
        "tags": ["ghost_town", "rural_exodus", "zamora", "castilla_leon", "espana_vacia", "stone_houses", "depopulated"],
    },
    {
        "id": "ABAN-ES-025",
        "name": "Bubal / Janovas (Evicted Village, Huesca)",
        "name_es": "Janovas",
        "category": "abandoned_village",
        "lon": 0.10, "lat": 42.43,
        "date": "1960-01-01", "date_precision": "decade",
        "description": "A village in the Ara river valley (Huesca) whose residents were forcibly evicted by the Iberduero electric company starting in the 1960s to build a dam that was never completed. Houses were dynamited with the family's belongings still inside. The church was demolished. Residents fought a decades-long legal battle. In 2008, the Supreme Court ruled the evictions illegal and ordered compensation. The ruins stand as testimony to the abuses of Spain's dam-building era. Some former residents have begun rebuilding.",
        "confidence": "high",
        "sources": [
            {"title": "Janovas", "url": "https://es.wikipedia.org/wiki/Jan%C3%B3vas", "type": "encyclopedia"},
        ],
        "tags": ["ghost_town", "evicted", "dam", "huesca", "aragon", "pyrenees", "legal_battle", "destroyed"],
    },
    {
        "id": "ABAN-ES-026",
        "name": "Ruesta (Abandoned Camino de Santiago Village)",
        "name_es": "Ruesta",
        "category": "abandoned_village",
        "lon": -1.11, "lat": 42.61,
        "date": "1959-01-01", "date_precision": "year",
        "description": "A medieval village on the Aragon Camino de Santiago route, evacuated in 1959 for the Yesa reservoir (which never reached the village). The intact medieval castle, Romanesque church of San Jacobo, and streets of stone houses sit above the reservoir. The CGT trade union acquired the ruins and runs a pilgrim hostel. One of the most atmospheric Camino de Santiago stops — pilgrims sleep among medieval ruins overlooking the reservoir and the Sierra de Leyre.",
        "confidence": "high",
        "sources": [
            {"title": "Ruesta", "url": "https://es.wikipedia.org/wiki/Ruesta", "type": "encyclopedia"},
        ],
        "tags": ["ghost_town", "medieval", "camino_santiago", "zaragoza", "aragon", "reservoir", "castle", "romanesque"],
    },
    {
        "id": "ABAN-ES-027",
        "name": "Turruncun (Highest Ghost Town, La Rioja)",
        "name_es": "Turruncun",
        "category": "abandoned_village",
        "lon": -2.22, "lat": 42.11,
        "date": "1970-01-01", "date_precision": "decade",
        "description": "An abandoned mountain village at 1,100m altitude in the Sierra de la Hez (La Rioja), known as 'the village that died of loneliness'. The last permanent residents left in the 1970s. Stone houses with slate roofs line steep cobbled streets. The church of San Millan still has its altarpiece, and a fountain still flows. The village represents the extreme depopulation of Spain's mountain regions — Turruncun's municipality had over 300 residents in 1900 and zero by 1980.",
        "confidence": "medium",
        "sources": [
            {"title": "Turruncun", "url": "https://es.wikipedia.org/wiki/Turrunc%C3%BAn", "type": "encyclopedia"},
        ],
        "tags": ["ghost_town", "mountain", "la_rioja", "depopulated", "stone_houses", "espana_vacia", "isolated"],
    },
]


# =============================================================================
# 3. CIVIL WAR FORTIFICATIONS
# =============================================================================

CIVIL_WAR_SITES = [
    {
        "id": "ABAN-ES-040",
        "name": "Bunkers of the Battle of the Ebro (Gandesa)",
        "name_es": "Bunkers de la Batalla del Ebro",
        "category": "civil_war_fortification",
        "lon": 0.44, "lat": 41.05,
        "date": "1938-07-25", "date_precision": "day",
        "description": "Extensive network of concrete bunkers, trenches, and fortifications from the Battle of the Ebro (July-November 1938), the longest and bloodiest battle of the Spanish Civil War. The Gandesa-Corbera d'Ebre area preserves hundreds of bunkers, machine gun nests, and communication trenches across the hills. Over 30,000 soldiers died here. Many positions are accessible and in remarkable preservation. The Espais de la Batalla de l'Ebre interpretive center documents the sites.",
        "confidence": "high",
        "sources": [
            {"title": "Battle of the Ebro", "url": "https://en.wikipedia.org/wiki/Battle_of_the_Ebro", "type": "encyclopedia"},
        ],
        "tags": ["civil_war", "bunkers", "battle_of_ebro", "tarragona", "catalonia", "trenches", "1938", "bloodiest"],
    },
    {
        "id": "ABAN-ES-041",
        "name": "Defensive Line of Madrid (Brunete Bunkers)",
        "name_es": "Linea Defensiva de Madrid (Brunete)",
        "category": "civil_war_fortification",
        "lon": -3.99, "lat": 40.40,
        "date": "1937-07-06", "date_precision": "day",
        "description": "Remains of the defensive fortifications built to protect Madrid during the Civil War. The Brunete area west of Madrid preserves concrete pillboxes, machine gun positions, and trench systems from the July 1937 Battle of Brunete. The Republican army's attempt to encircle Nationalist forces led to brutal combat in extreme summer heat with over 40,000 casualties. Many bunkers are now in suburban areas as Madrid has expanded, creating surreal juxtapositions of war ruins and housing developments.",
        "confidence": "high",
        "sources": [
            {"title": "Battle of Brunete", "url": "https://en.wikipedia.org/wiki/Battle_of_Brunete", "type": "encyclopedia"},
        ],
        "tags": ["civil_war", "bunkers", "madrid", "brunete", "defensive_line", "1937", "suburban"],
    },
    {
        "id": "ABAN-ES-042",
        "name": "Ruta Orwell — Monegros Civil War Trenches",
        "name_es": "Ruta Orwell — Trincheras de los Monegros",
        "category": "civil_war_fortification",
        "lon": -0.20, "lat": 41.55,
        "date": "1937-01-01", "date_precision": "year",
        "description": "The Monegros desert plateau east of Zaragoza preserves Civil War trench systems where George Orwell fought with the POUM militia in 1937, described in 'Homage to Catalonia'. The 'Ruta Orwell' walking route follows reconstructed trenches, bunkers, and observation posts across the arid landscape. Orwell was shot through the throat by a sniper here. The dry climate has preserved the positions in remarkable detail. One of the most literary pilgrimage sites in Spain.",
        "confidence": "high",
        "sources": [
            {"title": "Homage to Catalonia", "url": "https://en.wikipedia.org/wiki/Homage_to_Catalonia", "type": "encyclopedia"},
            {"title": "Ruta Orwell", "url": "https://es.wikipedia.org/wiki/Ruta_Orwell", "type": "encyclopedia"},
        ],
        "tags": ["civil_war", "trenches", "orwell", "zaragoza", "aragon", "monegros", "desert", "literary"],
    },
    {
        "id": "ABAN-ES-043",
        "name": "Bunkers of Jarama Valley",
        "name_es": "Bunkers del Valle del Jarama",
        "category": "civil_war_fortification",
        "lon": -3.52, "lat": 40.22,
        "date": "1937-02-06", "date_precision": "day",
        "description": "Extensive fortification remains from the February 1937 Battle of Jarama, a critical engagement in the defense of Madrid. The Jarama river valley south of Madrid preserves concrete bunkers, trenches, and observation posts on both banks. The battle saw the International Brigades' first major engagement and inspired the song 'Jarama Valley'. Over 20,000 casualties. Many bunkers are visible from modern roads and hiking trails in the Parque Regional del Sureste.",
        "confidence": "high",
        "sources": [
            {"title": "Battle of Jarama", "url": "https://en.wikipedia.org/wiki/Battle_of_Jarama", "type": "encyclopedia"},
        ],
        "tags": ["civil_war", "bunkers", "madrid", "jarama", "international_brigades", "1937", "river_valley"],
    },
    {
        "id": "ABAN-ES-044",
        "name": "Linea P (Pyrenean Defense Line / Franco's Bunkers)",
        "name_es": "Linea P (Linea Pirineos)",
        "category": "civil_war_fortification",
        "lon": -0.50, "lat": 42.80,
        "date": "1944-01-01", "date_precision": "year",
        "description": "A massive Cold War-era defensive line of over 10,000 bunkers stretching the entire length of the Spanish Pyrenees, from the Atlantic to the Mediterranean. Built by Franco's regime between 1944-1959 to defend against a possible Allied invasion after WWII. The line includes concrete bunkers, artillery positions, underground galleries, command posts, and anti-tank obstacles. Most were never used and are now abandoned in the mountains. The sheer scale — comparable to the Maginot Line — makes it one of Europe's largest military heritage sites.",
        "confidence": "high",
        "sources": [
            {"title": "Linea P", "url": "https://es.wikipedia.org/wiki/L%C3%ADnea_P", "type": "encyclopedia"},
        ],
        "tags": ["cold_war", "bunkers", "pyrenees", "franco", "defensive_line", "massive_scale", "10000_bunkers"],
    },
    {
        "id": "ABAN-ES-045",
        "name": "Civil War Air Raid Shelters of Almeria",
        "name_es": "Refugios Antiaereos de Almeria",
        "category": "civil_war_fortification",
        "lon": -2.47, "lat": 36.84,
        "date": "1937-01-01", "date_precision": "year",
        "description": "Almeria built 4.5km of underground air raid shelters during the Civil War, one of the most extensive shelter networks in Europe. Designed by architect Guillermo Langle to protect 34,000 citizens from bombing (the city was shelled by the German battleship Deutschland and bombed by Italian aircraft), the tunnels feature ventilation systems, operating rooms, and children's areas. Over 1km is open to visitors. The shelters are cut directly into rock and are remarkably well preserved.",
        "confidence": "high",
        "sources": [
            {"title": "Almeria Civil War shelters", "url": "https://en.wikipedia.org/wiki/Almer%C3%ADa#Civil_War", "type": "encyclopedia"},
        ],
        "tags": ["civil_war", "shelter", "underground", "almeria", "andalucia", "bombing", "tunnels", "museum"],
    },
    {
        "id": "ABAN-ES-046",
        "name": "Civil War Bunkers of Barcelona (Carmelo Hill)",
        "name_es": "Bunkers del Carmel, Barcelona",
        "category": "civil_war_fortification",
        "lon": 2.15, "lat": 41.42,
        "date": "1938-01-01", "date_precision": "year",
        "description": "Anti-aircraft battery positions on Turó de la Rovira (Carmelo Hill) in Barcelona, built to defend the city against Italian fascist bombing raids that killed over 2,500 civilians in 1937-38. The concrete bunkers and battery platforms survive on the hilltop, now offering the best panoramic views of Barcelona. After the war, shantytown houses were built among the bunkers by internal migrants. Both the military ruins and shantytown remains are now a memorial site (MUHBA Turó de la Rovira).",
        "confidence": "high",
        "sources": [
            {"title": "Bunkers del Carmel", "url": "https://en.wikipedia.org/wiki/Bunkers_del_Carmel", "type": "encyclopedia"},
        ],
        "tags": ["civil_war", "anti_aircraft", "barcelona", "catalonia", "bombing", "viewpoint", "museum", "shantytown"],
    },
]


# =============================================================================
# 4. MILITARY BASES
# =============================================================================

MILITARY_BASES = [
    {
        "id": "ABAN-ES-060",
        "name": "Base Aerea de Torrejon (NATO Air Base)",
        "name_es": "Base Aerea de Torrejon de Ardoz",
        "category": "military_base",
        "lon": -3.45, "lat": 40.48,
        "date": "1957-01-01", "date_precision": "year",
        "description": "A major military air base 20km east of Madrid, built in 1957 under the Spain-US Pacts of Madrid as a USAF Strategic Air Command base during the Cold War. F-16 squadrons were stationed here until the US withdrawal in 1992. Now operated by the Spanish Air Force (Ejercito del Aire), it hosts the Spanish Air Force's 12th Wing and has been the site of multiple UFO reports in Air Force declassified files. The base's proximity to Madrid makes it significant for the UFO sighting cluster in central Spain.",
        "confidence": "high",
        "sources": [
            {"title": "Torrejon Air Base", "url": "https://en.wikipedia.org/wiki/Torrej%C3%B3n_Air_Base", "type": "encyclopedia"},
        ],
        "tags": ["air_base", "nato", "us_military", "madrid", "cold_war", "ufo_reports", "f16", "active"],
    },
    {
        "id": "ABAN-ES-061",
        "name": "Base Naval de Rota (US Naval Station)",
        "name_es": "Base Naval de Rota",
        "category": "military_base",
        "lon": -6.35, "lat": 36.64,
        "date": "1953-01-01", "date_precision": "year",
        "description": "The largest American military community in Spain, established in 1953 under the Pacts of Madrid. Located on the Bay of Cadiz, the base houses US Navy and Marine Corps forces, serves as a homeport for four Arleigh Burke-class destroyers with the Aegis Ballistic Missile Defense System, and is a key NATO logistical hub. The area around Rota and the Strait of Gibraltar has one of Spain's highest concentrations of UFO sighting reports, particularly from military personnel.",
        "confidence": "high",
        "sources": [
            {"title": "Naval Station Rota", "url": "https://en.wikipedia.org/wiki/Naval_Station_Rota", "type": "encyclopedia"},
        ],
        "tags": ["naval_base", "us_military", "nato", "cadiz", "andalucia", "cold_war", "aegis", "active", "ufo_area"],
    },
    {
        "id": "ABAN-ES-062",
        "name": "Base Aerea de Moron (US Air Base, Sevilla)",
        "name_es": "Base Aerea de Moron de la Frontera",
        "category": "military_base",
        "lon": -5.62, "lat": 37.17,
        "date": "1953-01-01", "date_precision": "year",
        "description": "A joint Spanish-US air base near Moron de la Frontera (Sevilla), established under the 1953 Pacts of Madrid. During the Cold War it hosted B-47 nuclear bombers. Today it serves as a US-Spanish cooperation base and staging area for operations in Africa and the Middle East. The Moron area features in several Air Force OVNI declassified files, including a famous 1975 sighting by a pilot approaching the base.",
        "confidence": "high",
        "sources": [
            {"title": "Moron Air Base", "url": "https://en.wikipedia.org/wiki/Mor%C3%B3n_Air_Base", "type": "encyclopedia"},
        ],
        "tags": ["air_base", "us_military", "nato", "sevilla", "andalucia", "cold_war", "nuclear", "ufo_reports"],
    },
    {
        "id": "ABAN-ES-063",
        "name": "Base Aerea de Talavera la Real (UFO Humanoid Incident)",
        "name_es": "Base Aerea de Talavera la Real",
        "category": "military_base",
        "lon": -6.82, "lat": 38.88,
        "date": "1958-01-01", "date_precision": "year",
        "description": "A Spanish Air Force fighter base near Badajoz, site of one of Spain's most famous military paranormal incidents. In November 1976, soldiers Jose Maria Trejo and Juan Carrizosa Lujan encountered a 3m-tall luminous green humanoid entity on the base perimeter. They fired 40-50 rounds at the figure with no effect before it vanished. The incident was officially documented in military records. The base hosts F-5 and Eurofighter squadrons.",
        "confidence": "high",
        "sources": [
            {"title": "UFO sightings in Spain", "url": "https://en.wikipedia.org/wiki/UFO_sightings_in_Spain", "type": "encyclopedia"},
            {"title": "Talavera la Real Air Base", "url": "https://es.wikipedia.org/wiki/Base_a%C3%A9rea_de_Talavera_la_Real", "type": "encyclopedia"},
        ],
        "tags": ["air_base", "military", "badajoz", "extremadura", "ufo_humanoid", "famous_incident", "documented"],
    },
    {
        "id": "ABAN-ES-064",
        "name": "CIR 11 — Abandoned Military Camp, Araca (Vitoria)",
        "name_es": "CIR 11 — Campamento Militar de Araca",
        "category": "military_base",
        "lon": -2.70, "lat": 42.84,
        "date": "1940-01-01", "date_precision": "decade",
        "description": "A large abandoned military training camp near Vitoria-Gasteiz (Alava), used as an infantry training center (Centro de Instruccion de Reclutas) for decades. The sprawling complex of barracks, parade grounds, mess halls, and training facilities was decommissioned with the professionalization of the Spanish army and the end of mandatory military service in 2001. The decaying buildings cover a vast area and represent the military infrastructure of Franco-era Spain.",
        "confidence": "medium",
        "sources": [
            {"title": "Military service in Spain", "url": "https://es.wikipedia.org/wiki/Servicio_militar_en_Espa%C3%B1a", "type": "encyclopedia"},
        ],
        "tags": ["military_camp", "abandoned", "vitoria", "basque_country", "barracks", "cold_war", "conscription"],
    },
    {
        "id": "ABAN-ES-065",
        "name": "Estacion Naval de La Algameca (Cartagena)",
        "name_es": "Estacion Naval de La Algameca",
        "category": "military_base",
        "lon": -0.98, "lat": 37.59,
        "date": "1730-01-01", "date_precision": "decade",
        "description": "Cartagena has been a naval base since Carthaginian times. The Algameca area houses historic military installations including 18th-century artillery batteries, underground magazines, WWII-era coastal defense bunkers, and the submarine pens from Spain's first submarine fleet. Cartagena's military port complex includes decommissioned dry docks, the old Arsenal dating to 1731, and extensive underground tunnel systems connecting defensive positions. Parts are open as military heritage sites; others remain restricted and decaying.",
        "confidence": "high",
        "sources": [
            {"title": "Cartagena naval base", "url": "https://en.wikipedia.org/wiki/Cartagena,_Spain#Military_history", "type": "encyclopedia"},
        ],
        "tags": ["naval_base", "cartagena", "murcia", "historical", "batteries", "submarines", "tunnels", "arsenal"],
    },
]


# =============================================================================
# 5. UNDERGROUND FACILITIES
# =============================================================================

UNDERGROUND = [
    {
        "id": "ABAN-ES-080",
        "name": "Refugios Antiaereos de Barcelona (Poble Sec Tunnels)",
        "name_es": "Refugio Antiaereo 307 del Poble Sec",
        "category": "underground_facility",
        "lon": 2.16, "lat": 41.37,
        "date": "1937-01-01", "date_precision": "year",
        "description": "Barcelona has over 1,400 Civil War air raid shelters, the densest concentration in the world, built to protect citizens from fascist Italian and Nationalist bombing. Refugio 307 in Poble Sec is the most visited — a 200m tunnel dug into Montjuic hill by civilians with hand tools, equipped with a ventilation system, infirmary, and children's area. Other notable shelters include those beneath Placa del Diamant (setting of Merce Rodoreda's novel), beneath the Palau de la Musica, and at Placa Sant Felip Neri (still scarred by bomb shrapnel).",
        "confidence": "high",
        "sources": [
            {"title": "Refugi 307", "url": "https://en.wikipedia.org/wiki/Refugi_307", "type": "encyclopedia"},
        ],
        "tags": ["shelter", "underground", "civil_war", "barcelona", "catalonia", "bombing", "tunnels", "museum"],
    },
    {
        "id": "ABAN-ES-081",
        "name": "Tunel de Somport (Abandoned Railway Tunnel)",
        "name_es": "Tunel Ferroviario de Somport",
        "category": "underground_facility",
        "lon": -0.53, "lat": 42.80,
        "date": "1928-01-01", "date_precision": "year",
        "description": "A 7,875m railway tunnel beneath the Pyrenees connecting Canfranc (Spain) to Bedous (France), built 1908-1928 for the international Canfranc line. After the line's closure in 1970, the tunnel stood abandoned for decades — a dark, dripping passage through the mountain with intact Art Deco ventilation shafts and emergency refuges. The French side has been converted to a road tunnel, but significant sections of the original railway infrastructure remain. Connected to Canfranc station, the grandest abandoned building in Spain.",
        "confidence": "high",
        "sources": [
            {"title": "Somport Tunnel", "url": "https://en.wikipedia.org/wiki/Somport_tunnel_(railway)", "type": "encyclopedia"},
        ],
        "tags": ["tunnel", "railway", "pyrenees", "canfranc", "huesca", "aragon", "france", "border", "art_deco"],
    },
    {
        "id": "ABAN-ES-082",
        "name": "Metro Ghost Stations of Madrid (Chamberi)",
        "name_es": "Estacion Fantasma de Chamberi (Anden 0)",
        "category": "underground_facility",
        "lon": -3.70, "lat": 40.43,
        "date": "1919-01-01", "date_precision": "year",
        "description": "Madrid's metro has several 'ghost stations' — platforms closed when trains grew too long for their curves. Chamberi station, opened in 1919 on Line 1 and closed in 1966, is the most famous. It was restored in 2008 as 'Anden 0' museum, preserving its original advertising, tilework, and ticket booths in 1960s time-capsule condition. Trains pass through without stopping as passengers glimpse the illuminated ghostly platform. Other ghost stations include the original Retiro and passages beneath Sol.",
        "confidence": "high",
        "sources": [
            {"title": "Chamberi station", "url": "https://en.wikipedia.org/wiki/Chamber%C3%AD_(Madrid_Metro)", "type": "encyclopedia"},
        ],
        "tags": ["metro", "ghost_station", "underground", "madrid", "museum", "1919", "time_capsule", "urban"],
    },
    {
        "id": "ABAN-ES-083",
        "name": "Posicion Jaca — Linea P Underground Complex",
        "name_es": "Posicion Jaca de la Linea P",
        "category": "underground_facility",
        "lon": -0.55, "lat": 42.57,
        "date": "1944-01-01", "date_precision": "year",
        "description": "One of the most elaborate underground complexes of the Linea P Pyrenean defensive line. The Jaca position includes multi-level underground galleries, ammunition magazines, troop quarters, ventilation systems, and armored observation cupolas built into the mountainside. Designed to control the key Canfranc valley approach from France, the complex could shelter hundreds of soldiers. Now abandoned and partially flooded, it represents the scale of Franco's Pyrenean fortification paranoia. Accessible to adventurous explorers.",
        "confidence": "medium",
        "sources": [
            {"title": "Linea P", "url": "https://es.wikipedia.org/wiki/L%C3%ADnea_P", "type": "encyclopedia"},
        ],
        "tags": ["bunker", "underground", "military", "jaca", "huesca", "aragon", "linea_p", "cold_war", "galleries"],
    },
    {
        "id": "ABAN-ES-084",
        "name": "Tunel de la Engana (Abandoned Railway Tunnel, Cantabria)",
        "name_es": "Tunel de la Engana",
        "category": "underground_facility",
        "lon": -3.50, "lat": 42.95,
        "date": "1959-01-01", "date_precision": "year",
        "description": "A 6,976m railway tunnel through the Cantabrian mountains, built for the never-completed Santander-Mediterranean railway (ferrocarril Santander-Mediterraneo). Constructed using forced labor by Republican political prisoners after the Civil War, with over 300 deaths during construction. The tunnel was completed in 1959 but the railway line was never finished. The abandoned tunnel — one of Spain's longest — remains in darkness through the mountain, a monument to both engineering ambition and the exploitation of political prisoners.",
        "confidence": "high",
        "sources": [
            {"title": "Tunel de la Engana", "url": "https://es.wikipedia.org/wiki/T%C3%BAnel_de_la_Enga%C3%B1a", "type": "encyclopedia"},
        ],
        "tags": ["tunnel", "railway", "cantabria", "forced_labor", "political_prisoners", "civil_war", "never_completed"],
    },
    {
        "id": "ABAN-ES-085",
        "name": "Bunker de El Capricho (Delicias Air Raid HQ, Madrid)",
        "name_es": "Bunker de El Capricho",
        "category": "underground_facility",
        "lon": -3.60, "lat": 40.47,
        "date": "1937-01-01", "date_precision": "year",
        "description": "An underground command bunker built in 1937 beneath the Parque de El Capricho in eastern Madrid, serving as the headquarters for the Republican Army's defense of the capital. The bunker is 15m deep with reinforced concrete walls, multiple rooms for communications, cartography, and command, ventilation systems, and emergency exits. It was used by General Miaja and the Junta de Defensa de Madrid. Opened to the public in 2016, it is the best-preserved Civil War command center in Spain.",
        "confidence": "high",
        "sources": [
            {"title": "Bunker de El Capricho", "url": "https://es.wikipedia.org/wiki/B%C3%BAnker_de_El_Capricho", "type": "encyclopedia"},
        ],
        "tags": ["bunker", "underground", "civil_war", "madrid", "command_center", "republican", "museum", "15m_deep"],
    },
]


# =============================================================================
# 6. ABANDONED MINES
# =============================================================================

ABANDONED_MINES = [
    {
        "id": "ABAN-ES-100",
        "name": "Minas de Riotinto (Ancient Mining Complex)",
        "name_es": "Minas de Riotinto",
        "category": "abandoned_mine",
        "lon": -6.60, "lat": 37.69,
        "date": "-3000-01-01", "date_precision": "millennium",
        "description": "One of the oldest and most significant mining sites on Earth, exploited continuously for over 5,000 years (Tartessian, Phoenician, Roman, British, and modern periods). The massive open-pit copper and sulfur mines have created a Martian landscape — NASA uses the area as a Mars analogue. The acidic Rio Tinto river runs red with dissolved minerals. Abandoned British-era infrastructure includes a Victorian mining village, narrow-gauge railway, and enormous corta Atalaya open pit. The surreal landscape and acid river are unique in Europe.",
        "confidence": "high",
        "sources": [
            {"title": "Rio Tinto mines", "url": "https://en.wikipedia.org/wiki/Riotinto_(mines)", "type": "encyclopedia"},
            {"title": "Rio Tinto river", "url": "https://en.wikipedia.org/wiki/Rio_Tinto_(river)", "type": "encyclopedia"},
        ],
        "tags": ["mine", "ancient", "huelva", "andalucia", "copper", "mars_analogue", "rio_tinto", "5000_years", "open_pit"],
    },
    {
        "id": "ABAN-ES-101",
        "name": "Minas de Almaden (Historic Mercury Mines)",
        "name_es": "Minas de Almaden",
        "category": "abandoned_mine",
        "lon": -4.84, "lat": 38.77,
        "date": "-500-01-01", "date_precision": "century",
        "description": "The world's largest mercury mine, operating for over 2,000 years (Roman through 2003). Almaden (Ciudad Real) produced a third of all mercury ever mined, used globally for silver amalgamation and in industry. The mine reaches 700m depth with 24km of underground galleries. Working conditions were notoriously lethal — convicts and indigenous Americans were forced to work here. UNESCO World Heritage Site since 2012. The underground galleries, shaft systems, and surface infrastructure are preserved as a mining museum.",
        "confidence": "high",
        "sources": [
            {"title": "Almaden mine", "url": "https://en.wikipedia.org/wiki/Almad%C3%A9n", "type": "encyclopedia"},
        ],
        "tags": ["mine", "mercury", "ciudad_real", "castilla_la_mancha", "unesco", "roman", "2000_years", "underground"],
    },
    {
        "id": "ABAN-ES-102",
        "name": "Minas de Mazarron (Abandoned Lead-Silver Mines)",
        "name_es": "Minas de Mazarron",
        "category": "abandoned_mine",
        "lon": -1.58, "lat": 37.60,
        "date": "-800-01-01", "date_precision": "century",
        "description": "Ancient Phoenician and Roman lead-silver mines in Mazarron (Murcia), exploited from the 8th century BC. The mining landscape includes open pits, underground galleries, Roman smelting furnaces, and abandoned 19th-century industrial buildings from the British mining era. The area preserves the most complete Phoenician mining landscape in the Mediterranean. Recent flooding of disused tunnels has created underground lakes. The mines sit near the coast where a Phoenician shipwreck (with lead ingots from these mines) was discovered.",
        "confidence": "high",
        "sources": [
            {"title": "Mazarron mines", "url": "https://es.wikipedia.org/wiki/Mazarr%C3%B3n", "type": "encyclopedia"},
        ],
        "tags": ["mine", "lead", "silver", "murcia", "phoenician", "roman", "underground", "industrial_archaeology"],
    },
    {
        "id": "ABAN-ES-103",
        "name": "Pozo Julia — Abandoned Asturian Coal Mine",
        "name_es": "Pozo Julia, Turon",
        "category": "abandoned_mine",
        "lon": -5.71, "lat": 43.23,
        "date": "1953-01-01", "date_precision": "year",
        "description": "A landmark coal mine in the Turon valley (Asturias), the heartland of Spain's coal mining industry. The Pozo Julia headframe (castillete) towers 40m above the valley, one of the tallest remaining mine headframes in Spain. Built in 1953 by the national coal company HUNOSA, the mine reached depths of 600m. Closed in the 1990s as Spanish coal became uneconomical. The Turon valley is lined with abandoned mine buildings, rail infrastructure, and workers' housing, documenting the rise and fall of Asturian coal.",
        "confidence": "high",
        "sources": [
            {"title": "Mining in Asturias", "url": "https://es.wikipedia.org/wiki/Miner%C3%ADa_en_Asturias", "type": "encyclopedia"},
        ],
        "tags": ["mine", "coal", "asturias", "headframe", "hunosa", "industrial", "closed", "valley"],
    },
    {
        "id": "ABAN-ES-104",
        "name": "Minas de La Union (Abandoned Mining District, Cartagena)",
        "name_es": "Minas de la Sierra Minera de La Union",
        "category": "abandoned_mine",
        "lon": -0.88, "lat": 37.62,
        "date": "-200-01-01", "date_precision": "century",
        "description": "An extensive mining district in the Sierra Minera of La Union (Murcia), exploited since Roman times for lead, silver, zinc, and iron. The landscape is covered with abandoned mine headframes, galleries, processing plants, and enormous waste dumps. Over 150 mines operated in the 19th century, making it Spain's most productive mining district. Acid mine drainage has created striking red and orange pools. The area has been partially reclaimed as a mining heritage park, but vast areas of ruins remain.",
        "confidence": "high",
        "sources": [
            {"title": "La Union mining district", "url": "https://en.wikipedia.org/wiki/La_Uni%C3%B3n,_Murcia", "type": "encyclopedia"},
        ],
        "tags": ["mine", "lead", "silver", "murcia", "roman", "19th_century", "acid_drainage", "sierra_minera"],
    },
    {
        "id": "ABAN-ES-105",
        "name": "Minas de Cercs (Coal Mining Museum, Barcelona)",
        "name_es": "Minas de Cercs — Museu de les Mines de Cercs",
        "category": "abandoned_mine",
        "lon": 1.86, "lat": 42.15,
        "date": "1850-01-01", "date_precision": "decade",
        "description": "Abandoned coal mines in the Bergueda region (Barcelona) that operated from the mid-19th century until the 1990s. The mines reach 800m depth under the Pyrenean foothills. The museum allows visitors to enter original mining galleries via a reconstructed mine train, experiencing the conditions that thousands of Catalan miners worked in. The surrounding area preserves mining colonies — purpose-built worker villages with housing, schools, and churches — including the colony of Sant Corneli, a remarkable example of mining-era social planning.",
        "confidence": "high",
        "sources": [
            {"title": "Mines de Cercs", "url": "https://es.wikipedia.org/wiki/Museo_de_las_Minas_de_Cercs", "type": "encyclopedia"},
        ],
        "tags": ["mine", "coal", "barcelona", "catalonia", "museum", "underground", "mining_colonies", "pyrenees"],
    },
    {
        "id": "ABAN-ES-106",
        "name": "Geoda de Pulpi (Crystal Cave, Almeria)",
        "name_es": "Geoda de Pulpi",
        "category": "abandoned_mine",
        "lon": -1.74, "lat": 37.39,
        "date": "1999-01-01", "date_precision": "year",
        "description": "The Geoda de Pulpi, discovered in 1999 in an abandoned silver mine (Mina Rica) near Pulpi (Almeria), is the largest visitable geode in the world. The cave-within-a-mine contains transparent selenite (gypsum) crystals up to 2m long lining a cavity 8m long and 2m wide, 50m below ground. The mine dates to Roman times and was last worked in the 1960s for lead and silver. Opened to the public in 2019, visitors descend through abandoned mine galleries to reach the crystal chamber.",
        "confidence": "high",
        "sources": [
            {"title": "Geode of Pulpi", "url": "https://en.wikipedia.org/wiki/Geode_of_Pulp%C3%AD", "type": "encyclopedia"},
        ],
        "tags": ["mine", "crystal", "geode", "almeria", "andalucia", "selenite", "underground", "roman", "museum"],
    },
    {
        "id": "ABAN-ES-107",
        "name": "Minas de Villamanin (Abandoned Mountain Mines, Leon)",
        "name_es": "Minas de Villamanin",
        "category": "abandoned_mine",
        "lon": -5.68, "lat": 42.94,
        "date": "1900-01-01", "date_precision": "century",
        "description": "Abandoned iron and coal mines in the mountains above Villamanin (Leon), at the entrance to the Pajares pass through the Cantabrian mountains. The mine buildings, tramways, and entrance tunnels survive at high altitude (1,300-1,600m). The area has been the subject of anomalous light reports, possibly related to the high iron content of exposed rock faces. The mines operated from the late 19th century through the mid-20th century. Rail infrastructure connecting to the old Pajares railway line is also preserved.",
        "confidence": "medium",
        "sources": [
            {"title": "Mining in Leon", "url": "https://es.wikipedia.org/wiki/Villamanin", "type": "encyclopedia"},
        ],
        "tags": ["mine", "iron", "coal", "leon", "castilla_leon", "mountain", "cantabrian", "tramway", "anomalous_lights"],
    },
]


# =============================================================================
# MAIN
# =============================================================================

ALL_ENTRIES = (
    ABANDONED_BUILDINGS +
    ABANDONED_VILLAGES +
    CIVIL_WAR_SITES +
    MILITARY_BASES +
    UNDERGROUND +
    ABANDONED_MINES
)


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
    raw_path = DATA_RAW / "abandoned_sites.json"
    raw_path.parent.mkdir(parents=True, exist_ok=True)
    with open(raw_path, "w", encoding="utf-8") as f:
        json.dump(ALL_ENTRIES, f, ensure_ascii=False, indent=2)
    print(f"Saved {len(ALL_ENTRIES)} raw entries to {raw_path}")

    # Save processed GeoJSON
    fc = make_feature_collection(
        features,
        title="Abandoned & Military Sites — Spain",
        description=(
            "Abandoned buildings, ghost villages, Civil War fortifications, "
            "military bases, underground facilities, and abandoned mines across Spain."
        ),
    )
    save_geojson(fc, DATA_PROCESSED / "abandoned_sites.geojson")

    # Stats
    from collections import Counter
    cats = Counter(e["category"] for e in ALL_ENTRIES)
    themes = {
        "Abandoned Buildings": len(ABANDONED_BUILDINGS),
        "Abandoned Villages": len(ABANDONED_VILLAGES),
        "Civil War Fortifications": len(CIVIL_WAR_SITES),
        "Military Bases": len(MILITARY_BASES),
        "Underground Facilities": len(UNDERGROUND),
        "Abandoned Mines": len(ABANDONED_MINES),
    }
    print(f"\n=== ABANDONED & MILITARY SITES ===")
    print(f"Total entries: {len(ALL_ENTRIES)}")
    print(f"\nBy theme:")
    for theme, count in themes.items():
        print(f"  {theme}: {count}")
    print(f"\nBy category:")
    for cat, count in cats.most_common():
        print(f"  {cat}: {count}")


if __name__ == "__main__":
    main()
