"""
Task 10.2: Merge Wikidata ancient sites with existing ancient_monuments.geojson.

Deduplication rule: same category + coords within 0.01 degrees -> keep higher-confidence
entry and merge sources list.

Input files (in priority order):
  data/processed/ancient_monuments.geojson  (hand-curated, high/medium confidence)
  data/processed/wikidata_ancient.geojson   (Wikidata bulk, medium confidence)

Output:
  data/processed/ancient_monuments.geojson  (overwritten with merged result)

Acceptance: >= 400 unique features.
"""

import sys
import json
from pathlib import Path
from collections import defaultdict

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from scripts.utils import (
    make_feature_collection, save_geojson, load_geojson,
    coords_in_spain, DATA_PROCESSED
)

CONFIDENCE_RANK = {"high": 3, "medium": 2, "low": 1}

# Deduplication tolerance in degrees (~1 km)
COORD_TOLERANCE = 0.01

INPUT_FILES = [
    ("Existing ancient monuments", DATA_PROCESSED / "ancient_monuments.geojson"),
    ("Wikidata ancient sites",     DATA_PROCESSED / "wikidata_ancient.geojson"),
]


def coord_key(lon, lat):
    """Round coordinates to dedup grid."""
    return (round(lon / COORD_TOLERANCE), round(lat / COORD_TOLERANCE))


def merge_sources(sources_a, sources_b):
    """Merge two sources lists, deduplicating by URL."""
    seen_urls = set()
    merged = []
    for src in (sources_a or []) + (sources_b or []):
        url = src.get("url", "")
        if url not in seen_urls:
            seen_urls.add(url)
            merged.append(src)
    return merged


def merge_tags(tags_a, tags_b):
    return list(set((tags_a or []) + (tags_b or [])))


def main():
    all_features = []

    for label, path in INPUT_FILES:
        if not path.exists():
            print(f"WARN: {path} not found, skipping")
            continue
        data = load_geojson(path)
        feats = data.get("features", [])
        print(f"Loaded {len(feats):>5} features from {label}")
        all_features.extend(feats)

    print(f"\nTotal before dedup: {len(all_features)}")

    # Deduplication: bucket by (category, coord_key)
    # Key -> list of features in that bucket
    buckets = defaultdict(list)
    for feat in all_features:
        props = feat["properties"]
        coords = feat["geometry"]["coordinates"]
        cat = props.get("category", "")
        key = (cat, coord_key(coords[0], coords[1]))
        buckets[key].append(feat)

    merged = []
    for key, group in buckets.items():
        if len(group) == 1:
            merged.append(group[0])
        else:
            # Keep highest-confidence feature, merge sources and tags
            group.sort(
                key=lambda f: CONFIDENCE_RANK.get(f["properties"].get("confidence", "low"), 0),
                reverse=True
            )
            winner = group[0]
            for other in group[1:]:
                op = other["properties"]
                wp = winner["properties"]
                wp["sources"] = merge_sources(wp.get("sources", []), op.get("sources", []))
                wp["tags"] = merge_tags(wp.get("tags", []), op.get("tags", []))
            merged.append(winner)

    # Validate all coordinates are within Spain bbox
    valid = [f for f in merged if coords_in_spain(*f["geometry"]["coordinates"])]
    dropped = len(merged) - len(valid)
    if dropped:
        print(f"Dropped {dropped} features outside Spain bbox")

    print(f"Unique features after dedup: {len(valid)}")

    if len(valid) < 400:
        print(f"WARNING: Only {len(valid)} features — acceptance criteria is >= 400")

    # Count by category
    from collections import Counter
    cats = Counter(f["properties"].get("category", "?") for f in valid)
    print("\nCategory breakdown:")
    for cat, count in sorted(cats.items(), key=lambda x: -x[1]):
        print(f"  {cat:<30} {count}")

    out_path = DATA_PROCESSED / "ancient_monuments.geojson"
    fc = make_feature_collection(
        valid,
        title="Ancient Monuments -- Spain (merged)",
        description=(
            "Prehistoric and ancient sites in Spain. Merged from hand-curated entries "
            "and Wikidata SPARQL bulk export (tasks 3.1-3.5, 10.1-10.2)."
        )
    )
    save_geojson(fc, out_path)
    print(f"\nSaved merged ancient_monuments.geojson with {len(valid)} features")


if __name__ == "__main__":
    main()
