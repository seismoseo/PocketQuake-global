"""The velocity model of the Les Diablerets example, from Bagagli et al. (2025)'s minimum 1-D P model, SED's picks and
the stations of the run.

    python examples/lesdiablerets2026/velmodel.py [--work DIR]

Needs the run's first stages (`./examples/lesdiablerets2026.sh`, the dry run): the station table and SED's picks.
Writes, beside this file:
  bagagli2025_datum.csv   the layers below the model's surface: top_km, vp_km_s
  vpvs_wadati.json        Vp/Vs from SED's own picks, and the value the run uses

1. The surface. HYPOINVERSE, HypoDD and SKHASH put every station on the model's top surface and ignore its elevation.
   The stations here lie between a few hundred metres and about 3 km above sea level. The surface is set at the median
   elevation of the stations used, rounded to 0.1 km. Bagagli's layer tops (below sea level) are shifted down by it,
   the part above it removed. Depths from the pipeline are then below that surface: depth below sea level = pipeline
   depth - the surface's height.
2. Vp/Vs. Bagagli's model is P only. From SED's manual picks of the catalog events, at stations within 60 km with
   both a direct P (Pg, P1, P) and a direct S (Sg, S1, S): one straight line t_S = k t_P + c_e with its own intercept
   for every event (least squares); k is Vp/Vs, with a 95 % interval from 2,000 resamples of the events. k (rounded to
   0.01) is used if 1.65 <= k <= 1.85 and the interval is narrower than 0.04; otherwise 1.73.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
MOD = HERE / "bagagli2025_min1d.mod"
P_PHASES, S_PHASES = ("Pg", "P1", "P"), ("Sg", "S1", "S")
MAX_KM, N_BOOT, SEED = 60.0, 2000, 0
DEFAULT_VPVS = 1.73


def read_velest_mod(path=MOD):
    """(vp, top below sea level) of the P model: line 2 holds the number of layers, then 'vp top damping'."""
    lines = Path(path).read_text().splitlines()
    n = int(lines[1].split()[0])
    rows = [tuple(map(float, ln.split()[:2])) for ln in lines[2:2 + n]]
    return np.array([r[0] for r in rows]), np.array([r[1] for r in rows])


def shift_to_datum(vp, top_bsl, datum_km):
    """Layers below a surface `datum_km` above sea level: the layer containing the surface starts at 0."""
    top = top_bsl + datum_km
    keep = np.r_[top[1:] > 0, True]
    top, vp = top[keep], vp[keep]
    top[0] = 0.0
    return pd.DataFrame({"top_km": np.round(top, 3), "vp_km_s": vp})


def wadati(picks, events):
    """k of t_S = k t_P + c_e (one intercept per event), and the station pairs used (demeaned per event: dx, dy)."""
    p = picks[(picks.evaluation_mode == "manual") & (picks.distance_km <= MAX_KM)].copy()
    p["t"] = pd.to_datetime(p.time, utc=True)
    first = lambda ph: (p[p.phase.isin(ph)].sort_values("t")
                        .drop_duplicates(["event_id", "network", "station"]).set_index(["event_id", "network", "station"]).t)
    both = pd.concat({"tp": first(P_PHASES), "ts": first(S_PHASES)}, axis=1).dropna().reset_index()
    ref = both.groupby("event_id").tp.transform("min")
    both["p_s"] = (both.tp - ref).dt.total_seconds()
    both["s_s"] = (both.ts - ref).dt.total_seconds()
    both = both[both.event_id.isin(events)]
    both = both[both.groupby("event_id").p_s.transform("size") >= 2]
    both["dx"] = both.p_s - both.groupby("event_id").p_s.transform("mean")
    both["dy"] = both.s_s - both.groupby("event_id").s_s.transform("mean")
    k = float((both.dx * both.dy).sum() / (both.dx ** 2).sum())
    return k, both


def build(work):
    work = Path(work)
    vp, top_bsl = read_velest_mod()
    s = pd.read_csv(work / "station_table" / "sensors.csv", dtype={"location": str})
    elev = s[s.verdict == "used"].elevation_m / 1e3
    datum = round(float(np.median(elev)), 1)
    lay = shift_to_datum(vp, top_bsl, datum)
    picks = pd.read_csv(work / "network_picks.csv", dtype={"station": str, "location": str})
    cat = pd.read_csv(work / "event_catalog.csv")
    k, both = wadati(picks, set(cat.source_id))
    rng = np.random.default_rng(SEED)
    ev = both.event_id.unique()
    g = {e: d for e, d in both.groupby("event_id")}
    boots = []
    for _ in range(N_BOOT):
        d = pd.concat([g[e] for e in rng.choice(ev, len(ev))])
        boots.append((d.dx * d.dy).sum() / (d.dx ** 2).sum())
    lo, hi = np.percentile(boots, [2.5, 97.5])
    ok = bool(1.65 <= k <= 1.85 and (hi - lo) < 0.04)
    vpvs = dict(k=round(k, 4), ci95=[round(lo, 4), round(hi, 4)], ci_width=round(hi - lo, 4), events=int(len(ev)),
                station_pairs=int(len(both)), max_distance_km=MAX_KM,
                residual_rms_s=round(float(np.sqrt(((both.dy - k * both.dx) ** 2).mean())), 3),
                rule_passed=ok, vpvs_used=round(k, 2) if ok else DEFAULT_VPVS,
                model_surface_km_above_sea_level=datum, stations_used=int(len(elev)),
                station_elevation_km=dict(median=round(float(np.median(elev)), 3), min=round(float(elev.min()), 3),
                                          max=round(float(elev.max()), 3)))
    return lay, vpvs, both


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", default=str(HERE.parents[1] / "work" / "lesdiablerets2026a"))
    a = ap.parse_args()
    lay, vpvs, _ = build(a.work)
    lay.to_csv(HERE / "bagagli2025_datum.csv", index=False)
    json.dump(vpvs, open(HERE / "vpvs_wadati.json", "w"), indent=1)
    print(f"model surface {vpvs['model_surface_km_above_sea_level']:.1f} km above sea level "
          f"(median of {vpvs['stations_used']} stations)\n{lay.to_string(index=False)}")
    print(json.dumps(vpvs, indent=1))


if __name__ == "__main__":
    main()
