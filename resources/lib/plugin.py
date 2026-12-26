# SPDX-FileCopyrightText: 2026-present Kaspar Winckler
# SPDX-License-Identifier: GPL-3.0-or-later

import os

import kaster
from resources.lib.data import BRANDS, RADIOS, stream_url

ICONS_DIR = os.path.join(kaster.get_info("path"), "resources", "images")
FANART = kaster.get_info("fanart")


def item(title, brand_id):
    icon = os.path.join(ICONS_DIR, f"{brand_id}.png")
    return kaster.ListItem(
        label=title,
        art={
            "icon": icon,
            "thumb": icon,
            "fanart": FANART,
        },
        videoinfotag={
            "mediatype": "video",
            "title": title,
            "plot": title,
        },
    )


@kaster.folder
def root(folder):
    folder.content = "videos"
    folder.cache = True
    for brand_id, brand in BRANDS.items():
        if len(brand.stations) == 1:
            radio_id = next(iter(brand.stations))
            folder.add_link(item(brand.title, brand_id), play, radio_id=radio_id)
        else:
            folder.add_link(
                item(brand.title, brand_id),
                brand_radios,
                brand_id=brand_id,
            )
    folder.add_link(kaster.addon_item("Radio France"), all_radios)


@kaster.folder
def all_radios(folder):
    folder.content = "videos"
    folder.category = "Radio France"
    folder.cache = True
    for brand_id, brand in BRANDS.items():
        for radio_id, station in brand.stations.items():
            folder.add_link(item(station.title, brand_id), play, radio_id=radio_id)


@kaster.folder
def brand_radios(folder, brand_id=""):
    brand = BRANDS.get(brand_id)
    if brand is None:
        raise ValueError("Cette station n'existe pas.")

    folder.content = "videos"
    folder.category = brand.title
    folder.cache = True
    for radio_id, station in brand.stations.items():
        folder.add_link(item(station.title, brand_id), play, radio_id=radio_id)


@kaster.playable
def play(radio_id=""):
    radio = RADIOS.get(radio_id)
    if radio is None:
        raise ValueError("Cette station n'est pas disponible.")
    brand_id, station = radio

    return item(station.title, brand_id).hls(stream_url(radio_id))


def run():
    kaster.run(root)
