#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026-present Kaspar Winckler
# SPDX-License-Identifier: GPL-3.0-or-later

"""Generate the addon station catalog from Radio France's SvelteKit data."""

import json
import locale
import os
import pprint
import re
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass

import requests

from resources.lib.data import BRANDS as LEGACY_BRANDS


try:
    locale.setlocale(locale.LC_COLLATE, "fr_FR.UTF-8")
    _title_sort_key = locale.strxfrm
except locale.Error:
    # Minimal systems often do not install the French locale.
    _title_sort_key = str.casefold

SITE_BASE_URL = "https://radiofrance.fr"
STREAM_BASE_URL = "https://stream.radiofrance.fr"

BRAND_ROUTES = {
    "fip": "fip",
    "franceculture": "franceculture",
    "franceinfo": "franceinfo",
    "franceinter": "franceinter",
    "francemusique": "francemusique",
    "francebleu": "ici",
    "mouv": "mouv",
}

EXTRA_BRANDS = {
    "monpetitfranceinter": ("Mon Petit France Inter", "monpetitfranceinter"),
}

STREAM_ID_OVERRIDES = {
    # ICI local stream ID exceptions
    "francebleu_rcfm": "fbfrequenzamora",
    "francebleu_belfort_montbeliard": "fbbelfort",
    "francebleu_breizh_izel": "fbbreizizel",
    "francebleu_champagne_ardenne": "fbchampagne",
    "francebleu_normandie_caen": "fbbassenormandie",
    "francebleu_normandie_rouen": "fbhautenormandie",
    "francebleu_paris": "fb1071",
    "francebleu_saint_etienne_loire": "fbstetienne",
    # National web radio stream ID exceptions
    "francebleu_annee_80": "fb100pour100annees80",
    "francebleu_sud_lorraine": "fbsudlorraine",
    "francemusique_evenementielle": "francemusiquelabo",
    "francemusique_classique_easy": "francemusiqueeasyclassique",
    "francemusique_concert_rf": "francemusiqueconcertsradiofrance",
    "francemusique_la_baroque": "francemusiquebaroque",
    "francemusique_la_bo": "francemusiquebo",
}

TITLE_OVERRIDES = {
    # Accented & hyphenated French titles not present in SvelteKit highlight cards
    "fip_hip_hop": "FIP Hip-Hop",
    "fip_latines": "FIP Latines",
    "fip_sacre_francais": "FIP Sacré Français",
    "francebleu_belfort_montbeliard": "ICI Belfort-Montbéliard",
    "francebleu_besancon": "ICI Besançon",
    "francebleu_breizh_izel": "ICI Breizh Izel",
    "francebleu_champagne_ardenne": "ICI Champagne-Ardenne",
    "francebleu_drome_ardeche": "ICI Drôme Ardèche",
    "francebleu_gard_lozere": "ICI Gard Lozère",
    "francebleu_herault": "ICI Hérault",
    "francebleu_isere": "ICI Isère",
    "francebleu_la_rochelle": "ICI La Rochelle",
    "francebleu_loire_ocean": "ICI Loire Océan",
    "francebleu_lorraine_nord": "ICI Lorraine Nord",
    "francebleu_normandie_caen": "ICI Normandie (Caen)",
    "francebleu_normandie_rouen": "ICI Normandie (Rouen)",
    "francebleu_orleans": "ICI Orléans",
    "francebleu_pays_basque": "ICI Pays Basque",
    "francebleu_pays_d_auvergne": "ICI Pays d'Auvergne",
    "francebleu_pays_de_savoie": "ICI Pays de Savoie",
    "francebleu_perigord": "ICI Périgord",
    "francebleu_rcfm": "ICI RCFM",
    "francebleu_saint_etienne_loire": "ICI Saint-Étienne Loire",
    "francebleu_sud_lorraine": "ICI Sud Lorraine",
    "francemusique_evenementielle": "France Musique Événementielle",
}


@dataclass(frozen=True, slots=True)
class Station:
    title: str
    brand_name: str


