"""Geometry for the Les Diablerets 2026 example: positions from the relocated hypocenter of the ML 3.54, plane
coordinates, faulting style, Kagan angles, and the run's files.

Frame: east, north (km) from the relocated epicenter (HypoDD dt.cc) of the ML 3.54 of 22 October 2026, and depth in km
below sea level. The velocity model's surface lies at DATUM_KM above sea level (the median elevation of the stations
used), and HYPOINVERSE, HypoDD and SKHASH put every station on it, so depth below sea level = pipeline depth - DATUM_KM.
SED's catalog depths are below sea level already.
Plane coordinates of a plane (strike, dip) through a point: along = toward the strike, downdip = down the dip,
off = distance from the plane, positive on the hanging-wall side (toward the upward normal).
Relocations are matched to the catalog events by HypoDD's event id through the HYPOINVERSE phase file.
"""
from __future__ import annotations

import glob
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
KCR = REPO / "external" / "PocketQuake" / "external" / "korea-cluster-relocation"
NAME = "lesdiablerets2026a"
RUN_DIR = KCR / "pipeline" / "runs" / NAME
WORK = REPO / "work" / NAME
MAINSHOCK = "smi:ch.ethz.sed/sc25a/Event/2026uxrysn"          # ML 3.54, 2026-10-22 08:45:29 UTC
DATUM_KM = 1.2                                                # the model's surface, km above sea level
SEED = 20261204
ML354_TIME = pd.Timestamp("2026-10-22 08:45:29.689937")       # UTC, SED's origin time as in the catalog
# periods of the swarm, by SED's origin time (UTC): before the ML 3.54; the ML 3.54 and the rest of 22-23 October;
# 24 October to 12 November; from 13 November
PERIODS = (("before the ML 3.54", None, ML354_TIME), ("22–23 October", ML354_TIME, pd.Timestamp("2026-10-24")),
           ("24 October–12 November", pd.Timestamp("2026-10-24"), pd.Timestamp("2026-11-13")),
           ("from 13 November", pd.Timestamp("2026-11-13"), None))


def period(t):
    t = pd.Timestamp(t)
    for name, a, b in PERIODS:
        if (a is None or t >= a) and (b is None or t < b):
            return name
RELOC_COLS = ["id", "lat", "lon", "depth", "x", "y", "z", "ex", "ey", "ez", "yr", "mo", "dy", "hr", "mi",
              "sc", "mag", "nccp", "nccs", "nctp", "ncts", "rcc", "rct", "cid"]


# ---------------------------------------------------------------- run folders
def run_path(run_dir, kind):
    """A file or folder of a run, in the pipeline's layout (1.HypoInv, 2.HypoDD, 3.FocalMech) or in an archived copy
    (hypoinverse, hypodd, focal_mechanism)."""
    run = Path(run_dir)
    alt = {"1.HypoInv": "hypoinverse", "2.HypoDD": "hypodd", "3.FocalMech": "focal_mechanism"}
    head, *rest = kind.split("/")
    for h in (head, alt.get(head, head)):
        p = run.joinpath(h, *rest)
        if glob.glob(str(p)):
            return Path(glob.glob(str(p))[0])
    raise FileNotFoundError(f"{kind} not found under {run}")


# ---------------------------------------------------------------- positions
def enu(lat, lon, dep, lat0, lon0):
    """East, north (km) from (lat0, lon0), and depth (km, down)."""
    return np.c_[(np.asarray(lon) - lon0) * 111.195 * np.cos(np.radians(lat0)),
                 (np.asarray(lat) - lat0) * 111.195, np.asarray(dep, float)]


def cuspid_map(run_dir, cat):
    """HypoDD event id (cuspid) -> SED event id, through the HYPOINVERSE phase file."""
    from pqglobal.waveforms import event_id
    eid2src = dict(zip([event_id(t) for t in cat.time], cat.source_id))
    cusp, cur = {}, None
    for ln in open(run_path(run_dir, "1.HypoInv/PHS/*.phs")):
        if ln[:2] == "20" and len(ln.rstrip()) <= 40:
            cur = ln[:14]
        elif ln.startswith(" " * 66):
            cusp[int(ln.strip())] = eid2src[cur]
    return cusp


