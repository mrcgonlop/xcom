# WEB_SPEC.md — Interactive Map UI/UX Specification

## Overview
Single-page web application displaying three geospatial data layers on an interactive map of Spain. No build step required — pure HTML/CSS/JS with CDN dependencies.

---

## Dependencies (CDN only)
```html
<!-- Leaflet core -->
<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>

<!-- Marker clustering -->
<link rel="stylesheet" href="https://unpkg.com/leaflet.markercluster@1.5.3/dist/MarkerCluster.css" />
<link rel="stylesheet" href="https://unpkg.com/leaflet.markercluster@1.5.3/dist/MarkerCluster.Default.css" />
<script src="https://unpkg.com/leaflet.markercluster@1.5.3/dist/leaflet.markercluster.js"></script>

<!-- Heatmap -->
<script src="https://unpkg.com/leaflet.heat@0.2.0/dist/leaflet-heat.js"></script>

<!-- Sidebar -->
<link rel="stylesheet" href="https://unpkg.com/leaflet-sidebar-v2/css/leaflet-sidebar.min.css" />
<script src="https://unpkg.com/leaflet-sidebar-v2/js/leaflet-sidebar.min.js"></script>

<!-- Font (body text) -->
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">

<!-- Icons for markers -->
<link href="https://fonts.googleapis.com/css2?family=Material+Symbols+Outlined" rel="stylesheet" />
```

---

## Color Scheme

### Layer Colors (primary identity)
```css
:root {
  /* Layer 1: Paranormal — purple/violet family */
  --paranormal-primary:   #7C3AED;  /* violet-600 */
  --paranormal-light:     #A78BFA;  /* violet-400 */
  --paranormal-dark:      #5B21B6;  /* violet-800 */
  --paranormal-bg:        #EDE9FE;  /* violet-100 */

  /* Layer 2: Ancient Monuments — amber/gold family */
  --ancient-primary:      #D97706;  /* amber-600 */
  --ancient-light:        #FBBF24;  /* amber-400 */
  --ancient-dark:         #92400E;  /* amber-800 */
  --ancient-bg:           #FEF3C7;  /* amber-100 */

  /* Layer 3: Geology — teal/cyan family */
  --geology-primary:      #0D9488;  /* teal-600 */
  --geology-light:        #2DD4BF;  /* teal-400 */
  --geology-dark:         #115E59;  /* teal-800 */
  --geology-bg:           #CCFBF1;  /* teal-100 */

  /* Ley lines overlay */
  --leyline-color:        #EF4444;  /* red-500 */
  --leyline-dash:         8 6;      /* dash pattern */

  /* UI chrome */
  --bg-primary:           #0F172A;  /* slate-900 */
  --bg-secondary:         #1E293B;  /* slate-800 */
  --bg-card:              #334155;  /* slate-700 */
  --text-primary:         #F8FAFC;  /* slate-50 */
  --text-secondary:       #94A3B8;  /* slate-400 */
  --border:               #475569;  /* slate-600 */
  --accent:               #3B82F6;  /* blue-500 */
}
```

### Subcategory Colors (within each layer)
```
Paranormal subcategories:
  ufo_sighting      → #8B5CF6 (violet-500)
  ufo_encounter     → #7C3AED (violet-600) 
  ufo_abduction     → #6D28D9 (violet-700)
  ufo_military      → #4C1D95 (violet-900, with star icon)
  haunted_building   → #A855F7 (purple-500)
  haunted_village    → #9333EA (purple-600)
  paranormal_phenomenon → #C084FC (purple-400)
  cryptid_entity     → #D946EF (fuchsia-500)

Ancient subcategories:
  megalithic         → #F59E0B (amber-500)
  cave_site          → #D97706 (amber-600)
  fortified_settlement → #B45309 (amber-700)
  phoenician_carthaginian → #92400E (amber-800)
  roman_over_ancient → #78350F (amber-900)
  christian_over_pagan → #FBBF24 (amber-400)
  talayotic          → #FCD34D (amber-300)

Geology subcategories:
  aquifer            → #06B6D4 (cyan-500)
  thermal_spring     → #14B8A6 (teal-500)
  volcanic_zone      → #EF4444 (red-500, exception)
  crystal_formation  → #22D3EE (cyan-400)
  mineral_deposit    → #0D9488 (teal-600)
  fault_line         → #F97316 (orange-500, exception)
  magnetic_anomaly   → #EC4899 (pink-500, exception)
  cave_system        → #0891B2 (cyan-600)
```

### Confidence Badge Colors
```
high   → #22C55E (green-500) with ✓ icon
medium → #EAB308 (yellow-500) with ~ icon  
low    → #EF4444 (red-500) with ? icon
```

---

## Marker Icons

