/* =========================================================
   Spain Paranormal-Ancient-Geological Interactive Map
   ========================================================= */

// === CONFIGURATION === //

const LAYER_CONFIG = {
  paranormal: {
    label: 'Paranormal',
    primary: '#7C3AED',
    light: '#A78BFA',
    dark: '#5B21B6',
    bg: '#EDE9FE',
    file: '../data/processed/paranormal.geojson',
    subcategories: {
      ufo_sighting:          { color: '#8B5CF6', icon: '\u25C9', label: 'UFO Sighting' },
      ufo_encounter:         { color: '#7C3AED', icon: '\u229B', label: 'UFO Encounter' },
      ufo_abduction:         { color: '#6D28D9', icon: '\u25CE', label: 'UFO Abduction' },
      ufo_military:          { color: '#4C1D95', icon: '\u2605', label: 'UFO Military' },
      haunted_building:      { color: '#A855F7', icon: '\uD83C\uDFDA', label: 'Haunted Building' },
      haunted_village:       { color: '#9333EA', icon: '\u26EA', label: 'Haunted Village' },
      paranormal_phenomenon: { color: '#C084FC', icon: '\u2726', label: 'Paranormal Phenomenon' },
      cryptid_entity:        { color: '#D946EF', icon: '\uD83D\uDC41', label: 'Cryptid / Entity' }
    }
  },
  ancient: {
    label: 'Ancient Monuments',
    primary: '#D97706',
    light: '#FBBF24',
    dark: '#92400E',
    bg: '#FEF3C7',
    file: '../data/processed/ancient_monuments.geojson',
    subcategories: {
      megalithic:              { color: '#F59E0B', icon: '\u25C6', label: 'Megalithic' },
      cave_site:               { color: '#D97706', icon: '\u25B2', label: 'Cave Site' },
      fortified_settlement:    { color: '#B45309', icon: '\u2B21', label: 'Fortified Settlement' },
      phoenician_carthaginian: { color: '#92400E', icon: '\u2693', label: 'Phoenician/Carthaginian' },
      roman_over_ancient:      { color: '#78350F', icon: '\uD83C\uDFDB', label: 'Roman Over Ancient' },
      christian_over_pagan:    { color: '#FBBF24', icon: '\u271D', label: 'Christian Over Pagan' },
      talayotic:               { color: '#FCD34D', icon: '\u229E', label: 'Talayotic' }
    }
  },
  geology: {
    label: 'Geology',
    primary: '#0D9488',
    light: '#2DD4BF',
    dark: '#115E59',
    bg: '#CCFBF1',
    file: '../data/processed/geology.geojson',
    subcategories: {
      aquifer:          { color: '#06B6D4', icon: '\uD83D\uDCA7', label: 'Aquifer' },
      thermal_spring:   { color: '#14B8A6', icon: '\u2668', label: 'Thermal Spring' },
      volcanic_zone:    { color: '#EF4444', icon: '\uD83C\uDF0B', label: 'Volcanic Zone' },
      crystal_formation:{ color: '#22D3EE', icon: '\uD83D\uDC8E', label: 'Crystal Formation' },
      mineral_deposit:  { color: '#0D9488', icon: '\u26CF', label: 'Mineral Deposit' },
      fault_line:       { color: '#F97316', icon: '\u3030', label: 'Fault Line' },
      magnetic_anomaly: { color: '#EC4899', icon: '\uD83E\uDDF2', label: 'Magnetic Anomaly' },
      cave_system:      { color: '#0891B2', icon: '\uD83D\uDD73', label: 'Cave System' }
    }
  },
  abandoned: {
    label: 'Abandoned & Military',
    primary: '#DC2626',
    light: '#F87171',
    dark: '#991B1B',
    bg: '#FEE2E2',
    file: '../data/processed/abandoned_sites.geojson',
    subcategories: {
      abandoned_building:       { color: '#EF4444', icon: '\uD83C\uDFDA', label: 'Abandoned Building' },
      abandoned_village:        { color: '#DC2626', icon: '\uD83C\uDFD8', label: 'Ghost Village' },
      civil_war_fortification:  { color: '#B91C1C', icon: '\u2694', label: 'Civil War Fortification' },
      military_base:            { color: '#991B1B', icon: '\uD83C\uDFF0', label: 'Military Base' },
      underground_facility:     { color: '#F87171', icon: '\u26A0', label: 'Underground Facility' },
      abandoned_mine:           { color: '#FB923C', icon: '\u26CF', label: 'Abandoned Mine' }
    }
  }
};

