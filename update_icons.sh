#!/usr/bin/env bash
# SPDX-FileCopyrightText: 2026-present Kaspar Winckler
# SPDX-License-Identifier: GPL-3.0-or-later

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
OUT_DIR="${SCRIPT_DIR}/resources/images"
mkdir -p "${OUT_DIR}"

if ! command -v rsvg-convert >/dev/null 2>&1; then
    echo "Error: rsvg-convert (librsvg) is required." >&2
    exit 1
fi

# Fetch Radio France homepage to discover current hashed SVG asset URLs
HTML="$(curl -fsSL "https://radiofrance.fr")"

# Map: "brand_id|asset_prefix"
BRANDS=(
    "fip|fip"
    "franceculture|franceculture"
    "franceinfo|franceinfo"
    "franceinter|franceinter"
    "francemusique|francemusique"
    "francebleu|ici"
    "monpetitfranceinter|monpetitfranceinter"
    "mouv|mouv"
)

# 1. Fetch Radio France PNG icon (also discovered dynamically from HTML)
rf_path="$(grep -oE '/_app/immutable/assets/radiofrance-seosquare\.[^"]+\.png' <<< "${HTML}" | head -n1)"
echo "Processing radiofrance <- https://radiofrance.fr${rf_path}"
curl -fsSL "https://radiofrance.fr${rf_path}" -o "${OUT_DIR}/radiofrance.png"

# 2. Fetch and convert each brand's current SVG logo
for entry in "${BRANDS[@]}"; do
    brand_id="${entry%%|*}"
    prefix="${entry#*|}"
    out_file="${OUT_DIR}/${brand_id}.png"

    svg_path="$(grep -oE "/_app/immutable/assets/${prefix}\.[^\"/]+\.svg" <<< "${HTML}" | head -n1)"
    if [[ -z "${svg_path}" ]]; then
        echo "Warning: could not find SVG asset for ${brand_id} (${prefix})" >&2
        continue
    fi

    url="https://radiofrance.fr${svg_path}"
    echo "Processing ${brand_id} <- ${url}"
    curl -fsSL "${url}" | rsvg-convert -w 512 -h 512 -a -o "${out_file}"
done

echo "Done. Icons saved to ${OUT_DIR}"
