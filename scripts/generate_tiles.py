"""
Vector Map Tile Generator (.pbf) untuk Kota Bandung, Jawa Barat, Indonesia.

Sumber Data: OpenStreetMap (OSM) melalui Overpass API (Lisensi ODbL 1.0).
Format Output: Mapbox Vector Tile (MVT v2.1) uncompressed (.pbf) pada struktur:
    tiles/{z}/{x}/{y}.pbf

Catatan Penting GitHub Pages:
GitHub Pages menyajikan file .pbf tanpa header `Content-Encoding: gzip`.
Oleh karena itu, file .pbf dihasilkan dalam bentuk raw/uncompressed protobuf
agar MapLibre GL JS dapat mem-parsing tile secara langsung di browser tanpa error.
"""

from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path
from typing import Any

import mapbox_vector_tile
import mercantile
import requests
from shapely.geometry import LineString, MultiPolygon, Point, Polygon, box, mapping
from shapely.ops import transform

# Bounding Box Kota Bandung (West, South, East, North)
BANDUNG_BBOX = (107.5450, -6.9700, 107.7350, -6.8400)
ZOOM_LEVELS = [11, 12, 13, 14]

OVERPASS_ENDPOINTS = [
    "https://overpass-api.de/api/interpreter",
    "https://overpass.private.coffee/api/interpreter",
    "https://maps.mail.ru/osm/tools/overpass/api/interpreter",
]

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_CACHE_PATH = Path(__file__).resolve().parent / "bandung_osm_cache.json"
TILES_DIR = ROOT_DIR / "tiles"


def build_overpass_query(west: float, south: float, east: float, north: float) -> str:
    """Bangun query Overpass QL untuk mengambil fitur peta Kota Bandung."""
    bbox = f"{south},{west},{north},{east}"
    return f"""
[out:json][timeout:90];
(
  // Jaringan jalan utama hingga sekunder/tersier + jalan perumahan di pusat
  way["highway"~"^(motorway|trunk|primary|secondary|tertiary|motorway_link|trunk_link|primary_link|secondary_link)$"]({bbox});
  // Sungai dan saluran air
  way["waterway"~"^(river|stream|canal)$"]({bbox});
  // Area air dan taman/ruang terbuka hijau
  way["natural"="water"]({bbox});
  way["leisure"~"^(park|garden|stadium|pitch)$"]({bbox});
  way["landuse"~"^(forest|grass|recreation_ground|park)$"]({bbox});
  // Rel kereta api
  way["railway"="rail"]({bbox});
  // Titik wilayah, kecamatan, kelurahan, stasiun, kampus, wisata
  node["place"~"^(city|town|suburb|quarter|neighbourhood|village)$"]({bbox});
  node["railway"="station"]({bbox});
  node["amenity"~"^(university|hospital|townhall)$"]({bbox});
  node["tourism"~"^(attraction|museum)$"]({bbox});
);
out body;
>;
out skel qt;
""".strip()


def fetch_osm_data() -> dict[str, Any]:
    """Ambil data OSM Kota Bandung dari Overpass API atau cache lokal."""
    if DATA_CACHE_PATH.exists():
        print(f"[INFO] Memuat data OSM dari cache: {DATA_CACHE_PATH}")
        with DATA_CACHE_PATH.open("r", encoding="utf-8") as f:
            return json.load(f)

    query = build_overpass_query(*BANDUNG_BBOX)
    last_err: Exception | None = None

    headers = {
        "User-Agent": "VectorMapTile-Bandung-AcademicProject/1.0 (https://github.com/)",
        "Accept": "application/json",
    }
    for endpoint in OVERPASS_ENDPOINTS:
        print(f"[INFO] Mengambil data OSM Kota Bandung dari {endpoint} ...")
        try:
            resp = requests.post(endpoint, data={"data": query}, headers=headers, timeout=120)
            resp.raise_for_status()
            data = resp.json()
            if "elements" in data and len(data["elements"]) > 0:
                with DATA_CACHE_PATH.open("w", encoding="utf-8") as f:
                    json.dump(data, f, ensure_ascii=False)
                print(f"[OK] Berhasil mengunduh {len(data['elements'])} elemen OSM.")
                return data
        except Exception as exc:
            print(f"[WARN] Gagal dari {endpoint}: {exc}")
            last_err = exc
            time.sleep(2)

    raise RuntimeError(f"Gagal mengambil data OSM dari semua endpoint: {last_err}")


