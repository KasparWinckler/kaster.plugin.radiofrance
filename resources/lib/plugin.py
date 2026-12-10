# SPDX-FileCopyrightText: 2026-present Kaspar Winckler
# SPDX-License-Identifier: GPL-3.0-or-later

import os

import kaster
from resources.lib.data import BRANDS

ICONS_DIR = os.path.join(kaster.get_info("path"), "resources", "images")
FANART = os.path.join(ICONS_DIR, "fanart.jpg")

RADIOS = {
    radio_id: station
    for brand in BRANDS.values()
    for radio_id, station in brand.stations.items()
}


def item(title, brand_id):
    icon = os.path.join(ICONS_DIR, f"{brand_id}.png")
    return kaster.ListItem(
        label=title,
        art={"icon": icon, "thumb": icon, "fanart": FANART},
        videoinfotag={"title": title},
    )


@kaster.folder
def root(folder):
    folder.content = "videos"
    folder.cache = True
    for brand_id, brand in BRANDS.items():
        if len(brand.stations) == 1:
            radio_id, _ = next(iter(brand.stations.items()))
            folder.add_link(item(brand.title, brand_id), play, radio_id=radio_id)
        else:
            folder.add_link(
                item(brand.title, brand_id),
                brand_radios,
                brand_id=brand_id,
            )
    folder.add_link(item("Radio France", "radiofrance"), all_radios)
    return folder


@kaster.folder
def all_radios(folder):
    folder.content = "videos"
    folder.cache = True
    for brand_id, brand in BRANDS.items():
        for radio_id, station in brand.stations.items():
            folder.add_link(item(station.title, brand_id), play, radio_id=radio_id)
    return folder


@kaster.folder
def brand_radios(folder, brand_id=""):
    brand = BRANDS.get(brand_id)
    if brand is None:
        raise ValueError("Cette station n'existe pas.")

    folder.content = "videos"
    folder.cache = True
    for radio_id, station in brand.stations.items():
        folder.add_link(item(station.title, brand_id), play, radio_id=radio_id)
    return folder


@kaster.playable
def play(radio_id=""):
    station = RADIOS.get(radio_id)
    if station is None:
        raise ValueError("Cette station n'est pas disponible.")

    return item(station.title, station.brand_id).hls(station.stream_url)


def run():
    kaster.run(root)