def reloc(run_dir, cat, branch="02.dt.cc"):
    """A HypoDD relocation, one row per event, with the SED id (event), SED's origin time (time) and the depth below
    sea level (depth_bsl)."""
    r = pd.read_csv(run_path(run_dir, f"2.HypoDD/{branch}/hypoDD.reloc"), sep=r"\s+", header=None, names=RELOC_COLS)
    cusp = cuspid_map(run_dir, cat)
    r["event"] = [cusp[int(i)] for i in r.id]
    r["time"] = r.event.map(dict(zip(cat.source_id, pd.to_datetime(cat.time).dt.tz_localize(None)))).values
    r["depth_bsl"] = r.depth - DATUM_KM
    return r


def positions(run_dir=RUN_DIR, work=WORK):
    """The dt.cc relocation in km from the ML 3.54's relocated epicenter (depth below sea level), with catalog time and
    magnitude, cc_data (the event has cross-correlation data) and the bootstrap 95 % half-widths (ex95, ey95, ez95, m)."""
    cat = pd.read_csv(Path(work) / "event_catalog.csv")
    cc = reloc(run_dir, cat)
    i = int(np.flatnonzero(cc.event == MAINSHOCK)[0])
    X = enu(cc.lat, cc.lon, cc.depth_bsl, cc.lat[i], cc.lon[i])
    d = pd.DataFrame(dict(event=cc.event, time=cc.time, east=X[:, 0], north=X[:, 1], depth=X[:, 2]))
    d["magnitude"] = d.event.map(dict(zip(cat.source_id, cat.magnitude)))
    d["cc_data"] = ((cc.nccp + cc.nccs) > 0).values
    b = pd.read_csv(run_path(run_dir, "2.HypoDD/02.dt.cc/bootstrap_errors.csv"), comment="#")
    cusp = cuspid_map(run_dir, cat)
    b["event"] = [cusp.get(int(i)) for i in b[b.columns[0]]]
    d = d.merge(b[["event", "ex95", "ey95", "ez95"]], on="event", how="left")
    d.attrs["hypocenter"] = dict(lat=float(cc.lat[i]), lon=float(cc.lon[i]), depth_bsl_km=float(cc.depth_bsl[i]))
    return d


# ---------------------------------------------------------------- planes
def plane_basis(strike, dip):
    """Unit vectors (east, north, down): along strike, down dip, and the upward normal (hanging-wall side)."""
    s, d = np.radians(strike), np.radians(dip)
    st = np.array([np.sin(s), np.cos(s), 0.0])
    dd = np.array([np.cos(d) * np.sin(s + np.pi / 2), np.cos(d) * np.cos(s + np.pi / 2), np.sin(d)])
    n = np.cross(st, dd)
    return st, dd, (-n if n[2] > 0 else n)


def on_plane(X, strike, dip):
    """(along, downdip, off) of points X (east, north, down) relative to a plane through the origin."""
    st, dd, n = plane_basis(strike, dip)
    X = np.asarray(X, float)
    return X @ st, X @ dd, X @ n


def plane_of(P):
    """Best plane through points (east, north, down): strike, dip (right-hand rule), upward normal."""
    c = P - P.mean(0)
    n = np.linalg.svd(c, full_matrices=False)[2][2]
    n = -n if n[2] > 0 else n
    dip = float(np.degrees(np.arccos(abs(n[2]))))
    return (float(np.degrees(np.arctan2(n[0], n[1]))) - 90) % 360, dip, n


def angle_between_planes(n1, n2):
    return float(np.degrees(np.arccos(min(1.0, abs(float(np.asarray(n1) @ np.asarray(n2)))))))


# ---------------------------------------------------------------- mechanisms
def kagan(sdr1, sdr2):
    """Smallest rotation (deg) between two double couples (strike, dip, rake)."""
    def frame(s, d, r):
        s, d, r = np.radians([s, d, r])
        n = np.array([-np.sin(d) * np.sin(s), np.sin(d) * np.cos(s), -np.cos(d)])
        u = np.array([np.cos(r) * np.cos(s) + np.cos(d) * np.sin(r) * np.sin(s),
                      np.cos(r) * np.sin(s) - np.cos(d) * np.sin(r) * np.cos(s), -np.sin(d) * np.sin(r)])
        t, p = (n + u) / np.sqrt(2), (n - u) / np.sqrt(2)
        return np.c_[t, p, np.cross(t, p)]
    A, B = frame(*sdr1), frame(*sdr2)
    return min(float(np.degrees(np.arccos(np.clip((np.trace(A @ Q @ B.T) - 1) / 2, -1, 1))))
               for Q in (np.diag([1, 1, 1]), np.diag([1, -1, -1]), np.diag([-1, 1, -1]), np.diag([-1, -1, 1])))