const CONFIDENCE_COLORS = { high: '#22C55E', medium: '#EAB308', low: '#EF4444' };

// === STATE === //

let map;
let allData = {};           // { paranormal: geojson, ancient: geojson, geology: geojson }
let clusterGroups = {};     // { paranormal: L.markerClusterGroup, ... }
let heatLayers = {};        // { paranormal: L.heatLayer, ... }
let leyLineLayer = null;
let allFeatureRefs = [];    // [{feature, marker, layerKey}, ...]
let baseLayers = {};
let currentBaseKey = 'dark';
let viewMode = 'markers';

// Active filter state
const filters = {
  confidence: { high: true, medium: true, low: true },
  dateMin: -1000,
  dateMax: 2026,
  officialOnly: false,
  declassifiedOnly: false,
  enabledLayers: { paranormal: true, ancient: true, geology: true, abandoned: true, leylines: false },
  enabledSubcategories: {}  // populated on load
};

// === MAP INIT === //

function initMap() {
  map = L.map('map', {
    center: [40.0, -3.7],
    zoom: 6,
    minZoom: 4,
    maxZoom: 18,
    zoomControl: false
  });

  L.control.zoom({ position: 'topright' }).addTo(map);

  baseLayers = {
    dark: L.tileLayer('https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png', {
      attribution: '&copy; CartoDB &copy; OSM', maxZoom: 19
    }),
    osm: L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
      attribution: '&copy; OpenStreetMap contributors', maxZoom: 19
    }),
    satellite: L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}', {
      attribution: '&copy; Esri', maxZoom: 18
    }),
    terrain: L.tileLayer('https://{s}.tile.opentopomap.org/{z}/{x}/{y}.png', {
      attribution: '&copy; OpenTopoMap', maxZoom: 17
    })
  };

  baseLayers.dark.addTo(map);
}

// === MARKER ICONS === //

function createMarkerIcon(category, color, size) {
  size = size || 24;
  let icon = '\u25CF';
  for (const cfg of Object.values(LAYER_CONFIG)) {
    if (cfg.subcategories[category]) {
      icon = cfg.subcategories[category].icon;
      break;
    }
  }

  return L.divIcon({
    className: 'custom-marker',
    html: '<span style="' +
      'background:' + color + ';' +
      'width:' + size + 'px;' +
      'height:' + size + 'px;' +
      'border-radius:50%;' +
      'display:flex;align-items:center;justify-content:center;' +
      'border:2px solid rgba(255,255,255,0.8);' +
      'box-shadow:0 2px 6px rgba(0,0,0,0.4);' +
      'font-size:' + (size * 0.55) + 'px;' +
      'color:white;line-height:1;' +
    '">' + icon + '</span>',
    iconSize: [size + 4, size + 4],
    iconAnchor: [(size + 4) / 2, (size + 4) / 2],
    popupAnchor: [0, -(size / 2 + 4)]
  });
}

function createClusterIcon(cluster, layerKey) {
  var count = cluster.getChildCount();
  return L.divIcon({
    html: '<div>' + count + '</div>',
    className: 'marker-cluster marker-cluster-' + layerKey,
    iconSize: [40, 40]
  });
}

// === POPUP === //

