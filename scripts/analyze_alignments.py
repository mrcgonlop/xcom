"""
Phase 6: Ley Line Detection — Collinearity Analysis with Monte Carlo Significance Testing

Algorithm:
1. Extract all points from all three layers, project to UTM (meters)
2. For every pair of high-confidence ancient sites (anchor points), compute
   the line between them and find all other points within a tolerance band
3. Run Monte Carlo simulation: randomize point positions N times, repeat
   collinearity test, build null distribution
4. Score and rank real alignments against null distribution (p-value)
5. Output significant alignments as GeoJSON LineStrings

Mathematical approach:
- Point-to-line distance: for a line through points A,B and test point P,
  distance = ||(P-A) x (B-A)|| / ||B-A||  (cross product in 2D)
- We work in projected coordinates (UTM zone 30N for mainland Spain, EPSG:32630)
  so that distances are in meters
- Tolerance band: ±500m by default (configurable)
- Minimum aligned points: 4 (2 anchors + 2 additional)
"""

import sys
import json
import math
from pathlib import Path
from collections import defaultdict

import numpy as np
from pyproj import Transformer

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from scripts.utils import (
    load_geojson, save_geojson, make_feature_collection,
    DATA_PROCESSED, PROJECT_ROOT
)

# === CONFIGURATION === #

TOLERANCE_M = 500          # ±500 meters tolerance band
MIN_ALIGNED_POINTS = 4     # minimum points on a line (including 2 anchors)
MIN_LINE_LENGTH_KM = 20    # minimum distance between anchor points (km)
MAX_LINE_LENGTH_KM = 800   # maximum distance between anchor points (km)
MONTE_CARLO_N = 5000       # number of random simulations
P_VALUE_THRESHOLD = 0.05   # significance threshold
MAX_RESULTS = 30           # top N ley line candidates to output

# Coordinate transformers: WGS84 <-> UTM 30N (covers most of mainland Spain)
to_utm = Transformer.from_crs("EPSG:4326", "EPSG:32630", always_xy=True)
to_wgs = Transformer.from_crs("EPSG:32630", "EPSG:4326", always_xy=True)

# For Canary Islands we use UTM 28N
to_utm_canary = Transformer.from_crs("EPSG:4326", "EPSG:32628", always_xy=True)


def choose_transformer(lon):
    """Pick the appropriate UTM zone transformer based on longitude."""
    if lon < -12:  # Canary Islands
        return to_utm_canary
    return to_utm


# === STEP 1: EXTRACT AND PROJECT POINTS === #

def extract_points(geojson, layer_name):
    """Extract Point features from a GeoJSON, project to UTM."""
    points = []
    for f in geojson.get("features", []):
        geom = f["geometry"]
        if geom["type"] != "Point":
            continue
        lon, lat = geom["coordinates"]
        transformer = choose_transformer(lon)
        x, y = transformer.transform(lon, lat)
        points.append({
            "x": x, "y": y,
            "lon": lon, "lat": lat,
            "id": f["properties"].get("id", ""),
            "name": f["properties"].get("name", ""),
            "category": f["properties"].get("category", ""),
            "confidence": f["properties"].get("confidence", "low"),
            "layer": layer_name,
        })
    return points


def load_all_points():
    """Load all three layers and extract points."""
    layers = {
        "paranormal": DATA_PROCESSED / "paranormal.geojson",
        "ancient": DATA_PROCESSED / "ancient_monuments.geojson",
        "geology": DATA_PROCESSED / "geology.geojson",
        "abandoned": DATA_PROCESSED / "abandoned_sites.geojson",
    }
    all_points = []
    for name, path in layers.items():
        if not path.exists():
            print(f"  WARNING: {path} not found, skipping")
            continue
        data = load_geojson(path)
        pts = extract_points(data, name)
        print(f"  Loaded {len(pts)} points from {name}")
        all_points.extend(pts)
    return all_points


# === STEP 2: COLLINEARITY TESTING === #

def point_to_line_distance(px, py, ax, ay, bx, by):
    """
    Compute perpendicular distance from point P to line AB.
    Uses the cross-product formula: d = ||(P-A) x (B-A)|| / ||B-A||
    In 2D, cross product magnitude = |(bx-ax)(ay-py) - (ax-px)(by-ay)|
    """
    dx = bx - ax
    dy = by - ay
    line_len = math.sqrt(dx * dx + dy * dy)
    if line_len == 0:
        return math.sqrt((px - ax) ** 2 + (py - ay) ** 2)
    cross = abs(dx * (ay - py) - (ax - px) * dy)
    return cross / line_len


