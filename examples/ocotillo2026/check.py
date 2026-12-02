"""Compare a reproduced Ocotillo run with the committed reference measurements.

Run from the repository with the PocketQuake-global environment active.
Pass --frozen to inspect the published CSV and its catalog hash without a local run.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
NAME = "ocotillo2026a"
WORK = ROOT / "work" / NAME
LIVE = ROOT / "external/PocketQuake/external/korea-cluster-relocation/pipeline/runs" / NAME


def frozen_counts(data):
    return {
        "catalog": len(data),
        "HYPOINVERSE": int(data.hypoinverse_depth_km.notna().sum()),
        "dt.ct": int(data.dtct_depth_km.notna().sum()),
        "dt.cc": int(data.dtcc_depth_km.notna().sum()),
        "dt.cc with waveform times": int((data.dtcc_p_observations + data.dtcc_s_observations > 0).sum()),
    }


def compare_run(reference):
    sys.path.insert(0, str(ROOT))
    import pqglobal  # noqa: F401  Set the bundled pipeline import path.
    from pipeline.core import sumio

    cat = pd.read_csv(WORK / "event_catalog.csv")
    cat["eid"] = pd.to_datetime(cat.time, format="mixed", utc=True).dt.strftime("%Y%m%d%H%M%S")
    pick_files = sorted((LIVE / "picks").glob("*_picks.csv"))
    picks = pd.concat([pd.read_csv(p, dtype={"Event_ID": str, "Station": str}) for p in pick_files], ignore_index=True)
    picks = picks.merge(cat[["eid", "source_id"]], left_on="Event_ID", right_on="eid")
    analyst = pd.read_csv(WORK / "network_picks.csv", dtype={"station": str})
    analyst = analyst[analyst.evaluation_mode == "manual"].copy()
    analyst["arrival"] = pd.to_datetime(analyst.time, format="mixed", utc=True)
    fields = ["event_id", "network", "station", "phase"]
    analyst = analyst.sort_values("arrival").drop_duplicates(fields)
    matched = picks.merge(analyst[fields + ["arrival"]], left_on=["source_id", "Network", "Station", "Phase"], right_on=fields)
    matched["error"] = (pd.to_datetime(matched.Time, format="mixed", utc=True) - matched.arrival).dt.total_seconds().abs().round(3)

    hyp = sumio.read_sum(next((LIVE / "1.HypoInv/scsn_hk").glob("*.sum")))
    ct = sumio.read_reloc(LIVE / "2.HypoDD/01.dt.ct/hypoDD.reloc")
    cc = sumio.read_reloc(LIVE / "2.HypoDD/02.dt.cc/hypoDD.reloc")
    expected = reference["locations"]
    report = [
        ("catalog events", len(cat), reference["catalog_events"]),
        ("HYPOINVERSE events", len(hyp), expected["hypoinverse"]["events"]),
        ("dt.ct events", len(ct), expected["dtct"]["events"]),
        ("dt.cc events", len(cc), expected["dtcc"]["events"]),
        ("dt.cc with waveform times", int((cc.nccp + cc.nccs > 0).sum()), expected["dtcc"]["events_with_cc_times"]),
        ("HYPOINVERSE median RMS (s)", hyp.rms.median(), expected["hypoinverse"]["median_rms_s"]),
    ]
    for phase in ("P", "S"):
        x = matched.loc[matched.Phase == phase, "error"]
        r = reference["picks"]["matched"][phase]
        report.extend([(f"matched {phase} pairs", len(x), r["pairs"]),
                       (f"{phase} median absolute offset (s)", x.median(), r["median_abs_s"]),
                       (f"{phase} within 0.1 s (fraction)", (x <= .1).mean(), r["within_0p1"])])
    errors = pd.read_csv(LIVE / "2.HypoDD/02.dt.cc/bootstrap_errors.csv", comment="#")
    for col, axis, value in zip(["ex95", "ey95", "ez95"], ["east", "north", "depth"], expected["dtcc"]["median_bootstrap_half_width_m"]):
        report.append((f"dt.cc median 95% half width {axis} (m)", errors[col].median(), value))
    mechanisms = pd.read_csv(LIVE / "3.FocalMech/scsn_hk/mechanisms.csv", dtype={"event_id": str}).drop_duplicates("event_id")
    report.append(("preferred SKHASH mechanisms", len(mechanisms), reference["mechanisms"]["skh_events"]))
    print(pd.DataFrame(report, columns=["quantity", "run", "reference"]).round(3).to_string(index=False))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--frozen", action="store_true", help="Inspect the downloadable catalog only")
    args = parser.parse_args()
    request = json.loads((HERE / "comcat_sequence.request.json").read_text())
    digest = hashlib.sha256((HERE / "comcat_sequence.csv").read_bytes()).hexdigest()
    if digest != request["sha256"]:
        raise ValueError("The frozen catalog differs from the request manifest")
    reference = json.loads((HERE / "reference.json").read_text())
    if args.frozen:
        data = pd.read_csv(HERE / "ocotillo2026_relocated.csv")
        print(pd.Series(frozen_counts(data), name="events").to_string())
        errors = data[["dtcc_err95_east_m", "dtcc_err95_north_m", "dtcc_err95_depth_m"]]
        print("Median dt.cc 95% half widths E/N/Z (m)", np.round(errors.median().to_numpy(), 1))
        print("Catalog SHA-256", digest)
    else:
        compare_run(reference)


if __name__ == "__main__":
    main()
