"""
Task 2.5: Merge all paranormal data sources into a unified paranormal.geojson layer.

Inputs:
  - data/seed/spain_paranormal_seed.geojson (42 seed entries)
  - data/processed/kaggle_ufo_enriched.geojson (Kaggle/NUFORC UFO sightings)
  - data/processed/airforce_cases.geojson (Air Force declassified cases)
  - data/processed/anomalia_phenomena.geojson (Paranormal phenomena & cryptids)
  - data/processed/haunted_locations.geojson (Haunted locations)

Output:
  - data/processed/paranormal.geojson (unified, deduplicated)

Deduplication strategy:
  - Two features match if: same category AND coordinates within 0.01° AND date year overlap
  - When duplicates found, keep the one with higher confidence
  - Cross-source matches raise confidence to at least "medium"
"""

import sys
import json
from pathlib import Path
from collections import defaultdict

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from scripts.utils import (
    make_feature_collection, save_geojson, load_geojson,
    feature_hash, coords_in_spain,
    DATA_SEED, DATA_PROCESSED
)

CONFIDENCE_RANK = {"high": 3, "medium": 2, "low": 1}

INPUT_FILES = [
    ("Seed data", DATA_SEED / "spain_paranormal_seed.geojson"),
    ("Kaggle UFO", DATA_PROCESSED / "kaggle_ufo_enriched.geojson"),
    ("Air Force", DATA_PROCESSED / "airforce_cases.geojson"),
    ("Anomalía/Phenomena", DATA_PROCESSED / "anomalia_phenomena.geojson"),
    ("Haunted locations", DATA_PROCESSED / "haunted_locations.geojson"),
    ("Expanded paranormal", DATA_PROCESSED / "expanded_paranormal.geojson"),
    ("Additional paranormal", DATA_PROCESSED / "additional_paranormal.geojson"),
    ("GEIPAN border cases", DATA_PROCESSED / "geipan_border_cases.geojson"),
]


def extract_year(date_str):
    if not date_str:
        return None
    try:
        return int(date_str[:4])
    except (ValueError, TypeError):
        return None


def dedup_key(feat):
    """Generate a key for deduplication: category + rounded coords + approximate year."""
    props = feat["properties"]
    coords = feat["geometry"]["coordinates"]
    cat = props.get("category", "unknown")
    lon_r = round(coords[0], 2)
    lat_r = round(coords[1], 2)
    year = extract_year(props.get("date", ""))
    return f"{cat}:{lon_r}:{lat_r}:{year or 'nodate'}"


def merge_features(existing, new_feat):
    """Merge two duplicate features, keeping the richer one."""
    e_conf = CONFIDENCE_RANK.get(existing["properties"].get("confidence", "low"), 1)
    n_conf = CONFIDENCE_RANK.get(new_feat["properties"].get("confidence", "low"), 1)

    # Keep the one with higher confidence as base
    if n_conf > e_conf:
        base, other = new_feat, existing
    else:
        base, other = existing, new_feat

    # Merge sources
    existing_urls = {s.get("url") for s in base["properties"].get("sources", []) if s.get("url")}
    for src in other["properties"].get("sources", []):
        if src.get("url") and src["url"] not in existing_urls:
            base["properties"]["sources"].append(src)
            existing_urls.add(src["url"])

    # Merge tags
    existing_tags = set(base["properties"].get("tags", []))
    for tag in other["properties"].get("tags", []):
        if tag not in existing_tags:
            base["properties"]["tags"].append(tag)

    # If corroborated by multiple sources, raise confidence to at least medium
    if len(base["properties"].get("sources", [])) >= 2:
        if CONFIDENCE_RANK.get(base["properties"]["confidence"], 1) < 2:
            base["properties"]["confidence"] = "medium"

    # Use longer description
    if len(other["properties"].get("description", "")) > len(base["properties"].get("description", "")):
        base["properties"]["description"] = other["properties"]["description"]

    return base