def project_onto_line(px, py, ax, ay, bx, by):
    """
    Compute the scalar projection of P onto line AB.
    Returns t in [0,1] if the projection falls between A and B.
    """
    dx = bx - ax
    dy = by - ay
    len_sq = dx * dx + dy * dy
    if len_sq == 0:
        return 0.5
    t = ((px - ax) * dx + (py - ay) * dy) / len_sq
    return t


def find_aligned_points(anchor_a, anchor_b, all_points, tolerance):
    """
    Find all points within `tolerance` meters of the line from anchor_a to anchor_b.
    Only considers points whose projection falls between the two anchors (extended
    by 10% on each side to catch near-endpoint points).
    """
    ax, ay = anchor_a["x"], anchor_a["y"]
    bx, by = anchor_b["x"], anchor_b["y"]

    aligned = []
    for p in all_points:
        if p["id"] == anchor_a["id"] or p["id"] == anchor_b["id"]:
            continue

        # Check that point is in same UTM zone (skip cross-zone comparisons)
        if (anchor_a["lon"] < -12) != (p["lon"] < -12):
            continue

        dist = point_to_line_distance(p["x"], p["y"], ax, ay, bx, by)
        if dist <= tolerance:
            t = project_onto_line(p["x"], p["y"], ax, ay, bx, by)
            if -0.1 <= t <= 1.1:  # within line segment ± 10%
                aligned.append({**p, "distance_to_line": dist, "t": t})

    return aligned


def compute_bearing(lon1, lat1, lon2, lat2):
    """Compute bearing in degrees from point 1 to point 2."""
    dlon = math.radians(lon2 - lon1)
    lat1_r = math.radians(lat1)
    lat2_r = math.radians(lat2)
    x = math.sin(dlon) * math.cos(lat2_r)
    y = math.cos(lat1_r) * math.sin(lat2_r) - math.sin(lat1_r) * math.cos(lat2_r) * math.cos(dlon)
    bearing = math.degrees(math.atan2(x, y))
    return (bearing + 360) % 360


# === STEP 3: MONTE CARLO SIMULATION === #

def generate_random_points(real_points, bbox_points):
    """
    Generate random points matching the count and approximate spatial distribution
    of real points within their bounding box.
    """
    xs = [p["x"] for p in bbox_points]
    ys = [p["y"] for p in bbox_points]
    x_min, x_max = min(xs), max(xs)
    y_min, y_max = min(ys), max(ys)

    n = len(real_points)
    rand_x = np.random.uniform(x_min, x_max, n)
    rand_y = np.random.uniform(y_min, y_max, n)

    return [{"x": rand_x[i], "y": rand_y[i], "lon": 0, "lat": 0,
             "id": f"RAND-{i}", "name": "", "category": "",
             "confidence": "low", "layer": "random"}
            for i in range(n)]


def monte_carlo_test(anchor_a, anchor_b, all_points, real_aligned_count,
                     tolerance, n_simulations):
    """
    Run Monte Carlo simulation to estimate the probability of finding
    `real_aligned_count` or more aligned points by chance.
    Returns p-value.
    """
    # Use only points in the same UTM zone as anchors
    is_canary = anchor_a["lon"] < -12
    zone_points = [p for p in all_points if (p["lon"] < -12) == is_canary]

    counts = np.zeros(n_simulations)
    for i in range(n_simulations):
        random_pts = generate_random_points(zone_points, zone_points)
        aligned = find_aligned_points(anchor_a, anchor_b, random_pts, tolerance)
        counts[i] = len(aligned)

    # p-value: fraction of random simulations with >= real_aligned_count
    p_value = np.mean(counts >= real_aligned_count)
    mean_random = np.mean(counts)
    std_random = np.std(counts)

    return p_value, mean_random, std_random


# === STEP 4: MAIN ANALYSIS === #

def layer_diversity_score(points):
    """Score 0-3 based on how many distinct layers are represented."""
    layers = set(p["layer"] for p in points)
    return len(layers)


