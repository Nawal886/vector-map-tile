/**
 * Vector Map Tile (VMT) Viewer — Kota Bandung
 * Menggunakan MapLibre GL JS untuk merender tile vektor MVT (.pbf) secara murni.
 */

const BANDUNG_CENTER = [107.6191, -6.9175];
const BANDUNG_BOUNDS = [
  [107.515, -6.995], // Southwest
  [107.765, -6.815], // Northeast
];

// Bangun URL relatif terhadap lokasi halaman agar kompatibel dengan localhost & GitHub Pages subpath
function getTileTemplateUrl() {
  const cleanHref = window.location.href.split("?")[0].split("#")[0];
  const baseUrl = cleanHref.endsWith("/")
    ? cleanHref
    : cleanHref.replace(/\/[^/]*$/, "/");
  return `${baseUrl}tiles/{z}/{x}/{y}.pbf`;
}

// Konversi koordinat geografis (lon, lat) dan zoom ke koordinat tile Slippy Map (X, Y)
function lonLatToTile(lon, lat, zoom) {
  const z = Math.min(14, Math.max(11, Math.round(zoom)));
  const n = Math.pow(2, z);
  const x = Math.floor(((lon + 180) / 360) * n);
  const latRad = (lat * Math.PI) / 180;
  const y = Math.floor(
    ((1 - Math.log(Math.tan(latRad) + 1 / Math.cos(latRad)) / Math.PI) / 2) * n
  );
  return { z, x, y };
}

const THEMES = {
  light: {
    bg: "#f4f1ea",
    park: "#cbe6b8",
    water: "#93d5f6",
    waterway: "#5ab4e6",
    rail: "#8b5cf6",
    roadCasing: "#d6d3cd",
    roadMotorway: "#ef4444",
    roadTrunk: "#f97316",
    roadPrimary: "#f59e0b",
    roadSecondary: "#fde047",
    roadTertiary: "#ffffff",
    placeDot: "#dc2626",
    placeText: "#1e293b",
    placeHalo: "#ffffff",
  },
  dark: {
    bg: "#0b1120",
    park: "#143528",
    water: "#0c3554",
    waterway: "#0284c7",
    rail: "#a78bfa",
    roadCasing: "#020617",
    roadMotorway: "#f87171",
    roadTrunk: "#fb923c",
    roadPrimary: "#fbbf24",
    roadSecondary: "#94a3b8",
    roadTertiary: "#475569",
    placeDot: "#38bdf8",
    placeText: "#f1f5f9",
    placeHalo: "#0f172a",
  },
};