def parse_osm_elements(data: dict[str, Any]) -> dict[str, list[dict[str, Any]]]:
    """Konversi elemen JSON Overpass menjadi fitur geometri Shapely per layer."""
    nodes: dict[int, tuple[float, float]] = {}
    layers: dict[str, list[dict[str, Any]]] = {
        "landuse": [],
        "water": [],
        "waterway": [],
        "railway": [],
        "roads": [],
        "places": [],
    }

    for el in data.get("elements", []):
        if el.get("type") == "node":
            nodes[el["id"]] = (el["lon"], el["lat"])

    for el in data.get("elements", []):
        el_type = el.get("type")
        tags = el.get("tags", {})
        if not tags:
            continue

        if el_type == "node" and el["id"] in nodes:
            lon, lat = nodes[el["id"]]
            geom = Point(lon, lat)
            name = tags.get("name", "")
            if not name:
                continue

            kind = (
                tags.get("place")
                or tags.get("railway")
                or tags.get("amenity")
                or tags.get("tourism")
                or "poi"
            )
            rank = 3
            if tags.get("place") == "city":
                rank = 1
            elif tags.get("place") in ("suburb", "town") or tags.get("railway") == "station":
                rank = 2

            layers["places"].append({
                "geometry": geom,
                "properties": {
                    "name": name,
                    "kind": kind,
                    "rank": rank,
                },
            })

        elif el_type == "way":
            coords = [nodes[nid] for nid in el.get("nodes", []) if nid in nodes]
            if len(coords) < 2:
                continue

            is_closed = len(coords) >= 4 and coords[0] == coords[-1]
            name = tags.get("name", "")

            if tags.get("highway"):
                hw = tags["highway"]
                road_class = "minor"
                if hw in ("motorway", "motorway_link"):
                    road_class = "motorway"
                elif hw in ("trunk", "trunk_link"):
                    road_class = "trunk"
                elif hw in ("primary", "primary_link"):
                    road_class = "primary"
                elif hw in ("secondary", "secondary_link"):
                    road_class = "secondary"
                elif hw == "tertiary":
                    road_class = "tertiary"

                layers["roads"].append({
                    "geometry": LineString(coords),
                    "properties": {
                        "name": name,
                        "highway": hw,
                        "class": road_class,
                    },
                })

            elif tags.get("waterway"):
                layers["waterway"].append({
                    "geometry": LineString(coords),
                    "properties": {
                        "name": name,
                        "kind": tags["waterway"],
                    },
                })

            elif tags.get("railway") == "rail":
                layers["railway"].append({
                    "geometry": LineString(coords),
                    "properties": {
                        "name": name,
                        "kind": "rail",
                    },
                })

            elif is_closed and tags.get("natural") == "water":
                poly = Polygon(coords)
                if poly.is_valid and not poly.is_empty:
                    layers["water"].append({
                        "geometry": poly,
                        "properties": {"name": name, "kind": "water"},
                    })

            elif is_closed and (tags.get("leisure") or tags.get("landuse")):
                poly = Polygon(coords)
                if poly.is_valid and not poly.is_empty:
                    kind = tags.get("leisure") or tags.get("landuse") or "park"
                    layers["landuse"].append({
                        "geometry": poly,
                        "properties": {"name": name, "kind": kind},
                    })

    for lname, feats in layers.items():
        print(f"  - Layer '{lname}': {len(feats)} fitur")
    return layers


def lonlat_to_tile_coords(
    geom: Any, bounds: mercantile.LngLatBbox, extent: int = 4096
) -> Any:
    """
    Transformasi geometri dari WGS84 (lon, lat) ke koordinat lokal tile MVT
    (0..extent, dengan sumbu Y dari bawah ke atas sesuai spesifikasi mapbox_vector_tile).
    """
    west, south, east, north = bounds.west, bounds.south, bounds.east, bounds.north
    span_x = east - west
    span_y = north - south

    def _proj(x: float, y: float, z: float | None = None) -> tuple[float, float]:
        tx = (x - west) / span_x * extent
        ty = (y - south) / span_y * extent
        return (tx, ty)

    return transform(_proj, geom)