@dataclass(frozen=True, slots=True)
class Brand:
    title: str
    stations: dict[str, Station]


def _resolve_ref(data, value, seen):
    if isinstance(value, int) and not isinstance(value, bool):
        if 0 <= value < len(data):
            return _unflatten(data, value, seen)
    return value


def _unflatten(data, index=0, seen=None):
    if not isinstance(data, list) or not data:
        return data
    if not isinstance(index, int) or isinstance(index, bool) or not (0 <= index < len(data)):
        return index
    if seen is None:
        seen = {}
    if index in seen:
        return seen[index]

    value = data[index]
    if isinstance(value, list):
        if value and value[0] in ("Date", "RegExp", "BigInt"):
            return value[1] if len(value) > 1 else None
        if value and value[0] in ("Set", "Map"):
            return [_resolve_ref(data, ref, seen) for ref in value[1:]]
        result = []
        seen[index] = result
        result.extend(_resolve_ref(data, ref, seen) for ref in value)
        return result

    if isinstance(value, dict):
        result = {}
        seen[index] = result
        for key, ref in value.items():
            result[key] = _resolve_ref(data, ref, seen)
        return result

    return value


def _fetch_trees(session, path):
    url = f"{SITE_BASE_URL}{path}/__data.json".replace("//__data.json", "/__data.json")
    response = session.get(url, timeout=20)
    response.raise_for_status()
    payload = response.json()

    nodes = payload.get("nodes") if isinstance(payload, dict) else None
    if not isinstance(nodes, list):
        raise RuntimeError(f"Expected SvelteKit nodes in response from {response.url}")

    trees = []
    for node in nodes:
        if not isinstance(node, dict) or "data" not in node:
            continue
        flat = json.loads(node["data"]) if isinstance(node["data"], str) else node["data"]
        header = flat[0] if isinstance(flat, list) and flat else None
        root_index = header.get("_") if isinstance(header, dict) else 0
        trees.append(_unflatten(flat, root_index if isinstance(root_index, int) else 0))
    return trees


def _walk(value, seen=None):
    if seen is None:
        seen = set()
    if isinstance(value, dict):
        if id(value) in seen:
            return
        seen.add(id(value))
        yield value
        for child in value.values():
            yield from _walk(child, seen)
    elif isinstance(value, list):
        if id(value) in seen:
            return
        seen.add(id(value))
        for child in value:
            yield from _walk(child, seen)


def _homepage_brand_titles(trees):
    titles = {}
    for tree in trees:
        for item in _walk(tree):
            if item.get("format") == "SLIDER_DIRECT_M":
                for entry in item.get("items", ()):
                    if not isinstance(entry, dict):
                        continue
                    brand_id = entry.get("brand")
                    props = entry.get("titleProps")
                    title = props.get("title") if isinstance(props, dict) else None
                    if brand_id and title:
                        titles[brand_id] = title.strip()
    return titles


def _station_and_brand(trees, expected_name):
    for tree in trees:
        if not isinstance(tree, dict):
            continue
        station = tree.get("station")
        if isinstance(station, dict) and station.get("name") == expected_name:
            brand = station.get("brand")
            return station, brand if isinstance(brand, dict) else {}
    return None, {}


def _highlight_titles(trees):
    titles = {}
    for tree in trees:
        for item in _walk(tree):
            if item.get("format") == "MOSAIC_DIRECT":
                for entry in item.get("items", ()):
                    if not isinstance(entry, dict):
                        continue
                    radio_name = entry.get("name")
                    title = entry.get("title")
                    if radio_name and title:
                        titles[radio_name] = title.strip()
            elif item.get("format") == "SLIDER_LIENS":
                for entry in item.get("items", ()):
                    if not isinstance(entry, dict):
                        continue
                    radio_name = entry.get("webradio")
                    props = entry.get("titleProps")
                    title = props.get("title") if isinstance(props, dict) else None
                    if radio_name and radio_name.startswith("francebleu_") and title:
                        titles.setdefault(radio_name, title.strip())
    return titles