def main():
    all_features = []
    source_counts = {}

    for label, path in INPUT_FILES:
        if not path.exists():
            print(f"  SKIP: {label} — file not found: {path}")
            source_counts[label] = 0
            continue
        data = load_geojson(path)
        features = data.get("features", [])
        source_counts[label] = len(features)
        print(f"  Loaded {len(features)} features from {label}")
        all_features.extend(features)

    print(f"\nTotal features before dedup: {len(all_features)}")

    # Validate: all coordinates must be in Spain
    valid_features = []
    out_of_bounds = 0
    for feat in all_features:
        coords = feat["geometry"]["coordinates"]
        if coords_in_spain(coords[0], coords[1]):
            valid_features.append(feat)
        else:
            out_of_bounds += 1
            name = feat["properties"].get("name", "unknown")
            print(f"  OUT OF BOUNDS: {name} ({coords[1]:.2f}°N, {coords[0]:.2f}°E)")

    if out_of_bounds:
        print(f"  Removed {out_of_bounds} out-of-bounds features")

    # Deduplicate
    seen = {}
    for feat in valid_features:
        key = dedup_key(feat)
        if key in seen:
            seen[key] = merge_features(seen[key], feat)
        else:
            seen[key] = feat

    deduped = list(seen.values())
    print(f"After dedup: {len(deduped)} unique features (removed {len(valid_features) - len(deduped)} duplicates)")

    # Reassign sequential IDs to avoid conflicts
    # Group by prefix
    prefix_counters = defaultdict(int)
    for feat in deduped:
        old_id = feat["properties"]["id"]
        # Extract prefix (e.g., "UFO-ES", "HAUNT-ES", "PARA-ES", "CRYPT-ES")
        parts = old_id.split("-")
        if len(parts) >= 2:
            prefix = f"{parts[0]}-ES"
        else:
            prefix = "PARA-ES"
        prefix_counters[prefix] += 1
        feat["properties"]["id"] = f"{prefix}-{prefix_counters[prefix]:03d}"

    # Sort by date (oldest first), then by category
    def sort_key(feat):
        props = feat["properties"]
        date = props.get("date", "9999-99-99")
        cat = props.get("category", "zzz")
        return (cat, date)

    deduped.sort(key=sort_key)

    # Stats
    categories = defaultdict(int)
    confidences = defaultdict(int)
    for feat in deduped:
        categories[feat["properties"]["category"]] += 1
        confidences[feat["properties"]["confidence"]] += 1

    print("\n=== MERGE STATISTICS ===")
    print(f"Total unique features: {len(deduped)}")
    print("\nBy source:")
    for label, count in source_counts.items():
        print(f"  {label}: {count}")
    print("\nBy category:")
    for cat, count in sorted(categories.items()):
        print(f"  {cat}: {count}")
    print("\nBy confidence:")
    for conf, count in sorted(confidences.items(), key=lambda x: CONFIDENCE_RANK.get(x[0], 0), reverse=True):
        print(f"  {conf}: {count}")

    acceptance = len(deduped) >= 200
    print(f"\nAcceptance criteria (>=200 features): {'PASS' if acceptance else 'FAIL'} ({len(deduped)})")

    # Save
    fc = make_feature_collection(
        deduped,
        title="Paranormal Sightings in Spain — Unified Layer",
        description=(
            "Unified dataset of paranormal events in Spain including UFO sightings, "
            "haunted locations, anomalous phenomena, and cryptid entities. "
            "Compiled from Spanish Air Force declassified files, NUFORC reports, "
            "Wikipedia, Fundación Anomalía research, and curated web sources."
        ),
    )
    save_geojson(fc, DATA_PROCESSED / "paranormal.geojson")
    print(f"\nOutput: {DATA_PROCESSED / 'paranormal.geojson'}")


if __name__ == "__main__":
    main()