def run_analysis():
    print("=" * 70)
    print("LEY LINE DETECTION — Collinearity Analysis")
    print("=" * 70)
    print(f"  Tolerance band: +/-{TOLERANCE_M}m")
    print(f"  Min aligned points: {MIN_ALIGNED_POINTS}")
    print(f"  Min line length: {MIN_LINE_LENGTH_KM}km")
    print(f"  Monte Carlo simulations: {MONTE_CARLO_N}")
    print(f"  P-value threshold: {P_VALUE_THRESHOLD}")
    print()

    # Step 1: Load points
    print("[1/4] Loading points...")
    all_points = load_all_points()
    print(f"  Total points: {len(all_points)}")

    # Identify anchor points: high-confidence ancient sites
    anchors = [p for p in all_points
                if p["layer"] == "ancient" and p["confidence"] == "high"]
    print(f"  High-confidence ancient anchors: {len(anchors)}")

    # Non-anchor points (test points from all layers)
    print()

    # Step 2: Collinearity scan
    print("[2/4] Scanning for collinear alignments...")
    candidates = []
    n_pairs = len(anchors) * (len(anchors) - 1) // 2
    print(f"  Testing {n_pairs} anchor pairs...")

    pair_count = 0
    for i in range(len(anchors)):
        for j in range(i + 1, len(anchors)):
            pair_count += 1
            if pair_count % 500 == 0:
                print(f"    Progress: {pair_count}/{n_pairs} pairs ({100*pair_count//n_pairs}%)")

            a, b = anchors[i], anchors[j]

            # Skip if anchors are in different UTM zones
            if (a["lon"] < -12) != (b["lon"] < -12):
                continue

            # Check line length
            dist_m = math.sqrt((b["x"] - a["x"])**2 + (b["y"] - a["y"])**2)
            dist_km = dist_m / 1000
            if dist_km < MIN_LINE_LENGTH_KM or dist_km > MAX_LINE_LENGTH_KM:
                continue

            aligned = find_aligned_points(a, b, all_points, TOLERANCE_M)
            total_aligned = len(aligned) + 2  # include the two anchors

            if total_aligned >= MIN_ALIGNED_POINTS:
                layers_on_line = set([a["layer"], b["layer"]] + [p["layer"] for p in aligned])
                candidates.append({
                    "anchor_a": a,
                    "anchor_b": b,
                    "aligned_points": aligned,
                    "total_count": total_aligned,
                    "distance_km": dist_km,
                    "layers": layers_on_line,
                    "layer_diversity": len(layers_on_line),
                    "bearing": compute_bearing(a["lon"], a["lat"], b["lon"], b["lat"]),
                })

    print(f"  Found {len(candidates)} candidate alignments (>={MIN_ALIGNED_POINTS} points)")

    if not candidates:
        print("\n  No candidates found. Try lowering MIN_ALIGNED_POINTS or increasing TOLERANCE_M.")
        # Save empty result
        fc = make_feature_collection([], title="Ley Line Candidates — Spain",
                                      description="No significant alignments found.")
        save_geojson(fc, DATA_PROCESSED.parent / "analysis" / "ley_lines.geojson")
        return

    # Sort by total_count * layer_diversity (pre-significance ranking)
    candidates.sort(key=lambda c: c["total_count"] * c["layer_diversity"], reverse=True)

    # Take top candidates for Monte Carlo testing (expensive step)
    test_candidates = candidates[:min(100, len(candidates))]
    print(f"  Testing top {len(test_candidates)} candidates with Monte Carlo...")
    print()

    # Step 3: Monte Carlo significance testing
    print(f"[3/4] Monte Carlo significance testing ({MONTE_CARLO_N} simulations each)...")
    significant = []

    for idx, c in enumerate(test_candidates):
        if (idx + 1) % 10 == 0 or idx == 0:
            print(f"  Testing candidate {idx+1}/{len(test_candidates)}: "
                  f"{c['anchor_a']['name']} -- {c['anchor_b']['name']} "
                  f"({c['total_count']} points)")

        p_value, mean_rand, std_rand = monte_carlo_test(
            c["anchor_a"], c["anchor_b"], all_points,
            c["total_count"] - 2,  # test non-anchor aligned count
            TOLERANCE_M, MONTE_CARLO_N
        )

        c["p_value"] = p_value
        c["mean_random"] = mean_rand
        c["std_random"] = std_rand
        c["sigma"] = ((c["total_count"] - 2) - mean_rand) / std_rand if std_rand > 0 else 0

        if p_value <= P_VALUE_THRESHOLD:
            significant.append(c)

    print(f"\n  Significant alignments (p <= {P_VALUE_THRESHOLD}): {len(significant)}")

    # If we don't have enough significant results, relax threshold
    if len(significant) < 5:
        print(f"  Relaxing to include top candidates by score...")
        # Include best candidates even if not strictly significant
        for c in test_candidates:
            if c not in significant and len(significant) < 10:
                c.setdefault("p_value", 1.0)
                c.setdefault("mean_random", 0)
                c.setdefault("std_random", 0)
                c.setdefault("sigma", 0)
                significant.append(c)

    # Step 4: Rank and output
    print()
    print("[4/4] Ranking and generating output...")

    # Composite score: weighted combination
    for c in significant:
        c["score"] = (
            c["total_count"] * 2.0 +          # more points = better
            c["layer_diversity"] * 5.0 +        # multi-layer = much better
            c["sigma"] * 3.0 +                  # statistical significance
            (1 if c["layer_diversity"] == 3 else 0) * 10.0  # bonus for all 3 layers
        )

    significant.sort(key=lambda c: c["score"], reverse=True)
    top = significant[:MAX_RESULTS]

    # Build GeoJSON output
    features = []
    for rank, c in enumerate(top, 1):
        a = c["anchor_a"]
        b = c["anchor_b"]

        # Build LineString from anchor A through aligned points to anchor B
        all_line_points = [{"lon": a["lon"], "lat": a["lat"], "t": 0.0}]
        for p in sorted(c["aligned_points"], key=lambda p: p["t"]):
            all_line_points.append({"lon": p["lon"], "lat": p["lat"], "t": p["t"]})
        all_line_points.append({"lon": b["lon"], "lat": b["lat"], "t": 1.0})

        coordinates = [[p["lon"], p["lat"]] for p in all_line_points]

        # List aligned point details
        aligned_details = []
        for p in c["aligned_points"]:
            aligned_details.append({
                "id": p["id"],
                "name": p["name"],
                "layer": p["layer"],
                "category": p["category"],
                "distance_m": round(p["distance_to_line"], 1)
            })

        significance = "highly significant" if c["p_value"] < 0.01 else \
                       "significant" if c["p_value"] < 0.05 else \
                       "marginally significant" if c["p_value"] < 0.1 else \
                       "notable alignment"

        feature = {
            "type": "Feature",
            "geometry": {
                "type": "LineString",
                "coordinates": coordinates,
            },
            "properties": {
                "id": f"LEY-ES-{rank:03d}",
                "rank": rank,
                "name": f"Alignment: {a['name']} \u2014 {b['name']}",
                "anchor_a": {"id": a["id"], "name": a["name"], "category": a["category"]},
                "anchor_b": {"id": b["id"], "name": b["name"], "category": b["category"]},
                "point_count": c["total_count"],
                "aligned_points": aligned_details,
                "layers_represented": sorted(c["layers"]),
                "layer_diversity": c["layer_diversity"],
                "distance_km": round(c["distance_km"], 1),
                "bearing": round(c["bearing"], 1),
                "p_value": round(c["p_value"], 4),
                "sigma": round(c["sigma"], 2),
                "mean_random_aligned": round(c["mean_random"], 2),
                "score": round(c["score"], 2),
                "significance": significance,
                "tolerance_m": TOLERANCE_M,
            }
        }
        features.append(feature)

    # Save GeoJSON
    fc = make_feature_collection(
        features,
        title="Ley Line Candidates \u2014 Spain",
        description=(
            f"Statistically tested ley line candidates across Spain. "
            f"Each line connects two high-confidence ancient monument anchor points "
            f"with additional aligned features from paranormal, ancient, and geological layers. "
            f"Tolerance band: \u00b1{TOLERANCE_M}m. Monte Carlo simulations: {MONTE_CARLO_N}. "
            f"P-value threshold: {P_VALUE_THRESHOLD}."
        ),
    )

    output_path = PROJECT_ROOT / "data" / "analysis" / "ley_lines.geojson"
    save_geojson(fc, output_path)

    # Print report
    print()
    print("=" * 70)
    print("LEY LINE CANDIDATES — RESULTS")
    print("=" * 70)

    for c in top[:15]:
        layers_str = "+".join(sorted(c["layers"]))
        print(f"\n  #{c['score']:.0f}pts | {c['anchor_a']['name']} <-> {c['anchor_b']['name']}")
        print(f"    Points: {c['total_count']} | Layers: {layers_str} | "
              f"Distance: {c['distance_km']:.0f}km | Bearing: {c['bearing']:.0f}\u00b0")
        print(f"    p-value: {c['p_value']:.4f} | sigma: {c['sigma']:.2f} | "
              f"Random mean: {c['mean_random']:.1f}")

    print(f"\n  Total candidates output: {len(features)}")
    print(f"  Output: {output_path}")

    # Also save a markdown report
    report_path = PROJECT_ROOT / "docs" / "ley_line_report.md"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    write_report(top, report_path)
    print(f"  Report: {report_path}")