Use CSS-styled circular markers (Leaflet divIcon) rather than image files for performance and customization.

### Marker Template
```javascript
function createMarkerIcon(category, layerColor, size = 12) {
  const iconMap = {
    // Paranormal
    'ufo_sighting': '◉',
    'ufo_encounter': '⊛',
    'ufo_abduction': '◎',
    'ufo_military': '★',
    'haunted_building': '🏚',
    'haunted_village': '⛪',
    'paranormal_phenomenon': '✦',
    'cryptid_entity': '👁',
    // Ancient
    'megalithic': '◆',
    'cave_site': '▲',
    'fortified_settlement': '⬡',
    'phoenician_carthaginian': '⚓',
    'roman_over_ancient': '🏛',
    'christian_over_pagan': '✝',
    'talayotic': '⊞',
    // Geology
    'aquifer': '💧',
    'thermal_spring': '♨',
    'volcanic_zone': '🌋',
    'crystal_formation': '💎',
    'mineral_deposit': '⛏',
    'fault_line': '〰',
    'cave_system': '🕳',
    'magnetic_anomaly': '🧲'
  };

  return L.divIcon({
    className: `marker marker-${category}`,
    html: `<span style="
      background: ${layerColor};
      width: ${size}px;
      height: ${size}px;
      border-radius: 50%;
      display: flex;
      align-items: center;
      justify-content: center;
      border: 2px solid white;
      box-shadow: 0 2px 6px rgba(0,0,0,0.3);
      font-size: ${size * 0.6}px;
      color: white;
    ">${iconMap[category] || '●'}</span>`,
    iconSize: [size + 4, size + 4],
    iconAnchor: [(size + 4) / 2, (size + 4) / 2]
  });
}
```

---

## Layout

```
┌──────────────────────────────────────────────────────────┐
│ ┌─────────┐                                              │
│ │         │              MAP AREA                        │
│ │ SIDEBAR │          (fills remaining)                   │
│ │  320px  │                                              │
│ │         │    ┌──────────────────────┐                  │
│ │ [Layers]│    │   Popup on click     │                  │
│ │ [Filter]│    │   (max 400px wide)   │                  │
│ │ [Search]│    └──────────────────────┘                  │
│ │ [Stats] │                                              │
│ │         │                          ┌────────┐          │
│ │         │                          │ Legend  │          │
│ │         │                          │ (lower │          │
│ │         │                          │  right)│          │
│ └─────────┘                          └────────┘          │
│ ┌────────────────────────────────────────────────────────┐│
│ │ Status bar: "Showing 342 of 450 features | 3 layers"  ││
│ └────────────────────────────────────────────────────────┘│
└──────────────────────────────────────────────────────────┘
```

### Sidebar Sections (tabs)

**Tab 1: Layers** (icon: layers)
```
┌─ LAYERS ──────────────────────┐
│                               │
│ ☑ Paranormal Sightings  (178) │
│   ├ ☑ UFO Sightings      (89)│
│   ├ ☑ UFO Encounters     (34)│
│   ├ ☑ UFO Military       (12)│
│   ├ ☑ UFO Abductions      (5)│
│   ├ ☑ Haunted Buildings   (22)│
│   ├ ☑ Haunted Villages     (4)│
│   ├ ☑ Paranormal Other    (10)│
│   └ ☑ Cryptid/Entity       (2)│
│                               │
│ ☑ Ancient Monuments      (134)│
│   ├ ☑ Megalithic          (67)│
│   ├ ☑ Cave Sites          (15)│
│   ├ ...                       │
│                               │
│ ☑ Geological Features     (92)│
│   ├ ☑ Aquifers            (23)│
│   ├ ☑ Volcanic Zones      (12)│
│   ├ ...                       │
│                               │
│ ☐ Ley Line Candidates     (7) │
│                               │
│ [View: ● Markers ○ Heatmap]  │
└───────────────────────────────┘
```

**Tab 2: Filters** (icon: filter)
```
┌─ FILTERS ─────────────────────┐
│                               │
│ Confidence                    │
│ [●High] [●Medium] [●Low]     │
│                               │
│ Date Range                    │
│ [|───●─────────|]             │
│ 1000 BC         2026 AD      │
│                               │
│ Official Investigation        │
│ [○ All] [● Yes only] [○ No]  │
│                               │
│ Has Declassified Files        │
│ [○ All] [● Yes only]         │
│                               │
│ [Clear all filters]           │
└───────────────────────────────┘
```

**Tab 3: Search** (icon: search)
```
┌─ SEARCH ──────────────────────┐
│                               │
│ [🔍 Search by name or place ] │
│                               │
│ Results:                      │
│ ┌───────────────────────────┐ │
│ │ ◉ Manises UFO Incident   │ │
│ │   Valencia, 1979          │ │
│ │   Confidence: HIGH        │ │
│ ├───────────────────────────┤ │
│ │ ★ Talavera la Real...     │ │
│ │   Badajoz, 1976           │ │
│ │   Confidence: HIGH        │ │
│ └───────────────────────────┘ │
│                               │
│ Clicking a result pans and    │
│ zooms to that marker, opens   │
│ its popup.                    │
└───────────────────────────────┘
```

**Tab 4: Stats** (icon: bar_chart)
```
┌─ STATISTICS ──────────────────┐
│                               │
│ Currently showing: 342 / 450  │
│                               │
│ By Layer:                     │
│ ██████████████░░ Paranormal   │
│ ████████████░░░░ Ancient      │
│ ████████░░░░░░░░ Geological   │
│                               │
│ By Confidence:                │
│ High   ████████  42           │
│ Medium ██████    31           │
│ Low    ██████████████  127    │
│                               │
│ Date Distribution:            │
│     ▂▃█▇▅▂▁                  │
│   1500  1800  2000            │
│                               │
│ Oldest: La Jara (1703)        │
│ Most Recent: As Gándaras (96) │
│ Most sourced: Bélmez Faces    │
└───────────────────────────────┘
```

---

## Popup Template

```html
<div class="popup" style="max-width: 380px; font-family: Inter, sans-serif;">
  <!-- Header -->
  <div class="popup-header" style="
    display: flex; 
    align-items: center; 
    gap: 8px; 
    margin-bottom: 8px;
    border-bottom: 2px solid {layerColor};
    padding-bottom: 8px;
  ">
    <span class="popup-icon" style="
      background: {layerColor};
      color: white;
      width: 28px; height: 28px;
      border-radius: 50%;
      display: flex; align-items: center; justify-content: center;
      font-size: 14px;
    ">{categoryIcon}</span>
    <div>
      <h3 style="margin: 0; font-size: 15px; font-weight: 600;">{name}</h3>
      <span style="font-size: 12px; color: #666;">{name_es}</span>
    </div>
  </div>

  <!-- Meta row -->
  <div class="popup-meta" style="
    display: flex; 
    gap: 12px; 
    font-size: 12px; 
    color: #888; 
    margin-bottom: 8px;
  ">
    <span>📅 {date}</span>
    <span class="confidence-badge" style="
      background: {confidenceColor};
      color: white;
      padding: 1px 8px;
      border-radius: 10px;
      font-weight: 600;
      font-size: 11px;
    ">{confidence}</span>
    {#if official_investigation}
    <span title="Official investigation">🔍 Official</span>
    {/if}
    {#if declassified}
    <span title="Declassified">📂 Declassified</span>
    {/if}
  </div>

  <!-- Description (truncated to ~200 chars with "read more") -->
  <p class="popup-description" style="
    font-size: 13px; 
    line-height: 1.5; 
    margin: 0 0 8px 0;
    color: #333;
  ">
    {description_truncated}
    <a href="#" onclick="toggleFullDesc(this)" style="color: {layerColor};">read more</a>
  </p>

  <!-- Witnesses -->
  <div style="font-size: 12px; color: #666; margin-bottom: 8px;">
    <strong>Witnesses:</strong> {witnesses} ({witness_count_estimate})
  </div>

  <!-- Tags -->
  <div class="popup-tags" style="
    display: flex; 
    flex-wrap: wrap; 
    gap: 4px; 
    margin-bottom: 10px;
  ">
    {#each tags}
    <span style="
      background: {layerBg};
      color: {layerDark};
      padding: 2px 8px;
      border-radius: 8px;
      font-size: 11px;
    ">{tag}</span>
    {/each}
  </div>

  <!-- Sources -->
  <div class="popup-sources" style="
    border-top: 1px solid #eee;
    padding-top: 8px;
  ">
    <strong style="font-size: 12px;">Sources:</strong>
    <ul style="margin: 4px 0 0 0; padding-left: 16px;">
      {#each sources}
      <li style="font-size: 12px; margin-bottom: 2px;">
        <a href="{url}" target="_blank" rel="noopener" style="color: {layerColor};">
          {title}
        </a>
        <span style="color: #999; font-size: 10px;">({type})</span>
      </li>
      {/each}
    </ul>
  </div>

  <!-- Coordinates -->
  <div style="
    font-size: 11px; 
    color: #aaa; 
    margin-top: 8px; 
    font-family: monospace;
  ">
    {lat.toFixed(4)}°N, {lon.toFixed(4)}°W · ID: {id}
  </div>
</div>
```

---

## Map Initialization

```javascript
// Center on Spain, zoom to fit peninsula + islands
const map = L.map('map', {
  center: [40.0, -3.7],
  zoom: 6,
  minZoom: 4,
  maxZoom: 18,
  zoomControl: false  // we'll position it manually
});

// Zoom control in top-right (not default top-left, sidebar is there)
L.control.zoom({ position: 'topright' }).addTo(map);

// Base layers
const baseLayers = {
  'CartoDB Dark': L.tileLayer(
    'https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png',
    { attribution: '© CartoDB © OSM', maxZoom: 19 }
  ),
  'OpenStreetMap': L.tileLayer(
    'https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png',
    { attribution: '© OpenStreetMap contributors', maxZoom: 19 }
  ),
  'Esri Satellite': L.tileLayer(
    'https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',
    { attribution: '© Esri', maxZoom: 18 }
  ),
  'Terrain': L.tileLayer(
    'https://{s}.tile.opentopomap.org/{z}/{x}/{y}.png',
    { attribution: '© OpenTopoMap', maxZoom: 17 }
  )
};

// Default to dark theme (better contrast for colored markers)
baseLayers['CartoDB Dark'].addTo(map);
```

---

## Data Loading Pattern

```javascript
// Load all three layers
async function loadAllData() {
  const [paranormal, ancient, geology] = await Promise.all([
    fetch('data/processed/paranormal.geojson').then(r => r.json()),
    fetch('data/processed/ancient_monuments.geojson').then(r => r.json()),
    fetch('data/processed/geology.geojson').then(r => r.json())
  ]);

  // Create layer groups per category
  const layers = {};
  
  const createLayerGroup = (geojson, layerName, colorConfig) => {
    const clusterGroup = L.markerClusterGroup({
      maxClusterRadius: 50,
      iconCreateFunction: (cluster) => createClusterIcon(cluster, colorConfig.primary)
    });

    L.geoJSON(geojson, {
      pointToLayer: (feature, latlng) => {
        const cat = feature.properties.category;
        return L.marker(latlng, {
          icon: createMarkerIcon(cat, colorConfig.subcategories[cat] || colorConfig.primary)
        });
      },
      onEachFeature: (feature, layer) => {
        layer.bindPopup(() => buildPopup(feature, colorConfig));
        // Store reference for search
        layer._featureId = feature.properties.id;
      },
      filter: (feature) => applyActiveFilters(feature)
    }).addTo(clusterGroup);

    return clusterGroup;
  };

  layers.paranormal = createLayerGroup(paranormal, 'Paranormal', PARANORMAL_COLORS);
  layers.ancient = createLayerGroup(ancient, 'Ancient', ANCIENT_COLORS);
  layers.geology = createLayerGroup(geology, 'Geology', GEOLOGY_COLORS);

  // Add all to map by default
  Object.values(layers).forEach(l => l.addTo(map));

  return { layers, data: { paranormal, ancient, geology } };
}
```

---

## Ley Line Rendering

```javascript
function renderLeyLines(geojson) {
  return L.geoJSON(geojson, {
    style: {
      color: 'var(--leyline-color)',
      weight: 2,
      opacity: 0.7,
      dashArray: '8 6'
    },
    onEachFeature: (feature, layer) => {
      const props = feature.properties;
      layer.bindPopup(`
        <strong>Ley Line Candidate #${props.rank}</strong><br>
        Points aligned: ${props.point_count}<br>
        Layers: ${props.layers_represented.join(', ')}<br>
        Bearing: ${props.bearing}°<br>
        p-value: ${props.p_value.toFixed(4)}<br>
        <em>${props.significance}</em>
      `);
    }
  });
}
```

---

## Responsive Breakpoints

```css
/* Mobile: sidebar collapses to bottom sheet */
@media (max-width: 768px) {
  .sidebar {
    width: 100%;
    height: 40vh;
    bottom: 0;
    left: 0;
    top: auto;
    border-radius: 16px 16px 0 0;
  }
  .sidebar.collapsed {
    height: 48px; /* just the tab bar visible */
  }
  #map {
    height: 60vh;
  }
}

/* Tablet */
@media (min-width: 769px) and (max-width: 1024px) {
  .sidebar { width: 280px; }
}

/* Desktop */
@media (min-width: 1025px) {
  .sidebar { width: 320px; }
}
```

---

## Performance Considerations
- GeoJSON files loaded once, filtered client-side (no re-fetch)
- Marker clustering prevents DOM overload at low zoom
- Popup HTML built lazily (only on click, not on load)
- Heatmap uses pre-computed lat/lng arrays, not GeoJSON re-parse
- Consider: if total features exceed 5,000, use Leaflet.VectorGrid with tiles

---

## Accessibility
- All interactive elements keyboard-navigable
- Markers have aria-label with feature name
- Color choices meet WCAG AA contrast ratio on dark background
- Sidebar sections use proper heading hierarchy
- Filter controls use fieldset/legend for screen readers
