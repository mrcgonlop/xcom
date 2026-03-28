"""
Export the interactive map as a single self-contained HTML file.

Strategy:
  - Download and inline all CDN JS/CSS libraries (Leaflet, markercluster, heat, Google Fonts)
  - Embed GeoJSON data layers as compact inline JS constants
  - Patch map.js to read data from inline constants instead of fetch() calls
  - Concatenate HTML + CSS + JS into one file with no external dependencies

Output: web/map_standalone.html  (~2-3 MB, works from any file:// path or USB stick)

Usage:
  python scripts/export_single_html.py
  python scripts/export_single_html.py --output /path/to/output.html
"""

import sys
import json
import re
import argparse
from pathlib import Path

import requests

PROJECT_ROOT = Path(__file__).resolve().parent.parent
WEB_DIR = PROJECT_ROOT / "web"
DATA_PROCESSED = PROJECT_ROOT / "data" / "processed"
DATA_ANALYSIS = PROJECT_ROOT / "data" / "analysis"

OUTPUT_DEFAULT = WEB_DIR / "map_standalone.html"

CDN_RESOURCES = [
    # (url, type)  type: "css" | "js"
    ("https://unpkg.com/leaflet@1.9.4/dist/leaflet.css",                             "css"),
    ("https://unpkg.com/leaflet@1.9.4/dist/leaflet.js",                              "js"),
    ("https://unpkg.com/leaflet.markercluster@1.5.3/dist/MarkerCluster.css",         "css"),
    ("https://unpkg.com/leaflet.markercluster@1.5.3/dist/MarkerCluster.Default.css", "css"),
    ("https://unpkg.com/leaflet.markercluster@1.5.3/dist/leaflet.markercluster.js",  "js"),
    ("https://unpkg.com/leaflet.heat@0.2.0/dist/leaflet-heat.js",                    "js"),
]

# Inter font: embed a simple fallback rather than fetching from Google Fonts
# (Google Fonts requires network access; system sans-serif is a good offline fallback)
FONT_FALLBACK_CSS = """
/* Standalone export: Inter font replaced with system sans-serif */
body, button, input, select { font-family: -apple-system, BlinkMacSystemFont,
  'Segoe UI', Roboto, Helvetica, Arial, sans-serif !important; }
"""

DATA_FILES = {
    "paranormal": DATA_PROCESSED / "paranormal.geojson",
    "ancient":    DATA_PROCESSED / "ancient_monuments.geojson",  # key must match LAYER_CONFIG
    "geology":    DATA_PROCESSED / "geology.geojson",
    "abandoned":  DATA_PROCESSED / "abandoned_sites.geojson",
    "ley_lines":  DATA_ANALYSIS  / "ley_lines.geojson",
}

# Replacement for the loadAllData() function inside map.js.
# This is injected via string replacement so it runs in the same script block.
INLINE_LOAD_ALL_DATA_FN = """\
async function loadAllData() {
  // === STANDALONE EXPORT: read from inline data instead of fetch() ===
  var keys = Object.keys(LAYER_CONFIG);
  keys.forEach(function(k) {
    if (window.__INLINE_DATA__ && window.__INLINE_DATA__[k]) {
      allData[k] = window.__INLINE_DATA__[k];
    }
  });

  // Initialize subcategory filters (all on)
  for (var key in LAYER_CONFIG) {
    for (var sub in LAYER_CONFIG[key].subcategories) {
      filters.enabledSubcategories[sub] = true;
    }
  }

  rebuildAllLayers();
  buildSubcategoryControls();
  updateStats();
  updateStatusBar();

  // Load ley lines from inline data
  if (window.__INLINE_DATA__ && window.__INLINE_DATA__.ley_lines) {
    var leyData = window.__INLINE_DATA__.ley_lines;
    leyLineLayer = L.geoJSON(leyData, {
      style: { color: '#EF4444', weight: 2, opacity: 0.7, dashArray: '8 6' },
      onEachFeature: function(feature, layer) {
        var p = feature.properties;
        layer.bindPopup(
          '<strong>Ley Line Candidate #' + (p.rank || '?') + '</strong><br>' +
          'Points: ' + (p.point_count || '?') + '<br>' +
          'Bearing: ' + (p.bearing || '?') + '\\u00B0'
        );
      }
    });
    document.getElementById('count-leylines').textContent = leyData.features.length;
  }
}\
"""

# The exact original function signature to find and replace in map.js
ORIGINAL_LOAD_FN_START = "async function loadAllData() {"
ORIGINAL_LOAD_FN_END   = "} catch (e) { /* ley lines not available yet */ }\n}"


def fetch_cdn(url, resource_type):
    print(f"  Fetching {url.split('/')[-1]} ({resource_type})...")
    r = requests.get(url, timeout=30)
    r.raise_for_status()
    return r.text


def load_geojson_compact(path):
    """Load a GeoJSON file and return compact (no-indent) JSON string."""
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    return json.dumps(data, separators=(",", ":"), ensure_ascii=False)