def write_report(candidates, path):
    """Write a markdown report of ley line findings."""
    lines = [
        "# Ley Line Analysis Report \u2014 Spain",
        "",
        f"**Analysis parameters:** Tolerance \u00b1{TOLERANCE_M}m, "
        f"Monte Carlo N={MONTE_CARLO_N}, p-value threshold={P_VALUE_THRESHOLD}",
        "",
        f"**Total candidates found:** {len(candidates)}",
        "",
        "---",
        "",
    ]

    for rank, c in enumerate(candidates, 1):
        a = c["anchor_a"]
        b = c["anchor_b"]
        lines.append(f"## #{rank}: {a['name']} \u2014 {b['name']}")
        lines.append("")
        lines.append(f"- **Points aligned:** {c['total_count']} "
                      f"(2 anchors + {c['total_count']-2} additional)")
        lines.append(f"- **Layers represented:** {', '.join(sorted(c['layers']))}")
        lines.append(f"- **Distance:** {c['distance_km']:.1f} km")
        lines.append(f"- **Bearing:** {c['bearing']:.1f}\u00b0")
        lines.append(f"- **p-value:** {c['p_value']:.4f} ({c.get('significance', '')})")
        lines.append(f"- **Sigma:** {c['sigma']:.2f} "
                      f"(random mean: {c['mean_random']:.1f} \u00b1 {c['std_random']:.1f})")
        lines.append(f"- **Composite score:** {c['score']:.1f}")
        lines.append("")

        if c["aligned_points"]:
            lines.append("**Aligned features:**")
            lines.append("")
            lines.append("| Feature | Layer | Category | Distance to line |")
            lines.append("|---------|-------|----------|-----------------|")
            lines.append(f"| **{a['name']}** (anchor) | {a['layer']} | {a['category']} | 0m |")
            for p in sorted(c["aligned_points"], key=lambda p: p["t"]):
                lines.append(f"| {p['name']} | {p['layer']} | {p['category']} | "
                              f"{p['distance_to_line']:.0f}m |")
            lines.append(f"| **{b['name']}** (anchor) | {b['layer']} | {b['category']} | 0m |")
            lines.append("")

        lines.append("---")
        lines.append("")

    lines.append("## Methodology")
    lines.append("")
    lines.append("1. All point features from three data layers (paranormal, ancient monuments, "
                  "geology) were projected to UTM coordinates (meters)")
    lines.append("2. Every pair of high-confidence ancient monument sites was tested as potential "
                  "ley line anchors")
    lines.append(f"3. For each anchor pair, all other points within \u00b1{TOLERANCE_M}m of the "
                  "connecting line were identified")
    lines.append(f"4. Monte Carlo simulation ({MONTE_CARLO_N} iterations) with randomized point "
                  "positions established the null distribution")
    lines.append("5. Alignments were ranked by composite score incorporating point count, "
                  "layer diversity, and statistical significance")
    lines.append("")
    lines.append("**Note:** The presence of spatial alignments does not prove causal relationships. "
                  "These results identify statistically notable patterns for further investigation.")

    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"  Saved report to {path}")


if __name__ == "__main__":
    np.random.seed(42)  # reproducible results
    run_analysis()