function buildPopup(feature, layerKey) {
  var p = feature.properties;
  var cfg = LAYER_CONFIG[layerKey];
  var cat = p.category;
  var subCfg = cfg.subcategories[cat] || {};
  var color = subCfg.color || cfg.primary;
  var icon = subCfg.icon || '\u25CF';
  var confColor = CONFIDENCE_COLORS[p.confidence] || '#888';

  var coords = feature.geometry.coordinates;
  var lat = coords[1], lon = coords[0];

  var desc = p.description || '';
  var isLong = desc.length > 200;
  var descHtml = isLong
    ? '<div class="popup-desc truncated" id="desc-' + p.id + '">' + desc +
      '</div><span class="read-more" onclick="toggleDesc(\'' + p.id + '\')">read more</span>'
    : '<div class="popup-desc">' + desc + '</div>';

  var tagsHtml = '';
  if (p.tags && p.tags.length) {
    tagsHtml = '<div class="popup-tags">' +
      p.tags.slice(0, 8).map(function(t) {
        return '<span class="popup-tag" style="background:' + cfg.bg + ';color:' + cfg.dark + '">' + t + '</span>';
      }).join('') + '</div>';
  }

  var sourcesHtml = '';
  if (p.sources && p.sources.length) {
    sourcesHtml = '<div class="popup-sources"><strong>Sources:</strong><ul>' +
      p.sources.map(function(s) {
        if (s.url) {
          return '<li><a href="' + s.url + '" target="_blank" rel="noopener" style="color:' + color + '">' +
            (s.title || s.url) + '</a> <span class="src-type">(' + (s.type || 'web') + ')</span></li>';
        }
        return '<li>' + (s.title || 'Unknown source') + '</li>';
      }).join('') + '</ul></div>';
  }

  var metaItems = [];
  if (p.date) metaItems.push('<span>\uD83D\uDCC5 ' + p.date + '</span>');
  metaItems.push('<span class="badge" style="background:' + confColor + '">' + (p.confidence || 'unknown').toUpperCase() + '</span>');
  if (p.official_investigation) metaItems.push('<span title="Official investigation">\uD83D\uDD0D Official</span>');
  if (p.declassified) metaItems.push('<span title="Declassified">\uD83D\uDCC2 Declassified</span>');

  return '<div class="popup">' +
    '<div class="popup-header" style="border-bottom:2px solid ' + color + '">' +
      '<span class="popup-icon" style="background:' + color + '">' + icon + '</span>' +
      '<div><h3>' + (p.name || 'Unknown') + '</h3>' +
        (p.name_es ? '<div class="popup-name-es">' + p.name_es + '</div>' : '') +
      '</div>' +
    '</div>' +
    '<div class="popup-meta">' + metaItems.join('') + '</div>' +
    descHtml +
    tagsHtml +
    sourcesHtml +
    '<div class="popup-coords">' +
      lat.toFixed(4) + '\u00B0N, ' + Math.abs(lon).toFixed(4) + '\u00B0' + (lon < 0 ? 'W' : 'E') +
      ' \u00B7 ID: ' + p.id +
    '</div>' +
  '</div>';
}

// Global toggle function for popup descriptions
window.toggleDesc = function(id) {
  var el = document.getElementById('desc-' + id);
  if (el) el.classList.toggle('truncated');
};

// === FEATURE FILTERING === //

function featurePassesFilter(feature) {
  var p = feature.properties;

  if (!filters.confidence[p.confidence]) return false;

  if (p.date) {
    var year = parseInt(p.date.substring(0, 4), 10);
    if (!isNaN(year) && (year < filters.dateMin || year > filters.dateMax)) return false;
  }

  if (filters.officialOnly && !p.official_investigation) return false;
  if (filters.declassifiedOnly && !p.declassified) return false;

  if (!filters.enabledSubcategories[p.category]) return false;

  return true;
}

// === LAYER BUILDING === //

