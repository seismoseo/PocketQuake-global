"""Geometry for the Redwood Valley 2026 example: positions from the relocated hypocenter, the mainshock's nodal planes,
plane coordinates, faulting style and moment tensors drawn in map view or in a vertical section.

Frame: east, north, down (km) from the mainshock's relocated hypocenter (HypoDD dt.cc).
Plane coordinates of a plane (strike, dip) through the hypocenter: along = toward the strike, downdip = down the dip,
off = distance from the plane, positive on the hanging-wall side (toward the upward normal).
Relocations are matched to the catalog events by HypoDD's event id through the HYPOINVERSE phase file (not by origin
time: three events of this run relocate 2.6-5.1 s from ComCat's origin time).
"""
from __future__ import annotations

import glob
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
KCR = REPO / "external" / "PocketQuake" / "external" / "korea-cluster-relocation"
NAME = "redwoodvalley2026"
RUN_DIR = KCR / "pipeline" / "runs" / NAME
WORK = REPO / "work" / NAME
MAINSHOCK = "nc75382936"
# the mainshock's NNW nodal planes (moment_tensors.csv): all dip toward 56-61 deg; their dips differ
PLANES = {"USGS Mww": (330.69, 85.82, -163.66), "USGS Mwr": (330.98, 60.88, -174.04), "USGS Mwb": (325.8, 52.78, 177.9)}
USGS_MWW = PLANES["USGS Mww"]
NCSN_FM = (318.0, 41.0, 164.0)
M0_MWW = 2.41e17                         # N m, USGS Mww scalar moment
SEED = 20261201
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
    """HypoDD event id (cuspid) -> ComCat id, through the HYPOINVERSE phase file."""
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
    """A HypoDD relocation, one row per event, with the ComCat id (event) and ComCat's origin time (time)."""
    r = pd.read_csv(run_path(run_dir, f"2.HypoDD/{branch}/hypoDD.reloc"), sep=r"\s+", header=None, names=RELOC_COLS)
    cusp = cuspid_map(run_dir, cat)
    r["event"] = [cusp[int(i)] for i in r.id]
    r["time"] = r.event.map(dict(zip(cat.source_id, pd.to_datetime(cat.time).dt.tz_localize(None)))).values
    return r


def positions(run_dir=RUN_DIR, work=WORK):
    """The dt.cc relocation in km from the relocated hypocenter, with catalog time and magnitude, days after the
    mainshock, the 95 % bootstrap errors (m), and the coordinates on each NNW nodal plane."""
    work = Path(work)
    cat = pd.read_csv(work / "event_catalog.csv")
    cc = reloc(run_dir, cat)
    i = int(np.flatnonzero(cc.event.values == MAINSHOCK)[0])
    X = enu(cc.lat, cc.lon, cc.depth, float(cc.lat[i]), float(cc.lon[i]))
    X -= X[i]
    c = cat.set_index("source_id")
    t0 = pd.Timestamp(c.loc[MAINSHOCK, "time"]).tz_localize(None)
    d = pd.DataFrame(X, columns=["east", "north", "down"])
    d["event"], d["lat"], d["lon"], d["depth"] = cc.event.values, cc.lat.values, cc.lon.values, cc.depth.values
    d["time"] = cc.time.values
    d["days"] = (pd.to_datetime(d.time) - t0).dt.total_seconds() / 86400
    d["magnitude"] = c.loc[d.event, "magnitude"].values
    d["ms"] = d.event == MAINSHOCK
    be = pd.read_csv(run_path(run_dir, "2.HypoDD/02.dt.cc/bootstrap_errors.csv"), comment="#")
    cusp = cuspid_map(run_dir, cat)
    be["event"] = [cusp[int(k)] for k in be.id]
    be = be.set_index("event")
    for k in ("ex95", "ey95", "ez95"):
        d[k] = [float(be.loc[e, k]) if e in be.index else np.nan for e in d.event]
    for name, sdr in PLANES.items():
        k = name.split()[-1]
        d[f"{k}_along"], d[f"{k}_downdip"], d[f"{k}_off"] = on_plane(X, *sdr[:2])
    d.attrs["hypocenter"] = dict(lat=float(cc.lat[i]), lon=float(cc.lon[i]), depth_km=float(cc.depth[i]))
    return d


