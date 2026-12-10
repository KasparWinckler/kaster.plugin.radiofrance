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


@dataclass(frozen=True, slots=True)
class LiveMetadata:
    first_line: str
    second_line: str
    cover_url: str | None
    delay_seconds: int


def discover_remote_hash(session):
    response = session.get(BASE_URL, timeout=5)
    response.raise_for_status()
    match = re.search(rf"{re.escape(REMOTE_PATH)}/([a-z0-9]+)/getLive", response.text)
    if not match:
        raise RuntimeError("Could not discover Radio France getLive remote hash.")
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
    if "data" not in outer:
        raise ValueError(f"Unexpected live payload: {outer}")

    pool = json.loads(outer["data"])

    def resolve(val, depth=0):
        if depth > 6:
            return val
        if isinstance(val, dict):
            return {
                k: resolve(pool[v], depth + 1) if isinstance(v, int) else v
                for k, v in val.items()
            }
        if isinstance(val, list):
            return [
                resolve(pool[i], depth + 1) if isinstance(i, int) else i for i in val
            ]
        return val

    root = resolve(pool[pool[0]["_"]])
    now = root.get("now") or {}
    delay_ms = root.get("delayToRefresh") or (DEFAULT_DELAY_SECONDS * 1000)

    first_line = now.get("firstLine") or ""
    second_line = now.get("secondLine") or ""
    cover = now.get("cover") or {}
    cover_id = cover.get("id") if isinstance(cover, dict) else None

    delay_seconds = max(
        MIN_DELAY_SECONDS,
        min(MAX_DELAY_SECONDS, int(delay_ms / 1000)),
    )

    return LiveMetadata(
        first_line=first_line,
        second_line=second_line,
        cover_url=f"{IMAGE_CDN}/{cover_id}/600x600" if cover_id else None,
        delay_seconds=delay_seconds,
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
        response.raise_for_status()
        return decode_devalue(response.json()), remote_hash
    finally:
        if own_session:
            session.close()