function buildLayer(geojson, layerKey) {
  var cfg = LAYER_CONFIG[layerKey];
  var clusterGroup = L.markerClusterGroup({
    maxClusterRadius: 50,
    showCoverageOnHover: false,
    iconCreateFunction: function(cluster) { return createClusterIcon(cluster, layerKey); }
  });

  var heatPoints = [];
  var geoLayer = L.geoJSON(geojson, {
    pointToLayer: function(feature, latlng) {
      var cat = feature.properties.category;
      var subCfg = cfg.subcategories[cat];
      var color = subCfg ? subCfg.color : cfg.primary;
      return L.marker(latlng, { icon: createMarkerIcon(cat, color) });
    },
    style: function(feature) {
      // For LineString features (fault lines)
      if (feature.geometry.type === 'LineString') {
        var cat = feature.properties.category;
        var subCfg = cfg.subcategories[cat];
        return {
          color: subCfg ? subCfg.color : cfg.primary,
          weight: 3,
          opacity: 0.7,
          dashArray: cat === 'fault_line' ? '6 4' : null
        };
      }
    },
    onEachFeature: function(feature, layer) {
      layer.bindPopup(function() { return buildPopup(feature, layerKey); }, { maxWidth: 400 });
      allFeatureRefs.push({ feature: feature, marker: layer, layerKey: layerKey });
    },
    filter: function(feature) {
      return featurePassesFilter(feature);
    }
  });

  geoLayer.addTo(clusterGroup);

  // Build heat data from all points (unfiltered for heat density)
  geojson.features.forEach(function(f) {
    if (f.geometry.type === 'Point') {
      heatPoints.push([f.geometry.coordinates[1], f.geometry.coordinates[0], 0.5]);
    }
  });

  var heatLayer = L.heatLayer(heatPoints, {
    radius: 25,
    blur: 15,
    maxZoom: 10,
    gradient: { 0.2: cfg.light, 0.5: cfg.primary, 1: cfg.dark }
  });

  return { clusterGroup: clusterGroup, heatLayer: heatLayer };
}

// === DATA LOADING === //

async function loadAllData() {
  var loads = {};
  for (var key in LAYER_CONFIG) {
    loads[key] = fetch(LAYER_CONFIG[key].file).then(function(r) {
      if (!r.ok) throw new Error('Failed to load ' + r.url);
      return r.json();
    });
  }

  var keys = Object.keys(LAYER_CONFIG);
  var results = await Promise.all(keys.map(function(k) { return loads[k]; }));
  keys.forEach(function(k, i) { allData[k] = results[i]; });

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

  // Try loading ley lines
  try {
    var resp = await fetch('../data/analysis/ley_lines.geojson');
    if (resp.ok) {
      var leyData = await resp.json();
      leyLineLayer = L.geoJSON(leyData, {
        style: { color: '#EF4444', weight: 2, opacity: 0.7, dashArray: '8 6' },
        onEachFeature: function(feature, layer) {
          var p = feature.properties;
          layer.bindPopup(
            '<strong>Ley Line Candidate #' + (p.rank || '?') + '</strong><br>' +
            'Points: ' + (p.point_count || '?') + '<br>' +
            'Bearing: ' + (p.bearing || '?') + '\u00B0'
          );
        }
      });
      document.getElementById('count-leylines').textContent = leyData.features.length;
    }
  } catch (e) { /* ley lines not available yet */ }
}

function rebuildAllLayers() {
  allFeatureRefs = [];

  // Remove existing layers
  for (var key in clusterGroups) {
    map.removeLayer(clusterGroups[key]);
  }
  for (var key in heatLayers) {
    map.removeLayer(heatLayers[key]);
  }

  for (var key in allData) {
    var result = buildLayer(allData[key], key);
    clusterGroups[key] = result.clusterGroup;
    heatLayers[key] = result.heatLayer;

    if (filters.enabledLayers[key]) {
      if (viewMode === 'markers') {
        clusterGroups[key].addTo(map);
      } else {
        heatLayers[key].addTo(map);
      }
    }
  }

  updateCounts();
  updateStatusBar();
}

// === COUNTS === //

function updateCounts() {
  for (var key in LAYER_CONFIG) {
    if (!allData[key]) continue;
    var total = allData[key].features.length;
    var shown = allData[key].features.filter(featurePassesFilter).length;
    document.getElementById('count-' + key).textContent = shown;
  }

  // Subcategory counts
  for (var key in LAYER_CONFIG) {
    if (!allData[key]) continue;
    for (var sub in LAYER_CONFIG[key].subcategories) {
      var el = document.getElementById('subcount-' + sub);
      if (el) {
        var count = allData[key].features.filter(function(f) {
          return f.properties.category === sub && featurePassesFilter(f);
        }).length;
        el.textContent = count;
      }
    }
  }
}

