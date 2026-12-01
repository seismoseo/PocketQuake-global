#!/bin/bash
# The June 2026 Redwood Valley sequence (Mendocino County, northern California): the 381 USGS ComCat events within
# 10 km of the Mw 5.59 mainshock of 24 Jun 2026 (nc75382936), from 30 days before it to 25 Nov 2026, exported
# 30 Nov 2026. NCEDC picks, stations and waveforms; NCSN's own velocity model for this region, the single Maacama
# model 'maa' with its station delays and its S relation (S = 1.716 P + 0.557 s).
#
#   ./examples/redwoodvalley2026.sh                   dry run: catalog, NCSN picks, station set, then the plan
#   CORES=2 ./examples/redwoodvalley2026.sh apply     + download waveforms and run the whole pipeline (the
#                                                     reference run used 2 workers)
#
# See examples/redwoodvalley2026/README.md (results, and the event without a magnitude that stops SKHASH).
# On a GPU shared with other jobs, limit its memory, e.g.  XCORR_VRAM_FRACTION=0.08 XCORR_VRAM_CAP=0.12
set -euo pipefail

NAME=redwoodvalley2026            # cluster name
REGION=RedwoodValley2026          # display name / source folder prefix
DATA=examples/redwoodvalley2026
CATALOG=$DATA/comcat_sequence.csv
RADIUS_KM=60                      # stations the network picked, within this distance of the catalog centroid
MIN_SPS=100                       # three-component sensors at this sampling rate or more
VELMODEL=ncsn:maa                 # NCSN's Maacama fault region model: one model, no alternate
ONSET_MAG=2.0                     # pairs with an event of M >= 2 are cross-correlated on the onset only
CORES=${CORES:-2}                 # cross-correlation and bootstrap worker cap (memory on a shared machine)
NCSN_URL=https://ncedc.org/pub/catalogs/ncsn/hypoinverse/hypoinv-standalone-20230210.zip
NCSN_SHA256=863215028a53bd9dc2a285498890e8a6cdee187f8937d9e8d94def63a3271234

cd "$(dirname "$0")/.."
WORK=work/$NAME
NCSN=work/ncsn_hypoinverse
if [ ! -f "$NCSN/multmod5a.hyp" ]; then
    mkdir -p "$NCSN"
    curl -fsSL -o "$NCSN/hypoinv-standalone.zip" "$NCSN_URL"
    if command -v sha256sum > /dev/null; then sum=$(sha256sum "$NCSN/hypoinv-standalone.zip")
    else sum=$(shasum -a 256 "$NCSN/hypoinv-standalone.zip"); fi
    [ "${sum%% *}" = "$NCSN_SHA256" ] || { echo "NCSN package checksum mismatch: $NCSN_URL"; exit 1; }
    unzip -q -o "$NCSN/hypoinv-standalone.zip" -d "$NCSN"
fi
ARGS=(--name "$NAME" --region "$REGION" --work "$WORK" --catalog-csv "$CATALOG"
      --radius-km "$RADIUS_KM" --min-sps "$MIN_SPS" --cores "$CORES"
      --velmodel "$VELMODEL" --ncsn-multmod "$NCSN/multmod5a.hyp" --onset-mag "$ONSET_MAG")

if [ "${1:-}" = "apply" ]; then
    python -m pqglobal.run "${ARGS[@]}" --apply
else
    python -m pqglobal.run "${ARGS[@]}" --stop-after stations
    python -m pqglobal.run "${ARGS[@]}"           # prints the cluster settings; nothing is downloaded
    echo "dry run done: inspect $WORK/station_table/sensors.csv, then rerun with 'apply'"
fi
