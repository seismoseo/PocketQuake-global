#!/bin/bash
# The autumn 2026 swarm near Les Diablerets (western Swiss Alps): the 47 earthquakes of the Swiss Seismological
# Service (SED) within 3 km of the swarm's centroid from 1 September 2026, the largest an MLhc 3.54 on 22 October 2026,
# exported 1 December 2026 from SED's own event service (FDSN text). SED's picks; stations from EIDA; waveforms from
# each network's own EIDA data centre (ETH, RESIF, INGV). The minimum 1-D P model of Bagagli et al. (2025) for the
# Alps, its surface at the median station elevation (1.2 km above sea level), and Vp/Vs 1.68 from SED's picks
# (examples/lesdiablerets2026/velmodel.py).
#
#   ./examples/lesdiablerets2026.sh                   dry run: catalog, SED picks, station set, then the plan
#   CORES=2 ./examples/lesdiablerets2026.sh apply     + download waveforms and run the whole pipeline (the reference
#                                                     run used 6 workers)
#
# Then: python examples/lesdiablerets2026/check.py and figure.py (examples/lesdiablerets2026/README.md).
# Depths from the pipeline are below the model's surface; depth below sea level = pipeline depth - 1.2 km.
# On a GPU shared with other jobs, limit its memory, e.g.  XCORR_VRAM_FRACTION=0.08 XCORR_VRAM_CAP=0.12
set -euo pipefail

NAME=lesdiablerets2026a           # cluster name
REGION=LesDiablerets2026A         # display name / source folder prefix
DATA=examples/lesdiablerets2026
CATALOG=$DATA/sed_catalog.txt     # SED's catalog in FDSN text format; its ids choose SED's pick service
VELMODEL=$DATA/bagagli2025_datum.csv   # Bagagli et al. (2025), surface 1.2 km above sea level (velmodel.py)
VPVS=1.68                         # from SED's own picks (velmodel.py, vpvs_wadati.json)
DATA_SERVICE=eida-routing         # waveforms from each network's own EIDA data centre
RADIUS_KM=60                      # stations SED picked, within this distance of the catalog centroid
MIN_SPS=100                       # three-component sensors at this sampling rate or more
ONSET_MAG=2.0                     # pairs with an event of M >= 2 are cross-correlated on the onset only
CORES=${CORES:-2}                 # cross-correlation and bootstrap worker cap (memory on a shared machine)

cd "$(dirname "$0")/.."
WORK=work/$NAME
ARGS=(--name "$NAME" --region "$REGION" --work "$WORK" --catalog-csv "$CATALOG" --data-service "$DATA_SERVICE"
      --radius-km "$RADIUS_KM" --min-sps "$MIN_SPS" --velmodel "$VELMODEL" --vpvs "$VPVS"
      --onset-mag "$ONSET_MAG" --cores "$CORES")

if [ "${1:-}" = "apply" ]; then
    python -m pqglobal.run "${ARGS[@]}" --apply
else
    python -m pqglobal.run "${ARGS[@]}" --stop-after stations
    python -m pqglobal.run "${ARGS[@]}"           # prints the cluster settings; nothing is downloaded
    echo "dry run done: inspect $WORK/station_table/sensors.csv, then rerun with 'apply'"
fi