def should_include_feature(layer_name: str, props: dict[str, Any], zoom: int) -> bool:
    """Filter detail fitur berdasarkan tingkat zoom (generalization)."""
    if layer_name == "roads":
        rc = props.get("class", "minor")
        if zoom <= 11:
            return rc in ("motorway", "trunk", "primary")
        if zoom == 12:
            return rc in ("motorway", "trunk", "primary", "secondary")
        return True
    if layer_name == "places":
        rank = props.get("rank", 3)
        if zoom <= 11:
            return rank <= 2
        if zoom == 12:
            return rank <= 2
        return True
    return True


def generate_tiles(layers: dict[str, list[dict[str, Any]]]) -> dict[str, Any]:
    """Potong fitur ke grid XYZ dan encode menjadi file .pbf (MVT)."""
    tiles_list = list(mercantile.tiles(*BANDUNG_BBOX, zooms=ZOOM_LEVELS))
    print(f"[INFO] Membuat {len(tiles_list)} vector tile (.pbf) untuk zoom {ZOOM_LEVELS}...")

    stats = {"total_tiles": 0, "non_empty_tiles": 0, "by_zoom": {}, "sample_tiles": []}
    extent = 4096

    for tile in tiles_list:
        bounds = mercantile.bounds(tile)
        # Sedikit buffer agar garis di tepi tile tidak terpotong kasar
        pad_x = (bounds.east - bounds.west) * 0.02
        pad_y = (bounds.north - bounds.south) * 0.02
        clip_box = box(
            bounds.west - pad_x,
            bounds.south - pad_y,
            bounds.east + pad_x,
            bounds.north + pad_y,
        )

        mvt_layers = []
        total_feats_in_tile = 0

        for layer_name, features in layers.items():
            tile_features = []
            for feat in features:
                if not should_include_feature(layer_name, feat["properties"], tile.z):
                    continue
                geom = feat["geometry"]
                if not geom.intersects(clip_box):
                    continue

                clipped = geom.intersection(clip_box)
                if clipped.is_empty:
                    continue

                local_geom = lonlat_to_tile_coords(clipped, bounds, extent=extent)
                if local_geom.is_empty:
                    continue

                tile_features.append({
                    "geometry": mapping(local_geom),
                    "properties": feat["properties"],
                })

            if tile_features:
                total_feats_in_tile += len(tile_features)
                mvt_layers.append({
                    "name": layer_name,
                    "features": tile_features,
                })

        # Tulis tile .pbf (meski kosong tetap valid MVT jika diperlukan, namun kita tulis semua dalam bbox)
        out_path = TILES_DIR / str(tile.z) / str(tile.x) / f"{tile.y}.pbf"
        out_path.parent.mkdir(parents=True, exist_ok=True)
        pbf_bytes = mapbox_vector_tile.encode(mvt_layers, default_options={"extents": extent})
        out_path.write_bytes(pbf_bytes)

        stats["total_tiles"] += 1
        if total_feats_in_tile > 0:
            stats["non_empty_tiles"] += 1
        z_key = str(tile.z)
        stats["by_zoom"][z_key] = stats["by_zoom"].get(z_key, 0) + 1

        if len(stats["sample_tiles"]) < 10 and total_feats_in_tile > 0:
            stats["sample_tiles"].append({
                "z": tile.z,
                "x": tile.x,
                "y": tile.y,
                "bytes": len(pbf_bytes),
                "features": total_feats_in_tile,
            })

    return stats


def main() -> int:
    try:
        raw_data = fetch_osm_data()
        layers = parse_osm_elements(raw_data)
        stats = generate_tiles(layers)

        metadata = {
            "name": "Kota Bandung Vector Tiles",
            "format": "pbf",
            "compression": "none (uncompressed MVT for GitHub Pages compatibility)",
            "bounds": list(BANDUNG_BBOX),
            "center": [107.6191, -6.9175, 13],
            "minzoom": min(ZOOM_LEVELS),
            "maxzoom": max(ZOOM_LEVELS),
            "attribution": "© OpenStreetMap contributors (ODbL)",
            "stats": stats,
        }
        meta_path = TILES_DIR / "metadata.json"
        meta_path.write_text(json.dumps(metadata, indent=2, ensure_ascii=False), encoding="utf-8")

        print(f"\n[SELESAI] Total tile dibuat: {stats['total_tiles']} ({stats['non_empty_tiles']} berisi fitur)")
        print(f"Distribusi per zoom: {stats['by_zoom']}")
        print(f"Metadata tersimpan di: {meta_path}")
        return 0
    except Exception as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