function updateStatusBar() {
  var total = 0, shown = 0, activeLayers = 0;
  for (var key in allData) {
    total += allData[key].features.length;
    shown += allData[key].features.filter(featurePassesFilter).length;
    if (filters.enabledLayers[key]) activeLayers++;
  }
  document.getElementById('statusCount').textContent = shown;
  document.getElementById('statusTotal').textContent = total;
  document.getElementById('statusLayers').textContent = activeLayers;
}

// === SIDEBAR UI === //

function buildSubcategoryControls() {
  for (var key in LAYER_CONFIG) {
    var container = document.getElementById('sub-' + key);
    if (!container) continue;
    container.innerHTML = '';

    var cfg = LAYER_CONFIG[key];
    for (var sub in cfg.subcategories) {
      var sc = cfg.subcategories[sub];
      var item = document.createElement('label');
      item.className = 'subcategory-item';

      var cb = document.createElement('input');
      cb.type = 'checkbox';
      cb.checked = true;
      cb.dataset.subcategory = sub;

      var iconSpan = document.createElement('span');
      iconSpan.className = 'sub-icon';
      iconSpan.style.color = sc.color;
      iconSpan.textContent = sc.icon;

      var labelSpan = document.createElement('span');
      labelSpan.textContent = sc.label;

      var countSpan = document.createElement('span');
      countSpan.className = 'sub-count';
      countSpan.id = 'subcount-' + sub;
      countSpan.textContent = '0';

      item.appendChild(cb);
      item.appendChild(iconSpan);
      item.appendChild(labelSpan);
      item.appendChild(countSpan);
      container.appendChild(item);

      cb.addEventListener('change', (function(subKey) {
        return function(e) {
          filters.enabledSubcategories[subKey] = e.target.checked;
          rebuildAllLayers();
          updateStats();
        };
      })(sub));
    }
  }
  updateCounts();
}