def _ici_local_titles(session, identifiers):
    """Read each ICI local station's label from its page breadcrumb."""
    titles = {}
    for brand_name in identifiers:
        if not brand_name.startswith("francebleu_"):
            continue
        slug = brand_name.removeprefix("francebleu_").replace("_", "-")
        try:
            trees = _fetch_trees(session, f"/ici/{slug}")
        except (requests.RequestException, RuntimeError, ValueError):
            continue
        for tree in trees:
            if not isinstance(tree, dict):
                continue
            breadcrumb = tree.get("breadcrumb")
            if not isinstance(breadcrumb, list) or len(breadcrumb) < 3:
                continue
            entry = breadcrumb[2]
            label = entry.get("label") if isinstance(entry, dict) else None
            if isinstance(label, str) and label.strip():
                titles[brand_name] = label.strip()
                break
    return titles


def _legacy_ici_titles(identifiers):
    """Bridge known ICI local names to their current catalog display titles."""
    current_titles = {
        station.brand_name: station.title
        for station in LEGACY_BRANDS["francebleu"].stations.values()
    }
    legacy_name_by_current_name = {
        "francebleu_sud_lorraine": "francebleu_sudlorraine",
    }
    titles = {}
    for brand_name in identifiers:
        legacy_name = legacy_name_by_current_name.get(brand_name)
        title = current_titles.get(legacy_name) if legacy_name else None
        if title is None:
            title = current_titles.get(brand_name)
        if title is not None:
            titles[brand_name] = title
    return titles


def _derive_radio_id(brand_name):
    if brand_name in STREAM_ID_OVERRIDES:
        return STREAM_ID_OVERRIDES[brand_name]
    if brand_name.startswith("francebleu_"):
        return "fb" + re.sub(r"[^a-z0-9]", "", brand_name.removeprefix("francebleu_").lower())
    return re.sub(r"[^a-z0-9]", "", brand_name.lower())


def _derive_title(
    brand_title,
    brand_name,
    highlight_titles,
    route_titles=None,
    legacy_titles=None,
):
    legacy_title = (legacy_titles or {}).get(brand_name)
    if legacy_title:
        return legacy_title

    if brand_name in TITLE_OVERRIDES:
        return TITLE_OVERRIDES[brand_name]

    route_titles = route_titles or {}
    title = route_titles.get(brand_name) or highlight_titles.get(brand_name)
    if not title:
        suffix = brand_name
        for prefix in ("francebleu_", "francemusique_", "franceinter_", "fip_", "mouv_"):
            if suffix.startswith(prefix):
                suffix = suffix[len(prefix):]
                break
        words = suffix.replace("_", " ").replace("pour100", "100%").split()
        title = " ".join(word.title() for word in words)

    if not title.casefold().startswith(brand_title.casefold()):
        return f"{brand_title} {title}"
    return title


def _check_stream_url(session, radio_id):
    url = f"{STREAM_BASE_URL}/{radio_id}/{radio_id}.m3u8"
    try:
        response = session.head(url, allow_redirects=True, timeout=10)
        return url if response.status_code == 200 else None
    except requests.RequestException:
        return None