def build_inline_data_script(data_files):
    """Build a <script> block defining window.__INLINE_DATA__."""
    parts = ["window.__INLINE_DATA__ = {"]
    entries = []
    for key, path in data_files.items():
        if not path.exists():
            print(f"  WARN: {path} not found, skipping {key}")
            continue
        print(f"  Embedding {key} ({path.stat().st_size // 1024}KB)...")
        compact = load_geojson_compact(path)
        entries.append(f'  "{key}": {compact}')
    parts.append(",\n".join(entries))
    parts.append("};")
    return "\n".join(parts)


def patch_map_js(map_js):
    """Replace the fetch-based loadAllData() in map.js with the inline-data version."""
    start = ORIGINAL_LOAD_FN_START
    end = ORIGINAL_LOAD_FN_END

    start_idx = map_js.find(start)
    end_idx = map_js.find(end)

    if start_idx == -1 or end_idx == -1:
        raise ValueError(
            "Could not find loadAllData() function boundaries in map.js. "
            "The function signature or ending may have changed."
        )

    end_idx += len(end)  # include the closing brace
    patched = map_js[:start_idx] + INLINE_LOAD_ALL_DATA_FN + map_js[end_idx:]
    print(f"  Patched loadAllData() in map.js "
          f"(replaced {end_idx - start_idx} chars with {len(INLINE_LOAD_ALL_DATA_FN)} chars)")
    return patched


def patch_html(html_content, css_blocks, js_blocks, inline_data_script, map_js, style_css):
    """
    Build the standalone HTML:
    1. Strip external CDN <link>/<script> tags and local asset references
    2. Inject inlined CSS, JS libraries, inline data, and patched map.js
    """
    # Remove CDN link/script tags
    for url, rtype in CDN_RESOURCES:
        html_content = re.sub(
            r'<(?:link|script)[^>]+' + re.escape(url) + r'[^>]*(?:/>|></(?:link|script)>|>)',
            '', html_content
        )

    # Remove Google Fonts link
    html_content = re.sub(
        r'<link[^>]+fonts\.googleapis\.com[^>]*(?:/>|>)',
        '', html_content
    )

    # Remove local CSS and JS references
    html_content = re.sub(r'<link[^>]+href=["\']css/style\.css["\'][^>]*(?:/>|>)', '', html_content)
    html_content = re.sub(r'<script[^>]+src=["\']js/map\.js["\'][^>]*></script>', '', html_content)

    # Patch map.js in-place (replaces loadAllData function body)
    patched_map_js = patch_map_js(map_js)

    # Build injection block
    css_injection = "\n".join(f"<style>\n{block}\n</style>" for block in css_blocks)
    css_injection += f"\n<style>\n{style_css}\n</style>"
    css_injection += f"\n<style>\n{FONT_FALLBACK_CSS}\n</style>"

    js_libs = "\n".join(f"<script>\n{block}\n</script>" for block in js_blocks)

    # Inline data must come BEFORE map.js so window.__INLINE_DATA__ exists when map.js runs
    data_block   = f"<script>\n{inline_data_script}\n</script>"
    map_js_block = f"<script>\n{patched_map_js}\n</script>"

    injection = f"\n{css_injection}\n{js_libs}\n{data_block}\n{map_js_block}\n"

    if "</body>" in html_content:
        html_content = html_content.replace("</body>", injection + "\n</body>")
    else:
        html_content += injection

    return html_content


def main():
    parser = argparse.ArgumentParser(description="Export standalone map HTML")
    parser.add_argument("--output", default=str(OUTPUT_DEFAULT),
                        help="Output path (default: web/map_standalone.html)")
    args = parser.parse_args()
    output_path = Path(args.output)

    print("=== Spain Paranormal Map — Standalone HTML Export ===\n")

    # 1. Download CDN resources
    print("[1/4] Downloading CDN resources...")
    css_blocks = []
    js_blocks = []
    for url, rtype in CDN_RESOURCES:
        content = fetch_cdn(url, rtype)
        if rtype == "css":
            css_blocks.append(content)
        else:
            js_blocks.append(content)

    # 2. Load local assets
    print("\n[2/4] Loading local assets...")
    html_content = (WEB_DIR / "index.html").read_text(encoding="utf-8")
    style_css = (WEB_DIR / "css" / "style.css").read_text(encoding="utf-8")
    map_js = (WEB_DIR / "js" / "map.js").read_text(encoding="utf-8")

    # 3. Embed GeoJSON data
    print("\n[3/4] Embedding GeoJSON data...")
    inline_data_script = build_inline_data_script(DATA_FILES)

    # 4. Build final HTML
    print("\n[4/4] Building standalone HTML...")
    final_html = patch_html(
        html_content, css_blocks, js_blocks,
        inline_data_script, map_js, style_css
    )


    # Write output
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(final_html, encoding="utf-8")

    size_kb = output_path.stat().st_size // 1024
    print(f"\nDone! Output: {output_path}")
    print(f"File size: {size_kb:,} KB ({size_kb / 1024:.1f} MB)")
    print("Open in any browser — no server needed.")


if __name__ == "__main__":
    main()