def read_ddrt(path=HERE / "ldeo_ddrt_sequence.txt", dd_only=True):
    """LDEO's real-time double-difference relocations (DDRT) of the catalog's events, indexed by ComCat id. DDRT
    relocates each NCSN event against LDEO's 1984-2021 DD base catalog with its own picks, stations and model;
    dd_only drops the events it did not relocate (METH = HINV: NCSN's HYPOINVERSE solution passed through), as the
    Pinnacles comparison does. VER is the NCSN solution version DDRT started from."""
    rows = [ln.split() for ln in open(path) if ln.strip()]
    d = pd.DataFrame(rows, columns="yr mo dy hr mi sc lat lon depth ex ey ez mag cusp ver base meth".split())
    for c in ("lat", "lon", "depth"):
        d[c] = pd.to_numeric(d[c])
    d["event"] = "nc" + d.cusp
    if dd_only:
        d = d[d.meth != "HINV"]
    return d.drop_duplicates("event").set_index("event")


CATALOGS = ("NCSN", "LDEO", "ours")


def catalogs(run_dir=RUN_DIR, work=WORK):
    """The events in both our dt.cc relocation and LDEO's DD solutions, in three catalogs: NCSN (ComCat), LDEO's
    real-time DD, ours (dt.cc). Per catalog: lat, lon, depth, and east, north, down (km) from that catalog's own
    mainshock hypocenter; days after the mainshock and magnitude (ComCat)."""
    work = Path(work)
    cat = pd.read_csv(work / "event_catalog.csv")
    cc = reloc(run_dir, cat).set_index("event")
    rt = read_ddrt()
    ev = [e for e in cc.index if e in rt.index]
    c = cat.set_index("source_id")
    t0 = pd.Timestamp(c.loc[MAINSHOCK, "time"]).tz_localize(None)
    days = ((pd.to_datetime(c.loc[ev, "time"]).dt.tz_localize(None) - t0).dt.total_seconds() / 86400).values
    src = {"NCSN": c.loc[ev, ["latitude", "longitude", "depth"]].values, "LDEO": rt.loc[ev, ["lat", "lon", "depth"]].values,
           "ours": cc.loc[ev, ["lat", "lon", "depth"]].values}
    out = {}
    i = ev.index(MAINSHOCK)
    for name in CATALOGS:
        d = pd.DataFrame(np.asarray(src[name], float), columns=["lat", "lon", "depth"])
        d.insert(0, "event", ev)
        X = enu(d.lat, d.lon, d.depth, d.lat[i], d.lon[i])
        X -= X[i]
        d["east"], d["north"], d["down"] = X.T
        d["days"], d["magnitude"] = days, c.loc[ev, "magnitude"].values
        out[name] = d
    return out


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


def crack_radius_km(m0, stress_drop):
    """Radius (km) of a circular crack with moment m0 (N m) and stress drop (Pa): (7 M0 / 16 dsigma)^(1/3)."""
    return (7 * m0 / (16 * stress_drop)) ** (1 / 3) / 1e3


def qfaults(path=HERE / "usgs_qfaults.geojson"):
    """The USGS Quaternary fault traces: (is_maacama, array of lon, lat) per line."""
    import json
    out = []
    for f in json.load(open(path))["features"]:
        geo = f["geometry"]
        for ln in (geo["coordinates"] if geo["type"] == "MultiLineString" else [geo["coordinates"]]):
            out.append(("Maacama" in str(f["properties"].get("fault_name")), np.array(ln)[:, :2]))
    return out