def get_data():
    pending_stations = {}  # brand_id -> (brand_title, list[(radio_id, title, brand_name)])

    with requests.Session() as session:
        session.headers.update({"User-Agent": "Mozilla/5.0"})
        home_trees = _fetch_trees(session, "/")
        brand_titles = _homepage_brand_titles(home_trees)

        for brand_id, route in BRAND_ROUTES.items():
            trees = _fetch_trees(session, f"/{route}")
            station_data, radio_data = _station_and_brand(trees, brand_id)
            brand_title = (
                (station_data.get("title") if station_data else None)
                or brand_titles.get(brand_id)
                or brand_id
            )

            identifiers = set()
            locale_identifiers = set()
            for key in ("webradios", "locales"):
                values = radio_data.get(key, ())
                if isinstance(values, list):
                    identifiers.update(v for v in values if isinstance(v, str))
                    if key == "locales":
                        locale_identifiers.update(
                            v for v in values if isinstance(v, str)
                        )

            # The ICI page's base brand is not a playable radio; its web radios
            # and local stations are enumerated by the arrays above.
            if brand_id != "francebleu":
                identifiers.add(brand_id)

            highlights = _highlight_titles(trees)
            legacy_titles = (
                _legacy_ici_titles(locale_identifiers)
                if brand_id == "francebleu"
                else {}
            )
            route_titles = (
                _ici_local_titles(session, locale_identifiers - legacy_titles.keys())
                if brand_id == "francebleu"
                else {}
            )
            entries = []
            for brand_name in identifiers:
                radio_id = _derive_radio_id(brand_name)
                title = (
                    brand_title
                    if brand_name == brand_id
                    else _derive_title(
                        brand_title,
                        brand_name,
                        highlights,
                        route_titles,
                        legacy_titles,
                    )
                )
                entries.append((radio_id, title, brand_name))
            pending_stations[brand_id] = (brand_title, entries)

        for brand_id, (default_title, radio_id) in EXTRA_BRANDS.items():
            brand_title = brand_titles.get(brand_id, default_title)
            pending_stations[brand_id] = (
                brand_title,
                [(radio_id, brand_title, brand_id)],
            )

        # Validate all HLS stream URLs concurrently.
        all_radio_ids = [
            radio_id
            for _, entries in pending_stations.values()
            for radio_id, _, _ in entries
        ]
        with ThreadPoolExecutor(max_workers=16) as pool:
            stream_urls = dict(
                zip(
                    all_radio_ids,
                    pool.map(
                        lambda radio_id: _check_stream_url(session, radio_id),
                        all_radio_ids,
                    ),
                )
            )

    brands = {}
    for brand_id, (brand_title, entries) in pending_stations.items():
        stations = {}
        for radio_id, title, brand_name in entries:
            stream_url = stream_urls.get(radio_id)
            if not stream_url:
                raise RuntimeError(
                    f"Missing or invalid HLS stream for {brand_name} ({radio_id})"
                )
            stations[radio_id] = Station(
                title=title,
                brand_name=brand_name,
            )
        sorted_stations = dict(
            sorted(stations.items(), key=lambda pair: _title_sort_key(pair[1].title))
        )
        brands[brand_id] = Brand(title=brand_title, stations=sorted_stations)
    return dict(sorted(brands.items(), key=lambda pair: _title_sort_key(pair[1].title)))


def _catalog_source(brands):
    return "\n".join(
        (
            "# SPDX-FileCopyrightText: 2026-present Kaspar Winckler",
            "# SPDX-License-Identifier: GPL-3.0-or-later",
            "# Generated by update_data.py.",
            "",
            "from dataclasses import dataclass",
            "",
            "",
            "@dataclass(frozen=True, slots=True)",
            "class Station:",
            "    title: str",
            "    brand_name: str",
            "",
            "",
            "@dataclass(frozen=True, slots=True)",
            "class Brand:",
            "    title: str",
            "    stations: dict[str, Station]",
            "",
            "",
            "BRANDS = " + pprint.pformat(brands, sort_dicts=False, width=88),
            "",
            'STREAM_BASE_URL = "https://stream.radiofrance.fr"',
            "",
            "",
            "def stream_url(radio_id):",
            '    return f"{STREAM_BASE_URL}/{radio_id}/{radio_id}.m3u8"',
            "",
            "",
            "RADIOS = {",
            "    radio_id: (brand_id, station)",
            "    for brand_id, brand in BRANDS.items()",
            "    for radio_id, station in brand.stations.items()",
            "}",
            "STREAMS = {stream_url(radio_id): radio for radio_id, radio in RADIOS.items()}",
            "",
        )
    )


if __name__ == "__main__":
    generated_brands = get_data()
    output_path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "resources",
        "lib",
        "data.py",
    )
    with open(output_path, "w", encoding="utf-8") as output_file:
        output_file.write(_catalog_source(generated_brands))
    print(f"Updated {output_path}")
