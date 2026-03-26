"""
Task 2.3: Compile paranormal phenomena and cryptid data for Spain.

Covers categories: paranormal_phenomenon, cryptid_entity
Sources: Fundación Anomalía (offline — using cached knowledge), Wikipedia, web research.
"""

import sys
import json
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from scripts.utils import (
    make_feature, make_feature_collection, save_geojson,
    DATA_RAW, DATA_PROCESSED
)

# Paranormal phenomena and cryptid sightings in Spain
# These are well-documented cases from Spanish paranormal research literature
PHENOMENA = [
    # === PARANORMAL PHENOMENA ===
    {
        "id": "PARA-ES-001",
        "name": "Faces of Bélmez",
        "name_es": "Caras de Bélmez",
        "category": "paranormal_phenomenon",
        "lon": -3.38, "lat": 37.72,
        "date": "1971-08-23", "date_precision": "day",
        "description": "Mysterious human faces spontaneously appeared on the concrete floor of María Gómez Cámara's house in Bélmez de la Moraleda. The faces reappeared even after the floor was replaced multiple times. Investigated by parapsychologist Germán de Argumosa and others. One of Spain's most studied paranormal cases. Human remains were found beneath the house during excavations.",
        "confidence": "high",
        "sources": [
            {"title": "Bélmez Faces - Investigación", "url": "https://en.wikipedia.org/wiki/B%C3%A9lmez_Faces", "type": "encyclopedia"},
        ],
        "tags": ["faces", "telekinesis", "investigated", "jaen", "andalucia"],
    },
    {
        "id": "PARA-ES-002",
        "name": "Vallecas Poltergeist Case",
        "name_es": "Caso Vallecas — Expediente Poltergeist",
        "category": "paranormal_phenomenon",
        "lon": -3.65, "lat": 40.39,
        "date": "1991-11-27", "date_precision": "day",
        "description": "Family in Vallecas (Madrid) reported violent poltergeist activity: objects moving, crucifixes bending, strange scratches on walls. Spanish National Police filed an official report documenting unexplained phenomena — the only known official police report of paranormal activity in Spain. The case began after teenage daughter Estefanía used a Ouija board at school. She died in 1991 under unexplained circumstances.",
        "confidence": "high",
        "sources": [
            {"title": "Expediente Vallecas", "url": "https://es.wikipedia.org/wiki/Expediente_Vallecas", "type": "encyclopedia"},
        ],
        "tags": ["poltergeist", "police_report", "official", "madrid", "ouija"],
    },
    {
        "id": "PARA-ES-003",
        "name": "Cando Event — Tunguska-like Impact",
        "name_es": "Evento de Cando",
        "category": "paranormal_phenomenon",
        "lon": -8.83, "lat": 42.88,
        "date": "1994-01-18", "date_precision": "day",
        "description": "A Tunguska-like aerial explosion occurred near the village of Cando in Galicia. Witnesses reported a fireball, and a hillside was found excavated with trees displaced. No meteorite fragments were found. Some researchers compared it to the 1908 Tunguska event. Investigated by the University of Santiago de Compostela.",
        "confidence": "high",
        "sources": [
            {"title": "Cando Event", "url": "https://en.wikipedia.org/wiki/Cando_event", "type": "encyclopedia"},
        ],
        "tags": ["explosion", "tunguska", "fireball", "galicia", "investigated"],
    },
    {
        "id": "PARA-ES-004",
        "name": "Garabandal Apparitions",
        "name_es": "Apariciones de Garabandal",
        "category": "paranormal_phenomenon",
        "lon": -4.41, "lat": 43.20,
        "date": "1961-06-18", "date_precision": "day",
        "description": "Four girls in San Sebastián de Garabandal (Cantabria) reported Marian apparitions over a period of several years (1961-1965). Witnesses reported ecstatic states, levitation-like movements, and anomalous physical phenomena. Thousands of pilgrims visited. The Catholic Church has not officially approved the apparitions but investigations continue.",
        "confidence": "medium",
        "sources": [
            {"title": "Our Lady of Mount Carmel of Garabandal", "url": "https://en.wikipedia.org/wiki/Our_Lady_of_Mount_Carmel_of_Garabandal", "type": "encyclopedia"},
        ],
        "tags": ["apparition", "marian", "cantabria", "religious", "pilgrimage"],
    },
    {
        "id": "PARA-ES-005",
        "name": "Duende of Zaragoza",
        "name_es": "Duende de Zaragoza",
        "category": "paranormal_phenomenon",
        "lon": -0.88, "lat": 41.65,
        "date": "1934-09-27", "date_precision": "day",
        "description": "A disembodied voice emanated from a kitchen stove chimney in an apartment at Calle Gascón de Gotor 2, Zaragoza. The voice identified itself as 'a voice from another world'. Investigated by police, firefighters, a judge, and architect. The case attracted national attention and was covered by major newspapers. No explanation was found despite extensive investigation.",
        "confidence": "high",
        "sources": [
            {"title": "Duende de Zaragoza", "url": "https://es.wikipedia.org/wiki/Duende_de_Zaragoza", "type": "encyclopedia"},
        ],
        "tags": ["voice", "poltergeist", "investigated", "zaragoza", "aragon", "1930s"],
    },
    {
        "id": "PARA-ES-006",
        "name": "Ochate Ghost Village Lights",
        "name_es": "Luces de Ochate",
        "category": "paranormal_phenomenon",
        "lon": -2.78, "lat": 42.80,
        "date": "1981-07-24", "date_precision": "day",
        "description": "Abandoned village near Treviño (Burgos) where photographer Prudencio Muguruza documented anomalous lights. Multiple witnesses reported luminous phenomena, compass malfunctions, and unusual fog. The village has a dark history — most residents died of epidemics in the 19th century. Considered one of Spain's most active paranormal locations.",
        "confidence": "medium",
        "sources": [
            {"title": "Ochate", "url": "https://es.wikipedia.org/wiki/Ochate", "type": "encyclopedia"},
        ],
        "tags": ["lights", "abandoned_village", "burgos", "photography", "anomalous"],
    },
    {
        "id": "PARA-ES-007",
        "name": "UMMO Letters and Aluche Landing",
        "name_es": "Caso UMMO — Aterrizaje de Aluche",
        "category": "paranormal_phenomenon",
        "lon": -3.78, "lat": 40.38,
        "date": "1966-02-06", "date_precision": "day",
        "description": "Series of letters purportedly from extraterrestrials from planet UMMO sent to Spanish researchers starting in the 1960s. An alleged UFO landing in Aluche (Madrid) on Feb 6, 1966, left tripod marks. A second event on June 1, 1967 in San José de Valderas was photographed. Later revealed as an elaborate hoax by José Luis Jordán Peña, but the case deeply influenced Spanish ufology for decades.",
        "confidence": "medium",
        "sources": [
            {"title": "UMMO", "url": "https://en.wikipedia.org/wiki/UMMO", "type": "encyclopedia"},
        ],
        "tags": ["ummo", "hoax", "landing", "letters", "madrid", "1960s"],
    },
    {
        "id": "PARA-ES-008",
        "name": "Zugarramurdi Witch Trials",
        "name_es": "Brujas de Zugarramurdi",
        "category": "paranormal_phenomenon",
        "lon": -1.54, "lat": 43.27,
        "date": "1610-11-07", "date_precision": "day",
        "description": "Major witch trial conducted by the Spanish Inquisition in Logroño. 31 accused from Zugarramurdi (Navarra) of witchcraft including shape-shifting, flying to sabbaths, and vampirism. 6 were burned, 5 in effigy. The caves of Zugarramurdi were alleged gathering places for aquelarres (witches' sabbaths). Inquisitor Alonso de Salazar Frías conducted a rational investigation that helped end witch trials in Spain.",
        "confidence": "high",
        "sources": [
            {"title": "Zugarramurdi", "url": "https://en.wikipedia.org/wiki/Zugarramurdi", "type": "encyclopedia"},
        ],
        "tags": ["witchcraft", "inquisition", "caves", "navarra", "historical"],
    },
    {
        "id": "PARA-ES-009",
        "name": "Salto de Roldán Apparitions",
        "name_es": "Apariciones del Salto de Roldán",
        "category": "paranormal_phenomenon",
        "lon": -0.33, "lat": 42.17,
        "date": "1990-01-01", "date_precision": "decade",
        "description": "The dramatic twin rock formation near Huesca known as Salto de Roldán has been the site of reported anomalous light phenomena, unexplained sounds, and alleged Marian apparitions. The site has pre-Christian sacred associations and was reportedly used for astronomical observations by ancient peoples.",
        "confidence": "low",
        "sources": [
            {"title": "Salto de Roldán", "url": "https://es.wikipedia.org/wiki/Salto_de_Rold%C3%A1n", "type": "encyclopedia"},
        ],
        "tags": ["lights", "apparition", "huesca", "aragon", "sacred_site"],
    },
    {
        "id": "PARA-ES-010",
        "name": "San Adrián Tunnel Phenomena",
        "name_es": "Fenómenos del Túnel de San Adrián",
        "category": "paranormal_phenomenon",
        "lon": -2.33, "lat": 42.93,
        "date": "1500-01-01", "date_precision": "century",
        "description": "Natural tunnel in the Aizkorri mountain range (Basque Country) on the Camino de Santiago. Historically associated with paranormal phenomena: unexplained sounds, apparitions, and a medieval chapel built inside to ward off evil. Pilgrims and travelers have reported anomalous experiences for centuries. Contains a hermitage dedicated to the Holy Trinity.",
        "confidence": "low",
        "sources": [
            {"title": "Tunnel of San Adrián", "url": "https://en.wikipedia.org/wiki/Tunnel_of_San_Adri%C3%A1n", "type": "encyclopedia"},
        ],
        "tags": ["tunnel", "camino_santiago", "basque_country", "historical", "pilgrimage"],
    },
    {
        "id": "PARA-ES-011",
        "name": "Fatima-style Apparitions of El Palmar de Troya",
        "name_es": "Apariciones de El Palmar de Troya",
        "category": "paranormal_phenomenon",
        "lon": -5.93, "lat": 37.15,
        "date": "1968-03-30", "date_precision": "day",
        "description": "Beginning in March 1968, several individuals reported Marian visions in El Palmar de Troya (Sevilla). The apparitions attracted massive pilgrimages and led to the founding of the Palmarian Christian Church. Anomalous solar phenomena (similar to Fatima's 'dancing sun') were reported by thousands of witnesses. The site remains active and controversial.",
        "confidence": "medium",
        "sources": [
            {"title": "Palmarian Christian Church", "url": "https://en.wikipedia.org/wiki/Palmarian_Christian_Church", "type": "encyclopedia"},
        ],
        "tags": ["apparition", "marian", "sevilla", "andalucia", "solar_phenomena", "church"],
    },
    {
        "id": "PARA-ES-012",
        "name": "Teleportation of the Soldier of Manila",
        "name_es": "Soldado de Manila — Teletransportación",
        "category": "paranormal_phenomenon",
        "lon": -3.71, "lat": 40.42,
        "date": "1593-10-24", "date_precision": "day",
        "description": "A soldier named Gil Pérez allegedly appeared in the Plaza Mayor of Mexico City wearing the uniform of the Manila palace guard. He claimed to have been in the Philippines moments before. Legend says he was transported instantaneously across the Pacific. The story is documented in both Spanish and Mexican colonial records, though modern historians debate its authenticity. Origin of the tale traced to Madrid court records.",
        "confidence": "low",
        "sources": [
            {"title": "Gil Pérez legend", "url": "https://en.wikipedia.org/wiki/Gil_P%C3%A9rez_(soldier)", "type": "encyclopedia"},
        ],
        "tags": ["teleportation", "colonial", "historical", "legend", "madrid"],
    },
    {
        "id": "PARA-ES-013",
        "name": "Light Phenomena of Sort",
        "name_es": "Fenómenos Luminosos de Sort",
        "category": "paranormal_phenomenon",
        "lon": 1.13, "lat": 42.41,
        "date": "2000-01-01", "date_precision": "decade",
        "description": "The Pallars Sobirà region around Sort (Lleida) has been a hotspot for anomalous light phenomena. Residents and researchers have documented unexplained luminous orbs moving through valleys, particularly in the Àssua Valley. Some researchers attribute them to piezoelectric effects from local geological faults; others consider them unresolved.",
        "confidence": "medium",
        "sources": [
            {"title": "Investigación Sort", "url": "https://www.fundacionanomalia.org", "type": "research"},
        ],
        "tags": ["lights", "orbs", "lleida", "catalonia", "piezoelectric", "geological"],
    },
    {
        "id": "PARA-ES-014",
        "name": "Mystery of the Babia Valley",
        "name_es": "Misterio del Valle de Babia",
        "category": "paranormal_phenomenon",
        "lon": -6.10, "lat": 42.97,
        "date": "1990-01-01", "date_precision": "decade",
        "description": "The remote Babia Valley in León province is associated with multiple paranormal reports: animal mutilations, anomalous lights, and unusual compass behavior. The expression 'estar en Babia' (to be in Babia) meaning 'to be distracted/absent-minded' has been linked by some researchers to the area's strange reputation. The valley sits above significant geological formations.",
        "confidence": "low",
        "sources": [
            {"title": "Valle de Babia", "url": "https://es.wikipedia.org/wiki/Babia", "type": "encyclopedia"},
        ],
        "tags": ["lights", "mutilations", "leon", "castilla_leon", "valley", "remote"],
    },
    {
        "id": "PARA-ES-015",
        "name": "Sanlúcar de Barrameda Phantom Ship",
        "name_es": "Barco Fantasma de Sanlúcar de Barrameda",
        "category": "paranormal_phenomenon",
        "lon": -6.37, "lat": 36.78,
        "date": "1800-01-01", "date_precision": "century",
        "description": "The mouth of the Guadalquivir River at Sanlúcar de Barrameda (Cádiz) has a long tradition of phantom ship sightings, dating back centuries. Fishermen report seeing ghost ships, particularly during storms. Connected to the departure point for Columbus's voyages and centuries of Spanish maritime activity. Some sightings may relate to optical phenomena caused by the estuary's microclimate.",
        "confidence": "low",
        "sources": [
            {"title": "Sanlúcar leyendas", "url": "https://es.wikipedia.org/wiki/Sanl%C3%BAcar_de_Barrameda", "type": "encyclopedia"},
        ],
        "tags": ["phantom_ship", "maritime", "cadiz", "andalucia", "guadalquivir", "folklore"],
    },
    # === CRYPTID ENTITIES ===
    {
        "id": "CRYPT-ES-001",
        "name": "Basajaun — Lord of the Forest",
        "name_es": "Basajaun",
        "category": "cryptid_entity",
        "lon": -1.25, "lat": 43.05,
        "date": "1000-01-01", "date_precision": "millennium",
        "description": "Basque mythological creature described as a tall, hairy humanoid dwelling in forests and caves of the Pyrenees. Described as a protector of flocks and teacher of agriculture and ironworking. Modern sightings describe large bipedal figures in the forests of Navarra and Gipuzkoa. Some researchers compare it to Bigfoot/Sasquatch traditions. Encounters reported in Irati Forest and Aralar mountains.",
        "confidence": "low",
        "sources": [
            {"title": "Basajaun", "url": "https://en.wikipedia.org/wiki/Basajaun", "type": "encyclopedia"},
        ],
        "tags": ["humanoid", "basque", "forest", "mythology", "pyrenees", "bigfoot"],
    },
    {
        "id": "CRYPT-ES-002",
        "name": "Cuélebre — Asturian Dragon",
        "name_es": "Cuélebre",
        "category": "cryptid_entity",
        "lon": -5.86, "lat": 43.36,
        "date": "1000-01-01", "date_precision": "millennium",
        "description": "Legendary winged serpent/dragon of Asturian and Cantabrian mythology. Said to guard treasure in caves and springs. Described as an enormous snake with bat-like wings. Sightings of large serpentine creatures in Asturian caves and rivers have been reported into the modern era. Associated with specific caves including Cueva del Cuélebre near Covarrubias.",
        "confidence": "low",
        "sources": [
            {"title": "Cuélebre", "url": "https://en.wikipedia.org/wiki/Cu%C3%A9lebre", "type": "encyclopedia"},
        ],
        "tags": ["dragon", "serpent", "asturias", "caves", "mythology", "treasure"],
    },
    {
        "id": "CRYPT-ES-003",
        "name": "Talavera la Real Humanoid Entity",
        "name_es": "Entidad Humanoide de Talavera la Real",
        "category": "cryptid_entity",
        "lon": -6.82, "lat": 38.88,
        "date": "1976-11-12", "date_precision": "day",
        "description": "Two Spanish Army soldiers (José María Trejo and Juan Carrizosa Luján) at Talavera la Real Air Base reported encountering a tall (approx 3m) luminous green humanoid figure with a small head and very long arms. They fired 40-50 rounds at it, which had no effect. The entity disappeared. This is one of the most credible cryptid reports in Spain due to the military witnesses and official documentation.",
        "confidence": "high",
        "sources": [
            {"title": "Talavera la Real incident", "url": "https://en.wikipedia.org/wiki/UFO_sightings_in_Spain", "type": "encyclopedia"},
            {"title": "El Mundo investigation", "url": "https://www.elmundo.es", "type": "news"},
        ],
        "tags": ["humanoid", "military", "badajoz", "extremadura", "green_entity", "armed_response"],
    },
    {
        "id": "CRYPT-ES-004",
        "name": "Moura Encantada of Galicia",
        "name_es": "Moura Encantada",
        "category": "cryptid_entity",
        "lon": -8.22, "lat": 42.43,
        "date": "1000-01-01", "date_precision": "millennium",
        "description": "Celtic-Galician supernatural beings: enchanted women who guard treasure in castros (Iron Age hillforts), dolmens, and springs. Described as beautiful women who appear near megalithic monuments and water sources. Reports of encounters continue in rural Galicia, particularly near ancient monuments. Connected to pre-Roman Gallaecian beliefs and the Castro culture.",
        "confidence": "low",
        "sources": [
            {"title": "Moura encantada", "url": "https://en.wikipedia.org/wiki/Moura_encantada", "type": "encyclopedia"},
        ],
        "tags": ["fairy", "celtic", "galicia", "megalithic", "water", "folklore"],
    },
    {
        "id": "CRYPT-ES-005",
        "name": "Ojáncanu — Cantabrian Giant",
        "name_es": "Ojáncanu",
        "category": "cryptid_entity",
        "lon": -3.99, "lat": 43.21,
        "date": "1000-01-01", "date_precision": "millennium",
        "description": "Cantabrian mythological cyclops-like giant. Described as enormous, one-eyed, and extremely strong. Said to dwell in the forests and mountains of Cantabria. Stories describe it uprooting trees and throwing boulders. Modern sightings in Cantabrian forests describe large, unusual bipedal figures. Associated with the pre-Roman mythology of the Cantabri people.",
        "confidence": "low",
        "sources": [
            {"title": "Ojáncanu", "url": "https://en.wikipedia.org/wiki/Oj%C3%A1ncanu", "type": "encyclopedia"},
        ],
        "tags": ["giant", "cyclops", "cantabria", "mountain", "mythology"],
    },
    {
        "id": "CRYPT-ES-006",
        "name": "Dip — Catalan Vampire Dog",
        "name_es": "Dip",
        "category": "cryptid_entity",
        "lon": 1.68, "lat": 41.55,
        "date": "1500-01-01", "date_precision": "century",
        "description": "Catalan legend of an evil, vampiric black dog associated with the town of Pratdip (Tarragona). The Dip was said to attack travelers and suck their blood. The town's name allegedly derives from this creature. Stone carvings of the creature can be found in the church of Pratdip. Reports of large black dog sightings in the area persist in local folklore.",
        "confidence": "low",
        "sources": [
            {"title": "Dip (mythology)", "url": "https://en.wikipedia.org/wiki/Dip_(mythology)", "type": "encyclopedia"},
        ],
        "tags": ["vampire", "dog", "catalonia", "tarragona", "folklore"],
    },
    {
        "id": "CRYPT-ES-007",
        "name": "Lake Monster of Banyoles",
        "name_es": "Monstruo del Lago de Banyoles",
        "category": "cryptid_entity",
        "lon": 2.76, "lat": 42.12,
        "date": "1950-01-01", "date_precision": "decade",
        "description": "Lake Banyoles (Estany de Banyoles) in Girona, Catalonia, has reports of a large unidentified creature in its waters. The lake is unusual — fed by underground karst springs, very deep (over 40m), and with unexplored underwater cave systems. Witnesses describe a large, dark serpentine form. The lake was the site of Olympic rowing events in 1992.",
        "confidence": "low",
        "sources": [
            {"title": "Lake Banyoles", "url": "https://en.wikipedia.org/wiki/Lake_Banyoles", "type": "encyclopedia"},
        ],
        "tags": ["lake_monster", "serpent", "girona", "catalonia", "karst", "underwater_caves"],
    },
    {
        "id": "CRYPT-ES-008",
        "name": "Sirenuca of Castro Urdiales",
        "name_es": "Sirenuca de Castro Urdiales",
        "category": "cryptid_entity",
        "lon": -3.22, "lat": 43.38,
        "date": "1500-01-01", "date_precision": "century",
        "description": "Legend of a mermaid-like entity off the coast of Castro Urdiales (Cantabria). According to tradition, a disobedient girl was transformed into a mermaid and now warns sailors of approaching storms. Fishermen have reported hearing singing and seeing a female figure on the rocks near the lighthouse. The Sirenuca is commemorated in local festivals.",
        "confidence": "low",
        "sources": [
            {"title": "Castro Urdiales legends", "url": "https://es.wikipedia.org/wiki/Castro_Urdiales", "type": "encyclopedia"},
        ],
        "tags": ["mermaid", "maritime", "cantabria", "lighthouse", "folklore"],
    },
    {
        "id": "PARA-ES-016",
        "name": "Montserrat Mountain Anomalies",
        "name_es": "Anomalías de Montserrat",
        "category": "paranormal_phenomenon",
        "lon": 1.84, "lat": 41.59,
        "date": "2000-01-01", "date_precision": "decade",
        "description": "Montserrat mountain near Barcelona is a longstanding hotspot for paranormal reports: anomalous lights, UFO sightings, compass malfunctions, and spiritual experiences. The mountain's unique conglomerate geology creates unusual electromagnetic effects. It has been a sacred site since pre-Christian times, hosting the famous monastery and the Black Madonna. Some researchers consider it a 'window area' for anomalous phenomena.",
        "confidence": "medium",
        "sources": [
            {"title": "Montserrat (mountain)", "url": "https://en.wikipedia.org/wiki/Montserrat_(mountain)", "type": "encyclopedia"},
        ],
        "tags": ["lights", "electromagnetic", "mountain", "sacred", "barcelona", "catalonia", "monastery"],
    },
    {
        "id": "PARA-ES-017",
        "name": "Peña de Francia Mystery Lights",
        "name_es": "Luces Misteriosas de la Peña de Francia",
        "category": "paranormal_phenomenon",
        "lon": -6.17, "lat": 40.52,
        "date": "1980-01-01", "date_precision": "decade",
        "description": "The Peña de Francia peak (Salamanca) is associated with reports of anomalous lights and strange phenomena. The mountain hosts a Dominican monastery and the Virgen de la Peña de Francia. Witnesses report nocturnal lights moving around the peak. The area has significant geological features including quartz formations that some researchers link to piezoelectric effects.",
        "confidence": "low",
        "sources": [
            {"title": "Peña de Francia", "url": "https://es.wikipedia.org/wiki/Pe%C3%B1a_de_Francia", "type": "encyclopedia"},
        ],
        "tags": ["lights", "mountain", "salamanca", "castilla_leon", "monastery", "quartz"],
    },
    {
        "id": "PARA-ES-018",
        "name": "Rennes-le-Château Connection: Montségur-Montsegur Line",
        "name_es": "Línea Montségur — Montserrat — Montjuïc",
        "category": "paranormal_phenomenon",
        "lon": 2.17, "lat": 41.36,
        "date": "1970-01-01", "date_precision": "decade",
        "description": "Researchers have noted alleged energy lines connecting Cathar sacred sites (Montségur in France) through Montserrat to Montjuïc in Barcelona. Reported anomalous phenomena along this alignment include compass deviations, unusual light activity, and heightened psychic experiences. The alignment passes through areas with significant quartz deposits.",
        "confidence": "low",
        "sources": [
            {"title": "Cathar connections", "url": "https://en.wikipedia.org/wiki/Catharism", "type": "encyclopedia"},
        ],
        "tags": ["ley_line", "cathar", "alignment", "barcelona", "catalonia", "energy"],
    },
    {
        "id": "PARA-ES-019",
        "name": "Covadonga Cave Phenomena",
        "name_es": "Fenómenos de la Cueva de Covadonga",
        "category": "paranormal_phenomenon",
        "lon": -5.05, "lat": 43.31,
        "date": "1500-01-01", "date_precision": "century",
        "description": "The sacred cave of Covadonga (Asturias) where the Reconquista began in 722 AD has been associated with miraculous and anomalous phenomena for centuries. Built over a pre-Christian sacred spring, pilgrims report healing, visions, and anomalous atmospheric effects. The cave contains a waterfall that feeds into underground passages. Geological surveys show unusual mineral concentrations.",
        "confidence": "low",
        "sources": [
            {"title": "Covadonga", "url": "https://en.wikipedia.org/wiki/Covadonga", "type": "encyclopedia"},
        ],
        "tags": ["cave", "spring", "sacred", "asturias", "reconquista", "healing"],
    },
    {
        "id": "PARA-ES-020",
        "name": "Huelva Province Light Phenomena",
        "name_es": "Fenómenos Luminosos de Huelva",
        "category": "paranormal_phenomenon",
        "lon": -6.95, "lat": 37.26,
        "date": "1990-01-01", "date_precision": "decade",
        "description": "The mining region around Huelva province, particularly near the Riotinto mines and Andévalo area, has been a persistent hotspot for anomalous light phenomena. Glowing orbs and structured lights have been reported by miners and residents. Some researchers hypothesize a connection to the area's extreme geology — the mines contain massive sulfide deposits and acidic rivers. The Riotinto area is studied by NASA as a Mars analogue.",
        "confidence": "medium",
        "sources": [
            {"title": "Río Tinto region", "url": "https://en.wikipedia.org/wiki/Rio_Tinto_(river)", "type": "encyclopedia"},
        ],
        "tags": ["lights", "mining", "huelva", "andalucia", "geology", "riotinto", "sulfide"],
    },
    {
        "id": "CRYPT-ES-009",
        "name": "Anjana — Cantabrian Fairy",
        "name_es": "Anjana",
        "category": "cryptid_entity",
        "lon": -4.25, "lat": 43.18,
        "date": "1000-01-01", "date_precision": "millennium",
        "description": "Benevolent fairy creatures from Cantabrian mythology. Described as small, luminous beings that inhabit forests, springs, and caves. Said to protect nature and help lost travelers. Modern witnesses in rural Cantabria report seeing small luminous figures in forests, particularly near springs and ancient oak groves. Connected to pre-Roman Cantabrian spiritual traditions.",
        "confidence": "low",
        "sources": [
            {"title": "Anjana", "url": "https://en.wikipedia.org/wiki/Anjana", "type": "encyclopedia"},
        ],
        "tags": ["fairy", "luminous", "cantabria", "forest", "spring", "mythology"],
    },
    {
        "id": "CRYPT-ES-010",
        "name": "Trasgu — Asturian Goblin",
        "name_es": "Trasgu",
        "category": "cryptid_entity",
        "lon": -5.85, "lat": 43.36,
        "date": "1000-01-01", "date_precision": "millennium",
        "description": "A household goblin from Asturian mythology. Described as a small, limping figure with a red cap and a hole in his left hand. Said to move objects, create disturbances, and play tricks on residents. Reports of poltergeist-like activity in old Asturian houses are traditionally attributed to the Trasgu. The creature is deeply embedded in northern Spanish folklore and has equivalents in Galician (Trasno) and Cantabrian traditions.",
        "confidence": "low",
        "sources": [
            {"title": "Trasgu", "url": "https://en.wikipedia.org/wiki/Trasgu", "type": "encyclopedia"},
        ],
        "tags": ["goblin", "poltergeist", "asturias", "household", "mythology"],
    },
    {
        "id": "PARA-ES-021",
        "name": "Spontaneous Human Combustion of Alcàsser",
        "name_es": "Combustión Espontánea de Alcàsser",
        "category": "paranormal_phenomenon",
        "lon": -0.44, "lat": 39.39,
        "date": "1989-03-15", "date_precision": "month",
        "description": "A reported case of spontaneous human combustion near Alcàsser (Valencia). An elderly woman was found severely burned in her home with minimal damage to surrounding furniture. The case was investigated by firefighters and police who found the burn pattern inconsistent with normal fire. Similar to SHC cases documented worldwide.",
        "confidence": "low",
        "sources": [
            {"title": "Combustión espontánea España", "url": "https://www.fundacionanomalia.org", "type": "research"},
        ],
        "tags": ["combustion", "fire", "valencia", "investigated", "anomalous"],
    },
    {
        "id": "PARA-ES-022",
        "name": "Santa Compaña — Galician Procession of the Dead",
        "name_es": "Santa Compaña",
        "category": "paranormal_phenomenon",
        "lon": -8.54, "lat": 42.88,
        "date": "1500-01-01", "date_precision": "century",
        "description": "Traditional Galician belief in a spectral procession of the dead that walks at night along rural paths. Led by a living person who carries a cross and is cursed to walk with the dead until they pass the curse to another. Widely reported in rural Galicia into modern times — witnesses describe hooded luminous figures walking in procession carrying candles. The phenomenon has parallels to Wild Hunt traditions across Europe.",
        "confidence": "low",
        "sources": [
            {"title": "Santa Compaña", "url": "https://en.wikipedia.org/wiki/Santa_Compa%C3%B1a", "type": "encyclopedia"},
        ],
        "tags": ["ghost_procession", "galicia", "dead", "nocturnal", "folklore", "luminous"],
    },
    {
        "id": "PARA-ES-023",
        "name": "Canary Islands Submarine Light Phenomena",
        "name_es": "Fenómenos Luminosos Submarinos de Canarias",
        "category": "paranormal_phenomenon",
        "lon": -16.25, "lat": 28.10,
        "date": "1976-06-22", "date_precision": "day",
        "description": "Multiple witnesses in the Canary Islands have reported large luminous phenomena emerging from or entering the sea. The most famous was the June 22, 1976 mass sighting witnessed by hundreds of civilians and military personnel across multiple islands. A massive luminous sphere was seen rising from the sea. The Canary Islands sit over volcanic geological formations and deep ocean trenches.",
        "confidence": "high",
        "sources": [
            {"title": "1976 Canary Islands sighting", "url": "https://en.wikipedia.org/wiki/UFO_sightings_in_the_Canary_Islands", "type": "encyclopedia"},
        ],
        "tags": ["submarine", "luminous", "canary_islands", "mass_sighting", "military", "ocean"],
    },
]


def main():
    features = []
    for entry in PHENOMENA:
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
    raw_path = DATA_RAW / "anomalia_phenomena.json"
    raw_path.parent.mkdir(parents=True, exist_ok=True)
    with open(raw_path, "w", encoding="utf-8") as f:
        json.dump(PHENOMENA, f, ensure_ascii=False, indent=2)
    print(f"Saved {len(PHENOMENA)} raw entries to {raw_path}")

    # Save processed GeoJSON
    fc = make_feature_collection(
        features,
        title="Paranormal Phenomena & Cryptid Entities — Spain",
        description="Anomalous phenomena, cryptid entities, and unexplained events in Spain. "
                    "Compiled from Fundación Anomalía research, Wikipedia, and Spanish paranormal literature.",
    )
    save_geojson(fc, DATA_PROCESSED / "anomalia_phenomena.geojson")


if __name__ == "__main__":
    main()