function initSidebar() {
  // Tab switching
  document.querySelectorAll('.sidebar-tab').forEach(function(tab) {
    tab.addEventListener('click', function() {
      document.querySelectorAll('.sidebar-tab').forEach(function(t) { t.classList.remove('active'); });
      document.querySelectorAll('.sidebar-pane').forEach(function(p) { p.classList.remove('active'); });
      tab.classList.add('active');
      document.getElementById('tab-' + tab.dataset.tab).classList.add('active');
    });
  });

  // Collapse toggle
  document.getElementById('sidebarCollapse').addEventListener('click', function() {
    document.getElementById('sidebar').classList.toggle('collapsed');
  });

  // Layer toggles
  document.querySelectorAll('[data-layer-toggle]').forEach(function(cb) {
    cb.addEventListener('change', function() {
      var key = cb.dataset.layerToggle;
      filters.enabledLayers[key] = cb.checked;

      if (key === 'leylines') {
        if (leyLineLayer) {
          cb.checked ? leyLineLayer.addTo(map) : map.removeLayer(leyLineLayer);
        }
      } else {
        if (cb.checked) {
          if (viewMode === 'markers') clusterGroups[key].addTo(map);
          else heatLayers[key].addTo(map);
        } else {
          if (clusterGroups[key]) map.removeLayer(clusterGroups[key]);
          if (heatLayers[key]) map.removeLayer(heatLayers[key]);
        }
      }
      updateStatusBar();
    });
  });

  // View mode toggle
  document.querySelectorAll('input[name="viewMode"]').forEach(function(radio) {
    radio.addEventListener('change', function() {
      viewMode = radio.value;
      for (var key in clusterGroups) {
        if (!filters.enabledLayers[key]) continue;
        if (viewMode === 'markers') {
          if (heatLayers[key]) map.removeLayer(heatLayers[key]);
          clusterGroups[key].addTo(map);
        } else {
          map.removeLayer(clusterGroups[key]);
          if (heatLayers[key]) heatLayers[key].addTo(map);
        }
      }
    });
  });

  // Base layer select
  document.getElementById('baseLayerSelect').addEventListener('change', function(e) {
    map.removeLayer(baseLayers[currentBaseKey]);
    currentBaseKey = e.target.value;
    baseLayers[currentBaseKey].addTo(map);
  });

  // Confidence filters
  document.querySelectorAll('[data-confidence]').forEach(function(cb) {
    cb.addEventListener('change', function() {
      filters.confidence[cb.dataset.confidence] = cb.checked;
      rebuildAllLayers();
      updateStats();
    });
  });

  // Date range
  var dateMin = document.getElementById('dateMin');
  var dateMax = document.getElementById('dateMax');
  function updateDateLabels() {
    var minVal = parseInt(dateMin.value);
    var maxVal = parseInt(dateMax.value);
    document.getElementById('dateMinLabel').textContent = minVal < 0 ? Math.abs(minVal) + ' BC' : minVal + ' AD';
    document.getElementById('dateMaxLabel').textContent = maxVal < 0 ? Math.abs(maxVal) + ' BC' : maxVal + ' AD';
    filters.dateMin = minVal;
    filters.dateMax = maxVal;
  }
  dateMin.addEventListener('input', function() { updateDateLabels(); rebuildAllLayers(); updateStats(); });
  dateMax.addEventListener('input', function() { updateDateLabels(); rebuildAllLayers(); updateStats(); });

  // Special filters
  document.getElementById('filterOfficial').addEventListener('change', function(e) {
    filters.officialOnly = e.target.checked;
    rebuildAllLayers();
    updateStats();
  });
  document.getElementById('filterDeclassified').addEventListener('change', function(e) {
    filters.declassifiedOnly = e.target.checked;
    rebuildAllLayers();
    updateStats();
  });

  // Clear filters
  document.getElementById('clearFilters').addEventListener('click', function() {
    filters.confidence = { high: true, medium: true, low: true };
    filters.dateMin = -1000;
    filters.dateMax = 2026;
    filters.officialOnly = false;
    filters.declassifiedOnly = false;

    document.querySelectorAll('[data-confidence]').forEach(function(cb) { cb.checked = true; });
    dateMin.value = -1000;
    dateMax.value = 2026;
    updateDateLabels();
    document.getElementById('filterOfficial').checked = false;
    document.getElementById('filterDeclassified').checked = false;

    // Re-enable all subcategories
    for (var sub in filters.enabledSubcategories) {
      filters.enabledSubcategories[sub] = true;
    }
    document.querySelectorAll('[data-subcategory]').forEach(function(cb) { cb.checked = true; });

    rebuildAllLayers();
    updateStats();
  });

  // Search
  var searchInput = document.getElementById('searchInput');
  var searchResults = document.getElementById('searchResults');
  var searchTimeout;

  searchInput.addEventListener('input', function() {
    clearTimeout(searchTimeout);
    searchTimeout = setTimeout(function() {
      var query = searchInput.value.toLowerCase().trim();
      if (query.length < 2) { searchResults.innerHTML = ''; return; }

      var results = [];
      for (var key in allData) {
        allData[key].features.forEach(function(f) {
          var p = f.properties;
          var searchText = ((p.name || '') + ' ' + (p.name_es || '') + ' ' + (p.description || '')).toLowerCase();
          if (searchText.indexOf(query) !== -1) {
            results.push({ feature: f, layerKey: key });
          }
        });
      }

      searchResults.innerHTML = results.slice(0, 20).map(function(r) {
        var p = r.feature.properties;
        var cfg = LAYER_CONFIG[r.layerKey];
        var subCfg = cfg.subcategories[p.category] || {};
        return '<div class="search-result" data-id="' + p.id + '" data-layer="' + r.layerKey + '">' +
          '<div class="sr-name" style="color:' + (subCfg.color || cfg.primary) + '">' +
            (subCfg.icon || '') + ' ' + (p.name || 'Unknown') +
          '</div>' +
          '<div class="sr-meta">' +
            (p.date || '') +
            ' \u00B7 ' + (p.confidence || '').toUpperCase() +
            ' \u00B7 ' + (subCfg.label || p.category) +
          '</div>' +
        '</div>';
      }).join('');

      if (results.length === 0) {
        searchResults.innerHTML = '<div style="color:var(--text-secondary);font-size:12px;padding:8px;">No results found</div>';
      }
    }, 200);
  });

  searchResults.addEventListener('click', function(e) {
    var result = e.target.closest('.search-result');
    if (!result) return;
    var id = result.dataset.id;

    // Find the feature and pan to it
    for (var i = 0; i < allFeatureRefs.length; i++) {
      if (allFeatureRefs[i].feature.properties.id === id) {
        var ref = allFeatureRefs[i];
        var coords = ref.feature.geometry.coordinates;
        map.setView([coords[1], coords[0]], 14);
        if (ref.marker.openPopup) ref.marker.openPopup();
        break;
      }
    }
  });
}

