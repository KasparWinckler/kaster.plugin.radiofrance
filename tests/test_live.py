# SPDX-FileCopyrightText: 2026-present Kaspar Winckler
# SPDX-License-Identifier: GPL-3.0-or-later

import base64
import datetime
import json
import os
import unittest
from unittest.mock import MagicMock

import kaster
import requests
import ua_generator

from resources.lib import live
from resources.lib.data import BRANDS

SAMPLE_DEVALUE_PAYLOAD = {
    "type": "data",
    "data": json.dumps(
        [
            {"_": 1},
            {"now": 2, "delayToRefresh": 6},
            {
                "firstLine": 3,
                "secondLine": 4,
                "cover": 5,
                "song": 8,
            },
            "Viv li (feat. Olivya)",
            "Ireke",
            {"id": 7},
            15000,
            "0d58a8dc-6ff7-4077-af6f-b2f2b7cf2af2",
            {"year": 9, "release": 10},
            2026,
            {"title": 11},
            "The island",
        ]
    ),
}


class TestLive(unittest.TestCase):
    def test_build_live_request(self):
        url, params = live.build_live_request(
            "fip",
            remote_hash="abc123",
            today=datetime.date(2026, 12, 10),
        )
        self.assertEqual(
            url,
            live.BASE_URL + "/_app/remote/abc123/getLive",
        )
        decoded = json.loads(
            base64.urlsafe_b64decode(params["payload"]).decode("utf-8")
        )
        self.assertEqual(
            decoded,
            [
                ["__skrao", 1],
                {"brandName": 2, "version": 3},
                "fip",
                "2026-12-10",
            ],
        )

    def test_decode_devalue_full(self):
        meta = live.decode_devalue(SAMPLE_DEVALUE_PAYLOAD)
        self.assertEqual(meta.first_line, "Viv li (feat. Olivya)")
        self.assertEqual(meta.second_line, "Ireke")
        self.assertEqual(
            meta.cover_url,
            live.IMAGE_CDN + "/0d58a8dc-6ff7-4077-af6f-b2f2b7cf2af2/600x600",
        )
        self.assertEqual(meta.delay_seconds, 15)
        self.assertEqual(meta.album, "The island")
        self.assertEqual(meta.year, 2026)
        self.assertTrue(meta.is_song)

    def test_decode_devalue_program_without_song(self):
        payload = {
            "type": "data",
            "data": json.dumps(
                [
                    {"_": 1},
                    {"now": 2, "delayToRefresh": 26},
                    {
                        "firstLine": 3,
                        "secondLine": 4,
                        "cover": None,
                        "song": 5,
                    },
                    "Le 12/15",
                    "Le 12/15 du vendredi 11 décembre 2026",
                    None,
                    10000,
                ]
            ),
        }

        meta = live.decode_devalue(payload)

        self.assertFalse(meta.is_song)
        self.assertEqual(meta.first_line, "Le 12/15")
        self.assertEqual(meta.second_line, "Le 12/15 du vendredi 11 décembre 2026")
        self.assertEqual(meta.album, "")
        self.assertEqual(meta.year, 0)
        self.assertEqual(meta.delay_seconds, 10)

    def test_decode_devalue_clamps_delay_and_handles_missing_cover(self):
        payload = {
            "type": "data",
            "data": json.dumps(
                [
                    {"_": 1},
                    {"now": 2, "delayToRefresh": 5},
                    {"firstLine": 3, "secondLine": 4, "cover": None},
                    "Le journal de 8h",
                    "",
                    1000,
                ]
            ),
        }
        meta = live.decode_devalue(payload)
        self.assertEqual(meta.first_line, "Le journal de 8h")
        self.assertEqual(meta.second_line, "")
        self.assertIsNone(meta.cover_url)
        self.assertEqual(meta.delay_seconds, live.MIN_DELAY_SECONDS)
        self.assertEqual(meta.album, "")
        self.assertEqual(meta.year, 0)

    def test_decode_devalue_rejects_unsupported_and_malformed_payloads(self):
        with self.assertRaises(live.UnsupportedStationError):
            live.decode_devalue(
                {"type": "error", "error": {"message": "Bad Request"}, "status": 400}
            )

        for bad_payload in (
            "not-a-dict",
            {"type": "error", "status": 500},
            {"type": "data", "data": "{not-valid-json"},
            {"type": "data", "data": json.dumps([])},
            {"type": "data", "data": json.dumps([{"_": 99}])},
        ):
            with self.subTest(bad_payload=bad_payload):
                with self.assertRaises(live.LiveSchemaError):
                    live.decode_devalue(bad_payload)

    def test_get_metadata_raises_unsupported_on_http_400(self):
        session = MagicMock()
        bad_request = MagicMock()
        bad_request.status_code = 400
        session.get.return_value = bad_request

        with self.assertRaises(live.UnsupportedStationError):
            live.get_metadata("francemusique_la_bo", session=session)

    def test_get_metadata_recovers_remote_hash_on_404(self):
        session = MagicMock()

        not_found = MagicMock()
        not_found.status_code = 404

        homepage = MagicMock()
        homepage.status_code = 200
        homepage.text = '<script>fetch("/_app/remote/newhash99/getLive")</script>'

        ok_response = MagicMock()
        ok_response.status_code = 200
        ok_response.json.return_value = SAMPLE_DEVALUE_PAYLOAD

        session.get.side_effect = [not_found, homepage, ok_response]

        meta, updated_hash = live.get_metadata(
            "fip", session=session, remote_hash="stalehash"
        )
        self.assertEqual(updated_hash, "newhash99")
        self.assertEqual(meta.first_line, "Viv li (feat. Olivya)")
        self.assertEqual(session.get.call_count, 3)

    @unittest.skipUnless(
        os.environ.get("LIVE_INTEGRATION") == "1",
        "Set LIVE_INTEGRATION=1 to run live network tests against Radio France",
    )
    def test_all_stations_live(self):
        remote_hash = live.DEFAULT_REMOTE_HASH
        with requests.Session() as session:
            session.headers.update({"User-Agent": ua_generator.generate().text})
            for brand in BRANDS.values():
                for radio_id, station in brand.stations.items():
                    with self.subTest(radio_id=radio_id, brand_name=station.brand_name):
                        try:
                            meta, remote_hash = live.get_metadata(
                                station.brand_name,
                                session=session,
                                remote_hash=remote_hash,
                            )
                        except live.UnsupportedStationError:
                            continue
                        self.assertIsInstance(meta, live.LiveMetadata)
                        self.assertGreaterEqual(
                            meta.delay_seconds, live.MIN_DELAY_SECONDS
                        )
                        self.assertLessEqual(meta.delay_seconds, live.MAX_DELAY_SECONDS)


if __name__ == "__main__":
    unittest.main()
