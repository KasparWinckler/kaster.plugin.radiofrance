# SPDX-FileCopyrightText: 2026-present Kaspar Winckler
# SPDX-License-Identifier: GPL-3.0-or-later

import os
import time
from urllib.parse import parse_qs, urlsplit

import kaster
import ua_generator
import xbmc
import xbmcgui

from resources.lib import live
from resources.lib.data import BRANDS

ICONS_DIR = os.path.join(kaster.get_info("path"), "resources", "images")
FANART = os.path.join(ICONS_DIR, "fanart.jpg")

RADIOS = {
    radio_id: station
    for brand in BRANDS.values()
    for radio_id, station in brand.stations.items()
}

STREAM_TO_STATION = {
    station.stream_url: station for station in RADIOS.values() if station.stream_url
}


class RadioFranceService(xbmc.Monitor):
    def __init__(self):
        super().__init__()
        self.player = xbmc.Player()
        self.remote_hash = live.DEFAULT_REMOTE_HASH
        self.active_brand = None
        self.last_signature = None
        self.consecutive_failures = 0
        self.session = kaster.http_cache(
            name="live_meta",
            expire_after=10,
            cache_control=False,
        )
        self.session.headers.update({"User-Agent": ua_generator.generate().text})

    def _reset_state(self):
        self.active_brand = None
        self.last_signature = None
        self.consecutive_failures = 0

    def _match_station(self, playing_file):
        parsed = urlsplit(playing_file)
        if parsed.scheme == "plugin" and parsed.netloc == "kaster.plugin.radiofrance":
            radio_id = parse_qs(parsed.query).get("radio_id", [None])[0]
            return RADIOS.get(radio_id)

        for stream_url, station in STREAM_TO_STATION.items():
            if stream_url in playing_file:
                return station
        return None

    def _update_now_playing(self, station, playing_file):
        try:
            meta, self.remote_hash = live.get_metadata(
                station.brand_name,
                session=self.session,
                remote_hash=self.remote_hash,
            )
        except live.UnsupportedStationError:
            return float("inf")
        except Exception as e:
            if self.consecutive_failures == 0:
                kaster.log(
                    f"Live metadata unavailable for {station.brand_name}: {e}",
                    kaster.LOG_WARNING,
                )
            self.consecutive_failures += 1
            return min(
                live.MAX_DELAY_SECONDS,
                15 * (2 ** min(self.consecutive_failures - 1, 5)),
            )

        self.consecutive_failures = 0

        signature = (
            station.brand_name,
            meta.first_line,
            meta.second_line,
            meta.cover_url,
            meta.is_song,
            meta.album,
            meta.year,
        )

        if signature != self.last_signature and (meta.first_line or meta.second_line):
            self.last_signature = signature
            if not self.player.isPlayingAudio():
                return meta.delay_seconds

            title = meta.first_line or meta.second_line
            fallback_logo = os.path.join(ICONS_DIR, f"{station.brand_id}.png")
            art_url = meta.cover_url or fallback_logo

            playing_item = self.player.getPlayingItem()
            item_path = (
                playing_item.getPath()
                if (playing_item and playing_item.getPath())
                else playing_file
            )

            li = xbmcgui.ListItem(label=title, offscreen=True)
            li.setLabel(title)
            li.setPath(item_path)

            music_tag = li.getMusicInfoTag()
            music_tag.setMediaType("song")
            music_tag.setTitle(title)
            if meta.first_line and meta.second_line:
                music_tag.setArtist(meta.second_line)
            music_tag.setAlbum(
                (meta.album or station.title)
                if meta.is_song
                else (meta.first_line or station.title)
            )
            if meta.is_song and meta.album and meta.year:
                music_tag.setYear(meta.year)

            video_tag = li.getVideoInfoTag()
            video_tag.setTitle(title)

            li.setArt({"thumb": art_url, "icon": art_url, "fanart": FANART})
            self.player.updateInfoTag(li)

        return meta.delay_seconds

    def run(self):
        next_poll = 0.0
        try:
            while not self.abortRequested():
                now = time.monotonic()
                if self.player.isPlaying():
                    playing_file = self.player.getPlayingFile()
                    station = self._match_station(playing_file)
                    if station is not None:
                        if self.active_brand != station.brand_name:
                            self._reset_state()
                            self.active_brand = station.brand_name
                            next_poll = 0.0

                        if now >= next_poll:
                            delay = self._update_now_playing(station, playing_file)
                            next_poll = time.monotonic() + delay
                    else:
                        self._reset_state()
                        next_poll = 0.0
                else:
                    self._reset_state()
                    next_poll = 0.0

                if self.waitForAbort(5):
                    break
        finally:
            self.session.close()


def run():
    RadioFranceService().run()
