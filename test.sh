#!/usr/bin/env bash
# SPDX-FileCopyrightText: 2026-present Kaspar Winckler
# SPDX-License-Identifier: GPL-3.0-or-later

LIVE_INTEGRATION=1 PYTHONPATH="../kaster.framework/lib:$PYTHONPATH" python3 -m unittest discover -s tests
