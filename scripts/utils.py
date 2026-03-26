"""Shared utilities for Spain Paranormal-Ancient-Geological Map project."""

import json
import hashlib
from datetime import datetime
from pathlib import Path
from geopy.geocoders import Nominatim
from geopy.extra.rate_limiter import RateLimiter

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_RAW = PROJECT_ROOT / "data" / "raw"
DATA_PROCESSED = PROJECT_ROOT / "data" / "processed"
DATA_SEED = PROJECT_ROOT / "data" / "seed"

# Spain bounding box (W, S, E, N)
SPAIN_BBOX = (-18.2, 27.6, 4.4, 43.8)

geolocator = Nominatim(
    user_agent="spain-paranormal-geological-map/0.1 (research project)"
)
geocode = RateLimiter(geolocator.geocode, min_delay_seconds=1.5)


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
        try:
            result = geocode(
                q,
                viewbox=f"{SPAIN_BBOX[0]},{SPAIN_BBOX[1]},{SPAIN_BBOX[2]},{SPAIN_BBOX[3]}",
                bounded=True,
                country_codes="es",
            )
            if result:
                return {
                    "lat": result.latitude,
                    "lon": result.longitude,
                    "display_name": result.address,
                    "query_used": q,
                    "confidence": "high" if municipality else "medium",
                }
        except Exception as e:
            print(f"  Geocode error for '{q}': {e}")
    return None


def coords_in_spain(lon, lat):
    """Check if coordinates fall within Spain's bounding box."""
    return SPAIN_BBOX[0] <= lon <= SPAIN_BBOX[2] and SPAIN_BBOX[1] <= lat <= SPAIN_BBOX[3]


def make_feature(id_, name, name_es, category, lon, lat, description,
                 confidence="low", date=None, date_precision=None,
                 sources=None, tags=None, **extra):
    """Create a GeoJSON Feature dict conforming to our schema."""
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
        "geometry": {"type": "Point", "coordinates": [lon, lat]},
        "properties": props,
    }


def make_feature_collection(features, title="", description=""):
    """Wrap a list of features in a GeoJSON FeatureCollection."""
    return {
        "type": "FeatureCollection",
        "metadata": {
            "title": title,
            "description": description,
            "generated": datetime.utcnow().isoformat() + "Z",
            "count": len(features),
        },
        "features": features,
    }


def save_geojson(data, path):
    """Save a GeoJSON dict to a file."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"Saved {len(data.get('features', []))} features to {path}")


def load_geojson(path):
    """Load a GeoJSON file."""
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def feature_hash(feat):
    """Generate a dedup hash from category + rounded coords + year."""
    props = feat["properties"]
    coords = feat["geometry"]["coordinates"]
    key = f"{props.get('category', '')}:{round(coords[0], 2)}:{round(coords[1], 2)}"
    if props.get("date"):
        key += f":{props['date'][:4]}"
    return hashlib.md5(key.encode()).hexdigest()


def load_seed_data():
    """Load the seed GeoJSON and return features list."""
    seed_path = DATA_SEED / "spain_paranormal_seed.geojson"
    return load_geojson(seed_path)["features"]