function buildVectorStyle(themeName) {
  const c = THEMES[themeName] || THEMES.light;
  const tileTemplate = getTileTemplateUrl();

  return {
    version: 8,
    name: `Bandung Vector Map (${themeName})`,
    glyphs: "https://demotiles.maplibre.org/font/{fontstack}/{range}.pbf",
    sources: {
      bandung_vmt: {
        type: "vector",
        tiles: [tileTemplate],
        minzoom: 11,
        maxzoom: 14,
        bounds: [107.545, -6.97, 107.735, -6.84],
        attribution: "© OpenStreetMap contributors (ODbL)",
      },
    },
    layers: [
      {
        id: "background",
        type: "background",
        paint: { "background-color": c.bg },
      },
      {
        id: "landuse-fill",
        type: "fill",
        source: "bandung_vmt",
        "source-layer": "landuse",
        paint: {
          "fill-color": c.park,
          "fill-opacity": 0.75,
        },
      },
      {
        id: "water-fill",
        type: "fill",
        source: "bandung_vmt",
        "source-layer": "water",
        paint: {
          "fill-color": c.water,
        },
      },
      {
        id: "waterway-line",
        type: "line",
        source: "bandung_vmt",
        "source-layer": "waterway",
        layout: { "line-cap": "round", "line-join": "round" },
        paint: {
          "line-color": c.waterway,
          "line-width": [
            "interpolate",
            ["linear"],
            ["zoom"],
            11, 1.2,
            14, 3.2,
          ],
        },
      },
      {
        id: "railway-line",
        type: "line",
        source: "bandung_vmt",
        "source-layer": "railway",
        paint: {
          "line-color": c.rail,
          "line-width": 1.6,
          "line-dasharray": [3, 2],
        },
      },
      {
        id: "roads-casing",
        type: "line",
        source: "bandung_vmt",
        "source-layer": "roads",
        layout: { "line-cap": "round", "line-join": "round" },
        paint: {
          "line-color": c.roadCasing,
          "line-width": [
            "interpolate",
            ["linear"],
            ["zoom"],
            11,
            [
              "match",
              ["get", "class"],
              "motorway", 3.5,
              "trunk", 3,
              "primary", 2.2,
              "secondary", 1.5,
              0.8,
            ],
            14,
            [
              "match",
              ["get", "class"],
              "motorway", 8,
              "trunk", 7,
              "primary", 6,
              "secondary", 4.5,
              3,
            ],
          ],
        },
      },
      {
        id: "roads-line",
        type: "line",
        source: "bandung_vmt",
        "source-layer": "roads",
        layout: { "line-cap": "round", "line-join": "round" },
        paint: {
          "line-color": [
            "match",
            ["get", "class"],
            "motorway", c.roadMotorway,
            "trunk", c.roadTrunk,
            "primary", c.roadPrimary,
            "secondary", c.roadSecondary,
            c.roadTertiary,
          ],
          "line-width": [
            "interpolate",
            ["linear"],
            ["zoom"],
            11,
            [
              "match",
              ["get", "class"],
              "motorway", 2,
              "trunk", 1.8,
              "primary", 1.4,
              "secondary", 1,
              0.5,
            ],
            14,
            [
              "match",
              ["get", "class"],
              "motorway", 5.5,
              "trunk", 4.8,
              "primary", 4,
              "secondary", 3,
              1.8,
            ],
          ],
        },
      },
      {
        id: "places-circle",
        type: "circle",
        source: "bandung_vmt",
        "source-layer": "places",
        paint: {
          "circle-radius": [
            "match",
            ["get", "rank"],
            1, 6,
            2, 4.5,
            3,
          ],
          "circle-color": c.placeDot,
          "circle-stroke-width": 1.5,
          "circle-stroke-color": c.placeHalo,
        },
      },
      {
        id: "places-label",
        type: "symbol",
        source: "bandung_vmt",
        "source-layer": "places",
        layout: {
          "text-field": ["get", "name"],
          "text-font": ["Open Sans Regular", "Arial Unicode MS Regular"],
          "text-size": [
            "match",
            ["get", "rank"],
            1, 14,
            2, 12,
            10.5,
          ],
          "text-offset": [0, 1.1],
          "text-anchor": "top",
          "text-max-width": 10,
        },
        paint: {
          "text-color": c.placeText,
          "text-halo-color": c.placeHalo,
          "text-halo-width": 1.5,
        },
      },
    ],
  };
}

const LAYER_GROUPS = {
  landuse: ["landuse-fill"],
  water: ["water-fill", "waterway-line"],
  railway: ["railway-line"],
  roads: ["roads-casing", "roads-line"],
  places: ["places-circle", "places-label"],
};

let currentTheme = "light";

const map = new maplibregl.Map({
  container: "map",
  style: buildVectorStyle(currentTheme),
  center: BANDUNG_CENTER,
  zoom: 13,
  minZoom: 11,
  maxZoom: 15.5,
  maxBounds: BANDUNG_BOUNDS,
});

map.showTileBoundaries = true;

map.addControl(new maplibregl.NavigationControl({ showCompass: true }), "top-right");
map.addControl(new maplibregl.ScaleControl({ maxWidth: 120, unit: "metric" }), "bottom-right");

// Elemen HUD
const hudZ = document.getElementById("hud-z");
const hudX = document.getElementById("hud-x");
const hudY = document.getElementById("hud-y");
const hudLonLat = document.getElementById("hud-lonlat");
const hudTileUrl = document.getElementById("hud-tile-url");
const toastEl = document.getElementById("toast");

function showToast(msg) {
  toastEl.textContent = msg;
  toastEl.classList.add("show");
  setTimeout(() => toastEl.classList.remove("show"), 2200);
}