// === STATISTICS === //

function updateStats() {
  var container = document.getElementById('statsContent');
  var totalAll = 0, shownAll = 0;

  var layerStats = {};
  for (var key in allData) {
    var total = allData[key].features.length;
    var shown = allData[key].features.filter(featurePassesFilter).length;
    layerStats[key] = { total: total, shown: shown };
    totalAll += total;
    shownAll += shown;
  }

  var confStats = { high: 0, medium: 0, low: 0 };
  var catStats = {};
  var oldest = null, newest = null;

  for (var key in allData) {
    allData[key].features.forEach(function(f) {
      if (!featurePassesFilter(f)) return;
      var p = f.properties;
      confStats[p.confidence] = (confStats[p.confidence] || 0) + 1;
      catStats[p.category] = (catStats[p.category] || 0) + 1;

      if (p.date) {
        var year = parseInt(p.date.substring(0, 4), 10);
        if (!isNaN(year)) {
          if (!oldest || year < oldest.year) oldest = { year: year, name: p.name };
          if (!newest || year > newest.year) newest = { year: year, name: p.name };
        }
      }
    });
  }

  var maxCount = Math.max(layerStats.paranormal.shown, layerStats.ancient.shown, layerStats.geology.shown, 1);

  function barRow(label, value, max, color) {
    var pct = Math.round((value / max) * 100);
    return '<div class="stat-bar-row">' +
      '<span class="stat-bar-label">' + label + '</span>' +
      '<div class="stat-bar"><div class="stat-bar-fill" style="width:' + pct + '%;background:' + color + '"></div></div>' +
      '<span class="stat-bar-value">' + value + '</span></div>';
  }

  var html = '<div class="stat-section">' +
    '<h3>Currently showing: ' + shownAll + ' / ' + totalAll + '</h3>' +
  '</div>';

  html += '<div class="stat-section"><h3>By Layer</h3>' +
    barRow('Paranormal', layerStats.paranormal.shown, maxCount, '#7C3AED') +
    barRow('Ancient', layerStats.ancient.shown, maxCount, '#D97706') +
    barRow('Geology', layerStats.geology.shown, maxCount, '#0D9488') +
  '</div>';

  var maxConf = Math.max(confStats.high || 0, confStats.medium || 0, confStats.low || 0, 1);
  html += '<div class="stat-section"><h3>By Confidence</h3>' +
    barRow('High', confStats.high || 0, maxConf, '#22C55E') +
    barRow('Medium', confStats.medium || 0, maxConf, '#EAB308') +
    barRow('Low', confStats.low || 0, maxConf, '#EF4444') +
  '</div>';

  if (oldest || newest) {
    html += '<div class="stat-section"><h3>Notable</h3>' +
      '<div style="font-size:12px;color:var(--text-secondary)">';
    if (oldest) html += 'Oldest: <strong>' + oldest.name + '</strong> (' + oldest.year + ')<br>';
    if (newest) html += 'Most recent: <strong>' + newest.name + '</strong> (' + newest.year + ')';
    html += '</div></div>';
  }

  container.innerHTML = html;
}

// === BOOTSTRAP === //

initMap();
initSidebar();
loadAllData().catch(function(err) {
  console.error('Error loading data:', err);
  document.getElementById('statusBar').textContent = 'Error loading data: ' + err.message;
});
