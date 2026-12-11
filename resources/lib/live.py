# SPDX-FileCopyrightText: 2026-present Kaspar Winckler
# SPDX-License-Identifier: GPL-3.0-or-later

import base64
from dataclasses import dataclass
import datetime
import json
import re

import kaster
import requests
import ua_generator

BASE_URL = "https://radiofrance.fr"
REMOTE_PATH = "/_app/remote"
IMAGE_CDN = f"{BASE_URL}/pikapi/images"

DEFAULT_REMOTE_HASH = "di23tz"

MIN_DELAY_SECONDS = 5
MAX_DELAY_SECONDS = 300
DEFAULT_DELAY_SECONDS = 30


class UnsupportedStationError(ValueError):
    """Raised when a station has no live metadata feed on getLive."""


class LiveSchemaError(ValueError):
    """Raised when Radio France's SvelteKit payload format is unrecognized."""


@dataclass(frozen=True, slots=True)
class LiveMetadata:
    first_line: str
    second_line: str
    cover_url: str | None
    delay_seconds: int
    album: str = ""
    year: int = 0
    is_song: bool = True


def discover_remote_hash(session):
    response = session.get(BASE_URL, timeout=5)
    response.raise_for_status()
    match = re.search(rf"{re.escape(REMOTE_PATH)}/([a-z0-9]+)/getLive", response.text)
    if not match:
        raise LiveSchemaError("Could not discover Radio France getLive remote hash.")
    return match.group(1)


def build_live_request(brand_name, remote_hash=DEFAULT_REMOTE_HASH, today=None):
    version_date = (today or datetime.date.today()).isoformat()
    raw = json.dumps(
        [["__skrao", 1], {"brandName": 2, "version": 3}, brand_name, version_date],
        separators=(",", ":"),
    )
    payload = base64.urlsafe_b64encode(raw.encode("utf-8")).decode("ascii")
    url = f"{BASE_URL}{REMOTE_PATH}/{remote_hash}/getLive"
    return url, {"payload": payload}


def decode_devalue(outer):
    if not isinstance(outer, dict):
        raise LiveSchemaError(f"Unexpected live envelope type: {type(outer).__name__}")

    if outer.get("type") == "error":
        status = (outer.get("error") or {}).get("status") or outer.get("status")
        if status == 400:
            raise UnsupportedStationError("Station unsupported by getLive")
        raise LiveSchemaError(f"Live endpoint returned error payload: {outer}")

    if "data" not in outer or not isinstance(outer["data"], str):
        raise LiveSchemaError(f"Missing devalue data field: {outer}")

    try:
        pool = json.loads(outer["data"])
    except json.JSONDecodeError as e:
        raise LiveSchemaError("Invalid JSON inside devalue data field") from e

    if not isinstance(pool, list) or not pool:
        raise LiveSchemaError("Empty or non-list devalue pool")

    def resolve(val, depth=0):
        if depth > 6:
            return val
        if isinstance(val, dict):
            return {
                k: resolve(pool[v], depth + 1)
                if isinstance(v, int) and 0 <= v < len(pool)
                else v
                for k, v in val.items()
            }
        if isinstance(val, list):
            return [
                resolve(pool[i], depth + 1)
                if isinstance(i, int) and 0 <= i < len(pool)
                else i
                for i in val
            ]
        return val

    try:
        header = pool[0]
        root_idx = header["_"] if isinstance(header, dict) else 0
        root = resolve(pool[root_idx])
    except (IndexError, KeyError, TypeError) as e:
        raise LiveSchemaError("Could not resolve root object from devalue pool") from e

    if not isinstance(root, dict):
        raise LiveSchemaError(f"Resolved root is not a dict: {type(root).__name__}")

    now = root.get("now") if isinstance(root.get("now"), dict) else {}
    raw_delay = root.get("delayToRefresh")
    delay_ms = (
        raw_delay
        if isinstance(raw_delay, (int, float)) and raw_delay > 0
        else (DEFAULT_DELAY_SECONDS * 1000)
    )

    first_line = now.get("firstLine") if isinstance(now.get("firstLine"), str) else ""
    second_line = (
        now.get("secondLine") if isinstance(now.get("secondLine"), str) else ""
    )
    cover = now.get("cover")
    cover_id = cover.get("id") if isinstance(cover, dict) else None
    if not isinstance(cover_id, str) or not cover_id:
        cover_id = None

    raw_song = now.get("song")
    is_song = isinstance(raw_song, dict)
    song = raw_song if is_song else {}
    release = song.get("release") if isinstance(song.get("release"), dict) else {}
    album = release.get("title") if isinstance(release.get("title"), str) else ""
    raw_year = song.get("year")
    year = raw_year if isinstance(raw_year, int) and raw_year > 0 else 0

    delay_seconds = max(
        MIN_DELAY_SECONDS,
        min(MAX_DELAY_SECONDS, int(delay_ms / 1000)),
    )

    return LiveMetadata(
        first_line=first_line,
        second_line=second_line,
        cover_url=f"{IMAGE_CDN}/{cover_id}/600x600" if cover_id else None,
        delay_seconds=delay_seconds,
        album=album,
        year=year,
        is_song=is_song,
    )


def get_metadata(brand_name, session=None, remote_hash=DEFAULT_REMOTE_HASH):
    own_session = session is None
    if own_session:
        session = requests.Session()
        session.headers.update({"User-Agent": ua_generator.generate().text})

    try:
        url, params = build_live_request(brand_name, remote_hash)
        response = session.get(url, params=params, timeout=5)
        if response.status_code == 404:
            remote_hash = discover_remote_hash(session)
            url, params = build_live_request(brand_name, remote_hash)
            response = session.get(url, params=params, timeout=5)
        if response.status_code == 400:
            raise UnsupportedStationError(
                f"Station {brand_name!r} returned HTTP 400 on getLive"
            )
        response.raise_for_status()
        try:
            payload = response.json()
        except ValueError as e:
            raise LiveSchemaError("Non-JSON response from getLive") from e
        return decode_devalue(payload), remote_hash
    finally:
        if own_session:
            session.close()