function updateHUD(lngLatOverride = null) {
  const center = lngLatOverride || map.getCenter();
  const zoom = map.getZoom();
  const { z, x, y } = lonLatToTile(center.lng, center.lat, zoom);

  hudZ.textContent = String(z);
  hudX.textContent = String(x);
  hudY.textContent = String(y);
  hudLonLat.textContent = `${center.lng.toFixed(4)}, ${center.lat.toFixed(4)}`;

  const resolvedUrl = getTileTemplateUrl()
    .replace("{z}", z)
    .replace("{x}", x)
    .replace("{y}", y);
  hudTileUrl.value = resolvedUrl;
}

map.on("load", () => updateHUD());
map.on("move", () => updateHUD());
map.on("mousemove", (e) => updateHUD(e.lngLat));

// Klik fitur vektor untuk inspeksi atribut MVT
const INTERACTIVE_LAYERS = [
  "roads-line",
  "waterway-line",
  "water-fill",
  "landuse-fill",
  "railway-line",
  "places-circle",
];

map.on("click", INTERACTIVE_LAYERS, (e) => {
  if (!e.features || e.features.length === 0) return;
  const feat = e.features[0];
  const props = feat.properties || {};
  const title = props.name || "(Tanpa Nama)";
  const details = Object.entries(props)
    .filter(([k]) => k !== "name")
    .map(([k, v]) => `<div><strong>${k}:</strong> ${v}</div>`)
    .join("");

  new maplibregl.Popup()
    .setLngLat(e.lngLat)
    .setHTML(
      `<div class="popup-title">${title}</div>` +
        `<div class="popup-meta"><div><strong>layer:</strong> ${feat.sourceLayer}</div>${details}</div>`
    )
    .addTo(map);
});

map.on("mouseenter", INTERACTIVE_LAYERS, () => {
  map.getCanvas().style.cursor = "pointer";
});
map.on("mouseleave", INTERACTIVE_LAYERS, () => {
  map.getCanvas().style.cursor = "";
});

// Salin URL & cURL
document.getElementById("btn-copy-url").addEventListener("click", async () => {
  await navigator.clipboard.writeText(hudTileUrl.value);
  showToast("URL tile berhasil disalin!");
});

document.getElementById("btn-copy-curl").addEventListener("click", async () => {
  const cmd = `curl -I "${hudTileUrl.value}"`;
  await navigator.clipboard.writeText(cmd);
  showToast("Perintah cURL berhasil disalin!");
});

// Toggle Grid XYZ
document.getElementById("toggle-grid").addEventListener("change", (e) => {
  map.showTileBoundaries = e.target.checked;
});

// Ganti tema (Light / Dark)
document.querySelectorAll(".seg-btn").forEach((btn) => {
  btn.addEventListener("click", () => {
    const theme = btn.dataset.theme;
    if (theme === currentTheme) return;
    currentTheme = theme;
    document.querySelectorAll(".seg-btn").forEach((b) => b.classList.remove("active"));
    btn.classList.add("active");
    map.setStyle(buildVectorStyle(theme));
    // Terapkan ulang status visibilitas layer setelah style diganti
    map.once("styledata", syncLayerVisibility);
  });
});

function syncLayerVisibility() {
  document.querySelectorAll(".layer-toggle").forEach((chk) => {
    const group = chk.dataset.layerGroup;
    const vis = chk.checked ? "visible" : "none";
    (LAYER_GROUPS[group] || []).forEach((layerId) => {
      if (map.getLayer(layerId)) {
        map.setLayoutProperty(layerId, "visibility", vis);
      }
    });
  });
}

document.querySelectorAll(".layer-toggle").forEach((chk) => {
  chk.addEventListener("change", syncLayerVisibility);
});

// Preset lokasi Bandung
document.querySelectorAll(".preset-btn").forEach((btn) => {
  btn.addEventListener("click", () => {
    const lon = parseFloat(btn.dataset.lon);
    const lat = parseFloat(btn.dataset.lat);
    const zoom = parseFloat(btn.dataset.zoom);
    map.flyTo({ center: [lon, lat], zoom, speed: 1.4 });
  });
});

// Mobile sidebar toggle
document.getElementById("btn-toggle-sidebar").addEventListener("click", () => {
  document.getElementById("sidebar").classList.toggle("open");
});