def style(sdr):
    """Faulting style from the P, T, B plunges (Frohlich 1992): strike-slip if B >= 60, normal if P >= 60, reverse if
    T >= 50, else oblique."""
    s, d, r = np.radians(sdr)
    n = np.array([-np.sin(d) * np.sin(s), np.sin(d) * np.cos(s), -np.cos(d)])
    u = np.array([np.cos(r) * np.cos(s) + np.cos(d) * np.sin(r) * np.sin(s),
                  np.cos(r) * np.sin(s) - np.cos(d) * np.sin(r) * np.cos(s), -np.sin(d) * np.sin(r)])
    pl = lambda v: float(np.degrees(np.arcsin(min(1.0, abs(v[2])))))
    p, t, b = pl((n - u) / np.sqrt(2)), pl((n + u) / np.sqrt(2)), pl(np.cross(n, u))
    return "strike-slip" if b >= 60 else "normal" if p >= 60 else "reverse" if t >= 50 else "oblique"


def _n_u(sdr):
    """Upward normal and slip vector (north, east, down) of a plane (strike, dip, rake), Aki & Richards."""
    s, d, r = np.radians(sdr)
    n = np.array([-np.sin(d) * np.sin(s), np.sin(d) * np.cos(s), -np.cos(d)])
    u = np.array([np.cos(r) * np.cos(s) + np.cos(d) * np.sin(r) * np.sin(s),
                  np.cos(r) * np.sin(s) - np.cos(d) * np.sin(r) * np.cos(s), -np.sin(d) * np.sin(r)])
    return n, u


def auxiliary(sdr):
    """The other nodal plane (strike, dip, rake) of a double couple."""
    n, u = _n_u(sdr)
    n2, u2 = (u, n) if u[2] <= 0 else (-u, -n)
    dip = float(np.degrees(np.arccos(np.clip(-n2[2], -1, 1))))
    s = float(np.arctan2(-n2[0], n2[1]))
    rake = float(np.degrees(np.arctan2(-u2[2] / max(np.sin(np.radians(dip)), 1e-12),
                                       u2[0] * np.cos(s) + u2[1] * np.sin(s))))
    return float(np.degrees(s)) % 360, dip, rake


def dc_tensor_ned(sdr):
    """Unit double-couple moment tensor in (north, east, down), Aki & Richards."""
    n, u = _n_u(sdr)
    return np.outer(u, n) + np.outer(n, u)


def ned_to_use(M):
    """(north, east, down) tensor -> ObsPy's [mrr, mtt, mpp, mrt, mrp, mtp] (up, south, east)."""
    return [M[2, 2], M[0, 0], M[1, 1], M[0, 2], -M[1, 2], -M[0, 1]]


def section_view(sdr, right_az):
    """Beachball ([mrr, ...]) for a vertical section whose screen-right points to azimuth right_az and screen-up is up:
    the hemisphere behind the screen as the viewer sees it."""
    a = np.radians(right_az)
    right, up = np.array([np.cos(a), np.sin(a), 0.0]), np.array([0.0, 0.0, -1.0])
    R = np.vstack([up, right, np.cross(up, right)])
    return ned_to_use(R @ dc_tensor_ned(sdr) @ R.T)


def ml354_planes(run_dir=RUN_DIR, work=WORK):
    """The two nodal planes of SKHASH's solution for the ML 3.54, named by the direction they strike (strike, dip and
    rake of each, strike in 0-180 by the right-hand rule's choice of dip direction)."""
    fm = mechanisms(run_dir, work)
    r = fm[fm.event == MAINSHOCK].iloc[0]
    out = {}
    for sdr in ((float(r.strike), float(r.dip), float(r.rake)), auxiliary((r.strike, r.dip, r.rake))):
        s = sdr[0] % 180
        out["ENE plane" if 45 <= s < 135 else "NNW plane"] = tuple(round(v, 1) for v in sdr)
    return out


def mechanisms(run_dir=RUN_DIR, work=WORK):
    """SKHASH's preferred mechanism per event, with the SED id and 'reliable' (quality A or B, one solution)."""
    from pqglobal.waveforms import event_id
    cat = pd.read_csv(Path(work) / "event_catalog.csv")
    fm = pd.read_csv(run_path(run_dir, "3.FocalMech/*/mechanisms.csv"), dtype={"event_id": str}).drop_duplicates("event_id")
    fm["event"] = fm.event_id.map(dict(zip([event_id(t) for t in cat.time], cat.source_id)))
    fm["reliable"] = fm.quality.isin(["A", "B"]) & ~fm.mult_solution_flag.astype(bool)
    return fm
