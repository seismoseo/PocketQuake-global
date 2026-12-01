#!/bin/bash
# The November 2026 Manhattan Beach sequence (offshore Los Angeles), a second example beside the Pinnacles benchmark:
# the USGS ComCat events within 10 km of the Mw 5.01 mainshock of 28 Nov 2026 (ci41581136), from 30 days before it.
# Snapshot A (85 events, to 5.6 h after it, exported 28 Nov 23:15 UTC) is run first; snapshot B (116 events, to 14.3 h,
# exported 29 Nov 08:14 UTC) and snapshot C (164 events, to 2.0 days, exported 1 Dec 00:48 UTC) are added with --augment.
# SCEDC picks, stations and waveforms; SCSN's routine velocity model (Hadley-Kanamori, Vp/Vs 1.73, no station delays).
# A thrust under the sea, with every station on the land side.
#
#   ./examples/manhattanbeach2026.sh                   dry run: catalog, SCSN picks, station set, then the plan
#   CORES=2 ./examples/manhattanbeach2026.sh apply     + download waveforms and run the whole pipeline (the
#                                                      reference run used 2 cross-correlation workers)
#   ./examples/manhattanbeach2026.sh augment           then, dry run of the augmentation to snapshot B (the same
#                                                      search 9 h later, 116 events): lists the 31 new events
#   CORES=2 ./examples/manhattanbeach2026.sh augment apply     adds them (--augment)
#   ./examples/manhattanbeach2026.sh augment c         then, dry run of the augmentation to snapshot C (2.0 days,
#                                                      164 events): lists the 49 new events
#   CORES=6 ./examples/manhattanbeach2026.sh augment c apply   adds them; the reference run is A, then B, then C
#
# Then: python examples/manhattanbeach2026/check.py and figure.py (examples/manhattanbeach2026/README.md).
# The cluster name ends in "a": it was created for snapshot A; the augmentation keeps it.
# On a GPU shared with other jobs, limit its memory, e.g.  XCORR_VRAM_FRACTION=0.08 XCORR_VRAM_CAP=0.12
set -euo pipefail

NAME=manhattanbeach2026a          # cluster name
REGION=ManhattanBeach2026A        # display name / source folder prefix
DATA=examples/manhattanbeach2026
CATALOG=$DATA/comcat_sequence.csv          # snapshot A, the first run
CATALOG_B=$DATA/comcat_sequence_b.csv      # snapshot B, added with --augment
CATALOG_C=$DATA/comcat_sequence_c.csv      # snapshot C, added with --augment after B
VELMODEL=$DATA/scsn_hk.csv              # SCSN's routine 1-D model, Hadley-Kanamori (Hutton et al. 2010, Table 5)
VPVS=1.73
RADIUS_KM=60                      # stations SCSN picked, within this distance of the catalog centroid
MIN_SPS=100                       # three-component sensors at this sampling rate or more
ONSET_MAG=2.0                     # pairs with an event of M >= 2 are cross-correlated on the onset only
CORES=${CORES:-2}                 # cross-correlation and bootstrap worker cap (memory on a shared machine)

cd "$(dirname "$0")/.."
WORK=work/$NAME
ARGS=(--name "$NAME" --region "$REGION" --work "$WORK" --catalog-csv "$CATALOG" --data-service SCEDC
      --radius-km "$RADIUS_KM" --min-sps "$MIN_SPS" --velmodel "$VELMODEL" --vpvs "$VPVS"
      --onset-mag "$ONSET_MAG" --cores "$CORES")

if [ "${1:-}" = "augment" ]; then                # the same options, the newer catalog, --augment
    shift
    NEWER=$CATALOG_B                              # augment [apply]: snapshot B; augment c [apply]: snapshot C
    if [ "${1:-}" = "c" ]; then NEWER=$CATALOG_C; shift; elif [ "${1:-}" = "b" ]; then shift; fi
    ARGS=("${ARGS[@]/$CATALOG/$NEWER}")
    if [ "${1:-}" = "apply" ]; then python -m pqglobal.run "${ARGS[@]}" --augment --apply
    else python -m pqglobal.run "${ARGS[@]}" --augment; fi
elif [ "${1:-}" = "apply" ]; then
    python -m pqglobal.run "${ARGS[@]}" --apply
else
    python -m pqglobal.run "${ARGS[@]}" --stop-after stations
    python -m pqglobal.run "${ARGS[@]}"           # prints the cluster settings; nothing is downloaded
    echo "dry run done: inspect $WORK/station_table/sensors.csv, then rerun with 'apply'"
fi
