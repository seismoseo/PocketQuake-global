#!/bin/bash
# The Ocotillo sequence of November-December 2026 (southern California), 26 km north-west of Ocotillo: three bursts
# of small events, each starting with an ML 3.6-3.8 earthquake (ML 3.61 on 26 Nov, ML 3.64 on 1 Dec, ML 3.77 on 3 Dec
# 2026). The USGS ComCat events within 10 km of the ML 3.64 (ci41584152), from 30 days before it.
# Snapshot A (26 events, to 2 Dec 10:51 UTC, exported 2 Dec 10:54 UTC) is run first; snapshot B (49 events, to 3 Dec
# 23:25 UTC, exported 3 Dec 23:26 UTC) is added with --augment.
# SCEDC picks, stations and waveforms; SCSN's routine velocity model (Hadley-Kanamori, Vp/Vs 1.73, no station delays),
# as for Manhattan Beach.
#
#   ./examples/ocotillo2026.sh                   dry run: catalog, SCSN picks, station set, then the plan
#   CORES=2 ./examples/ocotillo2026.sh apply     + download waveforms and run the whole pipeline (the reference run
#                                                used 6 cross-correlation workers)
#   ./examples/ocotillo2026.sh augment           then, dry run of the augmentation to snapshot B: lists the 23 new
#                                                events
#   CORES=4 ./examples/ocotillo2026.sh augment apply     adds them; the reference run is A, then B
#
# Then: python examples/ocotillo2026/check.py and figure.py (examples/ocotillo2026/README.md).
# The cluster name ends in "a", as for Manhattan Beach: it was created for snapshot A; the augmentation keeps it.
# On a GPU shared with other jobs, limit its memory, e.g.  XCORR_VRAM_FRACTION=0.08 XCORR_VRAM_CAP=0.12
set -euo pipefail

NAME=ocotillo2026a                # cluster name
REGION=Ocotillo2026A              # display name / source folder prefix
DATA=examples/ocotillo2026
CATALOG=$DATA/comcat_sequence.csv          # snapshot A, the first run
CATALOG_B=$DATA/comcat_sequence_b.csv      # snapshot B, added with --augment
VELMODEL=$DATA/scsn_hk.csv        # SCSN's routine 1-D model, Hadley-Kanamori (Hutton et al. 2010, Table 5)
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
    if [ "${1:-}" = "b" ]; then shift; fi
    ARGS=("${ARGS[@]/$CATALOG/$CATALOG_B}")
    if [ "${1:-}" = "apply" ]; then python -m pqglobal.run "${ARGS[@]}" --augment --apply
    else python -m pqglobal.run "${ARGS[@]}" --augment; fi
elif [ "${1:-}" = "apply" ]; then
    python -m pqglobal.run "${ARGS[@]}" --apply
else
    python -m pqglobal.run "${ARGS[@]}" --stop-after stations
    python -m pqglobal.run "${ARGS[@]}"           # prints the cluster settings; nothing is downloaded
    echo "dry run done: inspect $WORK/station_table/sensors.csv, then rerun with 'apply'"
fi
