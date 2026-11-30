# SPDX-FileCopyrightText: 2026-present Kaspar Winckler
# SPDX-License-Identifier: GPL-3.0-or-later

import os

import kaster

from .data import BRANDS

ICONS_DIR = os.path.join(kaster.get_info("path"), "resources", "images")

RADIOS = {
    radio_id: (brand_id, title, stream_url)
    for brand_id, (_, stations) in BRANDS.items()
    for radio_id, (title, stream_url) in stations.items()
}


def item(title, icon_id):
    logo = os.path.join(ICONS_DIR, f"{icon_id}.png")
    return {
        "label": title,
        "art": {"icon": logo, "thumb": logo},
        "videoinfotag": {"title": title},
    }


def add_radio(folder, radio_id):
    brand_id, title, _ = RADIOS[radio_id]
    folder.add_link(item(title, brand_id), play, radio_id=radio_id)


@kaster.folder
def brands(folder):
    folder.cache = True
    folder.content = "videos"

    for brand_id, (brand_title, stations) in BRANDS.items():
        if len(stations) == 1:
            add_radio(folder, next(iter(stations)))
        else:
            folder.add_link(item(brand_title, brand_id), radios, brand_id=brand_id)

    folder.add_link(item("Radio France", "radiofrance"), radiofrance)


@kaster.folder
def radios(folder, brand_id=""):
    brand = BRANDS.get(brand_id)
    if brand is None:
        raise ValueError("Cette marque n'est plus disponible.")

    title, stations = brand
    folder.cache = True
    folder.category = title
    folder.content = "videos"

    for radio_id in stations:
        add_radio(folder, radio_id)


@kaster.folder
def radiofrance(folder):
    folder.cache = True
    folder.category = "Radio France"
    folder.content = "videos"

    for radio_id in RADIOS:
        add_radio(folder, radio_id)


@kaster.playable
def play(radio_id=""):
    radio = RADIOS.get(radio_id)
    if radio is None:
        raise ValueError("Cette station n'est pas disponible.")

    brand_id, title, stream_url = radio

    kaster.check_inputstream("hls")

    return {
        **item(title, brand_id),
        "path": stream_url,
        "mimetype": "application/vnd.apple.mpegurl",
        "contentlookup": False,
        "properties": {
            "inputstream": "inputstream.adaptive",
        },
    }


def run():
    kaster.run(brands)


if __name__ == "__main__":
    run()