def trace_crossings(hyp, strike, toward):
    """Where the mapped Maacama traces cross the vertical section through the hypocenter (hyp: lat, lon) that runs
    toward azimuth `toward`, perpendicular to `strike`: km from the hypocenter (+ = toward `toward`)."""
    kx = 111.195 * np.cos(np.radians(hyp["lat"]))
    s = np.array([np.sin(np.radians(strike)), np.cos(np.radians(strike))])
    a = np.array([np.sin(np.radians(toward)), np.cos(np.radians(toward))])
    out = []
    for is_maa, xy in qfaults():
        if not is_maa:
            continue
        en = np.c_[(xy[:, 0] - hyp["lon"]) * kx, (xy[:, 1] - hyp["lat"]) * 111.195]
        d_al, d_x = en @ s, en @ a
        for i in range(len(d_al) - 1):
            if d_al[i] * d_al[i + 1] <= 0 and d_al[i] != d_al[i + 1]:
                out.append(float(d_x[i] + d_al[i] / (d_al[i] - d_al[i + 1]) * (d_x[i + 1] - d_x[i])))
    return sorted(out)


def apparent_dip(sdr, toward):
    """Dip (deg) of a plane seen in a vertical section toward azimuth `toward` (+ = deepening toward it)."""
    ang = np.radians((sdr[0] + 90) - toward)
    return float(np.degrees(np.arctan(np.tan(np.radians(sdr[1])) * np.cos(ang))))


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


def dc_tensor_ned(sdr):
    """Unit double-couple moment tensor in (north, east, down), Aki & Richards."""
    s, d, r = np.radians(sdr)
    n = np.array([-np.sin(d) * np.sin(s), np.sin(d) * np.cos(s), -np.cos(d)])
    u = np.array([np.cos(r) * np.cos(s) + np.cos(d) * np.sin(r) * np.sin(s),
                  np.cos(r) * np.sin(s) - np.cos(d) * np.sin(r) * np.cos(s), -np.sin(d) * np.sin(r)])
    return np.outer(u, n) + np.outer(n, u)


def ned_to_use(M):
    """(north, east, down) tensor -> ObsPy's [mrr, mtt, mpp, mrt, mrp, mtp] (up, south, east)."""
    return [M[2, 2], M[0, 0], M[1, 1], M[0, 2], -M[1, 2], -M[0, 1]]


def nodal_plane_near(sdr, strike_ref):
    """The nodal plane (strike, dip; right-hand rule) of a double couple whose strike is closer to strike_ref,
    modulo 180 deg."""
    s, d, r = np.radians(sdr)
    n = np.array([-np.sin(d) * np.sin(s), np.sin(d) * np.cos(s), -np.cos(d)])          # (north, east, down)
    u = np.array([np.cos(r) * np.cos(s) + np.cos(d) * np.sin(r) * np.sin(s),
                  np.cos(r) * np.sin(s) - np.cos(d) * np.sin(r) * np.cos(s), -np.sin(d) * np.sin(r)])
    out = []
    for v in (n, u):
        v = v if v[2] < 0 else -v                                  # upward normal: points to the dip direction
        out.append(((float(np.degrees(np.arctan2(v[1], v[0]))) - 90) % 360, float(np.degrees(np.arccos(-v[2])))))
    return min(out, key=lambda p: abs((p[0] - strike_ref + 90) % 180 - 90))


def section_view(sdr, right_az):
    """Beachball ([mrr, ...]) for a vertical section whose screen-right points to azimuth right_az and screen-up is up:
    the hemisphere behind the screen as the viewer sees it."""
    a = np.radians(right_az)
    right, up = np.array([np.cos(a), np.sin(a), 0.0]), np.array([0.0, 0.0, -1.0])
    R = np.vstack([up, right, np.cross(up, right)])
    return ned_to_use(R @ dc_tensor_ned(sdr) @ R.T)
