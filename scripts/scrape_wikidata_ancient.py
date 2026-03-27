"""
Task 10.1: Query Wikidata SPARQL for prehistoric & ancient sites in Spain.

Runs targeted SPARQL queries (one per type) to avoid the 60-second timeout.
Maps Wikidata types to our schema categories.

Correct QIDs verified 2026-03-27:
  Q101659  dolmen          (1635 in Spain)
  Q193475  menhir          (328 in Spain)
  Q164240  megalith        (164 in Spain)
  Q261201  beehive tomb    (24 in Spain)
  Q1234547 talaiot         (119 in Spain)
  Q744099  hillfort        (562 in Spain)
  Q192601  oppidum         (13 in Spain)
  Q1211146 rock art        (619 in Spain)
  Q200141  necropolis      (273 in Spain)

Outputs:
  data/raw/wikidata_ancient_spain.json
  data/processed/wikidata_ancient.geojson
"""

import sys
import json
import re
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from scripts.utils import (
    make_feature, make_feature_collection, save_geojson,
    coords_in_spain, DATA_RAW, DATA_PROCESSED
)

try:
    from SPARQLWrapper import SPARQLWrapper, JSON as SPARQL_JSON
except ImportError:
    print("SPARQLWrapper not found. Install with: pip install sparqlwrapper")
    sys.exit(1)

SPARQL_ENDPOINT = "https://query.wikidata.org/sparql"
USER_AGENT = "spain-paranormal-geological-map/0.1 (research project)"

# Correct Wikidata type QID -> our schema category mapping
TYPE_TO_CATEGORY = {
    "Q101659":  "megalithic",            # dolmen
    "Q193475":  "megalithic",            # menhir
    "Q164240":  "megalithic",            # megalith
    "Q261201":  "megalithic",            # beehive tomb
    "Q1234547": "megalithic",            # talaiot (Balearic)
    "Q744099":  "fortified_settlement",  # hillfort
    "Q192601":  "fortified_settlement",  # oppidum
    "Q1211146": "cave_site",             # rock art
    "Q214334":  "cave_site",             # cave painting
    "Q200141":  "megalithic",            # necropolis
}

# Each tuple: (query_name, type_qid, limit)
# Large types are split with OFFSET
SINGLE_TYPE_QUERIES = [
    ("dolmen_1",    "Q101659",  1000, 0),
    ("dolmen_2",    "Q101659",  700,  1000),
    ("menhir",      "Q193475",  400,  0),
    ("megalith",    "Q164240",  300,  0),
    ("beehive_tomb","Q261201",  50,   0),
    ("talaiot",     "Q1234547", 200,  0),
    ("hillfort_1",  "Q744099",  600,  0),
    ("rock_art_1",  "Q1211146", 700,  0),
    ("necropolis",  "Q200141",  400,  0),
    ("oppidum",     "Q192601",  30,   0),
]

COORD_RE = re.compile(r"Point\(([^ ]+) ([^ ]+)\)")

QUERY_TEMPLATE = """
SELECT ?item ?itemLabel ?itemLabelEs ?coord WHERE {{
  ?item wdt:P17 wd:Q29; wdt:P625 ?coord; wdt:P31 wd:{type_qid}.
  SERVICE wikibase:label {{ bd:serviceParam wikibase:language "en".
    ?item rdfs:label ?itemLabel. }}
  OPTIONAL {{ ?item rdfs:label ?itemLabelEs. FILTER(LANG(?itemLabelEs)="es") }}
}} LIMIT {limit} OFFSET {offset}
"""


def run_sparql_query(query_name, sparql_text):
    """Run a SPARQL query, return list of result bindings."""
    sparql = SPARQLWrapper(SPARQL_ENDPOINT, agent=USER_AGENT)
    sparql.setQuery(sparql_text)
    sparql.setReturnFormat(SPARQL_JSON)
    sparql.setTimeout(90)
    print(f"  [{query_name}] querying...")
    try:
        results = sparql.query().convert()
        bindings = results["results"]["bindings"]
        print(f"  [{query_name}] {len(bindings)} raw results")
        return bindings
    except Exception as e:
        print(f"  [{query_name}] ERROR: {e}")
        return []


def parse_qid(uri):
    return uri.split("/")[-1]


def bindings_to_features(bindings, type_qid):
    """Convert SPARQL result bindings to GeoJSON features."""
    features = []
    seen_qids = set()
    category = TYPE_TO_CATEGORY.get(type_qid, "megalithic")

    for b in bindings:
        item_uri = b.get("item", {}).get("value", "")
        qid = parse_qid(item_uri)
        if not qid or qid in seen_qids:
            continue
        seen_qids.add(qid)

        coord_val = b.get("coord", {}).get("value", "")
        m = COORD_RE.search(coord_val)
        if not m:
            continue
        lon, lat = float(m.group(1)), float(m.group(2))
        if not coords_in_spain(lon, lat):
            continue

        name = b.get("itemLabel", {}).get("value", qid)
        name_es = b.get("itemLabelEs", {}).get("value", None)

        description = (
            f"Ancient site in Spain ({category.replace('_', ' ')}). "
            f"Source: Wikidata {qid}."
        )

        feat = make_feature(
            id_=f"ANCH-WD-{qid}",
            name=name,
            name_es=name_es or name,
            category=category,
            lon=lon,
            lat=lat,
            description=description,
            confidence="medium",
            date=None,
            date_precision="millennium",
            sources=[{
                "title": f"Wikidata — {name}",
                "url": f"https://www.wikidata.org/wiki/{qid}",
                "type": "database"
            }],
            tags=["wikidata", "ancient", category, type_qid],
        )
        features.append(feat)
    return features


def main():
    all_raw = []
    all_features = []
    global_seen_ids = set()

    for query_name, type_qid, limit, offset in SINGLE_TYPE_QUERIES:
        sparql_text = QUERY_TEMPLATE.format(
            type_qid=type_qid, limit=limit, offset=offset
        )
        bindings = run_sparql_query(query_name, sparql_text)
        all_raw.extend(bindings)

        features = bindings_to_features(bindings, type_qid)
        # Global dedup across all queries by feature ID
        new_feats = []
        for f in features:
            fid = f["properties"]["id"]
            if fid not in global_seen_ids:
                global_seen_ids.add(fid)
                new_feats.append(f)
        print(f"  [{query_name}] {len(new_feats)} new unique features in Spain")
        all_features.extend(new_feats)
        time.sleep(3)  # be polite to Wikidata

    print(f"\nTotal: {len(all_features)} unique features within Spain bbox")

    # Save raw
    raw_path = DATA_RAW / "wikidata_ancient_spain.json"
    raw_path.parent.mkdir(parents=True, exist_ok=True)
    with open(raw_path, "w", encoding="utf-8") as f:
        json.dump(all_raw, f, ensure_ascii=False, indent=2)
    print(f"Saved raw JSON ({len(all_raw)} bindings) -> {raw_path}")

    # Save processed GeoJSON
    fc = make_feature_collection(
        all_features,
        title="Wikidata Ancient Sites -- Spain",
        description="Prehistoric and ancient sites in Spain sourced from Wikidata SPARQL (task 10.1)"
    )
    save_geojson(fc, DATA_PROCESSED / "wikidata_ancient.geojson")


if __name__ == "__main__":
    main()
