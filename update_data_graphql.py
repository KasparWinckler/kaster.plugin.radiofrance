#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026-present Kaspar Winckler
# SPDX-License-Identifier: GPL-3.0-or-later

import locale
import os
import pprint
import sys
from dataclasses import dataclass

import requests


try:
    locale.setlocale(locale.LC_COLLATE, "fr_FR.UTF-8")
    _title_sort_key = locale.strxfrm
except locale.Error:
    _title_sort_key = str.casefold

XTOKEN = sys.argv[1]
STREAM_BASE_URL = "https://stream.radiofrance.fr"

BRAND_NAME_OVERRIDES = {
    "fip_hip_hop": "fip_hiphop",
    "fip_sacrefrancais": "fip_sacre_francais",
    "francemusique_la_baroque": "francemusique_baroque",
    "francemusique_la_bo": "francemusique_bo",
    "francebleu_100pour100annees80": "francebleu_100pour100_annees80",
    "elsass": "francebleu_elsass",
    "francebleu_sur_lorraine": "francebleu_sudlorraine",
}


@dataclass(frozen=True, slots=True)
class Station:
    title: str
    brand_name: str


@dataclass(frozen=True, slots=True)
class Brand:
    title: str
    stations: dict[str, Station]


def _query_graphql(query):
    url = "https://openapi.radiofrance.fr/v1/graphql"
    response = requests.post(
        url, headers={"x-token": XTOKEN}, json={"query": query}, timeout=15
    )
    response.raise_for_status()
    payload = response.json()

    if "errors" in payload:
        raise RuntimeError(f"GraphQL errors: {payload['errors']}")

    return payload["data"]


def _url_exists(session, url):
    try:
        response = session.head(url, allow_redirects=True, timeout=10)
        return response.status_code == 200
    except requests.RequestException:
        return False


def _get_stream_url(session, radio_id):
    url = f"{STREAM_BASE_URL}/{radio_id}/{radio_id}.m3u8"
    return url if _url_exists(session, url) else None


def get_data():
    query = """
    {
      brands {
        id
        title
        liveStream
        localRadios {
          id
          title
          liveStream
        }
        webRadios {
          id
          title
          liveStream
        }
      }
    }
    """

    with requests.Session() as session:
        monpetit_stream_url = _get_stream_url(session, "monpetitfranceinter")
        if not monpetit_stream_url:
            raise RuntimeError("Missing or invalid HLS stream for monpetitfranceinter")
        brands = {
            "monpetitfranceinter": Brand(
                title="Mon Petit France Inter",
                stations={
                    "monpetitfranceinter": Station(
                        title="Mon Petit France Inter",
                        brand_name="monpetitfranceinter",
                    ),
                },
            ),
        }

        for brand in _query_graphql(query)["brands"]:
            brand_id = brand["id"].lower()
            brand_title = brand["title"]
            stations = {}

            for group in ([brand], brand.get("localRadios"), brand.get("webRadios")):
                for radio in group or ():
                    live_stream = radio.get("liveStream")
                    if not live_stream:
                        continue

                    radio_id = live_stream.split("/")[-1].split("-")[0]
                    radio_title = radio["title"]

                    if not radio_title.lower().startswith(brand_title.lower()):
                        radio_title = f"{brand_title} {radio_title}"

                    raw_brand_name = radio["id"].lower()
                    brand_name = BRAND_NAME_OVERRIDES.get(
                        raw_brand_name, raw_brand_name
                    )

                    stream_url = _get_stream_url(session, radio_id)
                    if not stream_url:
                        raise RuntimeError(
                            f"Missing or invalid HLS stream for {brand_name} ({radio_id})"
                        )
                    stations[radio_id] = Station(
                        title=radio_title,
                        brand_name=brand_name,
                    )

            if stations:
                sorted_stations = dict(
                    sorted(
                        stations.items(),
                        key=lambda item: _title_sort_key(item[1].title),
                    )
                )
                brands[brand_id] = Brand(title=brand_title, stations=sorted_stations)

    return dict(sorted(brands.items(), key=lambda item: _title_sort_key(item[1].title)))


if __name__ == "__main__":
    brands = get_data()

    base_dir = os.path.dirname(os.path.abspath(__file__))
    output_dir = os.path.join(base_dir, "resources", "lib")
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, "data.py")

    content = "\n".join(
        (
            "# SPDX-FileCopyrightText: 2026-present Kaspar Winckler",
            "# SPDX-License-Identifier: GPL-3.0-or-later",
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

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(content)

    print(f"Updated {output_path}")
