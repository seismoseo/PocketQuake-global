#!/usr/bin/env bash
# Ocotillo snapshot A (26 events). Dry run by default, "apply" runs all stages.
set -euo pipefail
cd "$(dirname "$0")/.."

name=ocotillo2026a
data=examples/ocotillo2026
args=(--name "$name" --region Ocotillo2026A --work "work/$name"
      --catalog-csv "$data/comcat_sequence.csv" --data-service SCEDC
      --radius-km 60 --min-sps 100 --velmodel "$data/scsn_hk.csv" --vpvs 1.73
      --onset-mag 2.0 --cores "${CORES:-6}")

case "${1:-plan}" in
    apply) python -m pqglobal.run "${args[@]}" --apply ;;
    plan)
        python -m pqglobal.run "${args[@]}" --stop-after stations
        python -m pqglobal.run "${args[@]}"
        ;;
    *) printf 'Usage: %s [apply]\n' "$0" >&2; exit 2 ;;
esac
