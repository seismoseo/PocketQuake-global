"""The rupture of the Mw 4.98 mainshock from its aftershocks, its stress drop, and the foreshocks around its
hypocenter, from a finished benchmark run.

  classes      mainshock; foreshocks (within 24 h before it and within 7 km of it); aftershocks (after it, within
               7 km); other events. Distances 3-D from the HYPOINVERSE positions, which every event has.
  plane        the least-squares plane of the aftershocks' cross-correlation positions (HypoDD dt.cc; SVD, strike
               and dip by the right-hand rule). Coordinates from the relocated hypocenter: u along strike
               (+ south-east), w down dip (+ deeper).
  ellipse      the largest ellipse in that plane that holds no aftershock and is enclosed by them: each of 8 equal
               sectors around it holds an aftershock between 1 and 1.5 times the ellipse, so the ellipse cannot grow
               into empty space beyond the edge of the cloud. Grid search, coarse then fine. The rule was set after
               viewing the aftershocks (it measures the aftershock-free area the eye sees); its uncertainty needs
               the search repeated on resampled aftershocks (`bootstrap`, a few seconds per resample).
  stress drop  the ellipse as a uniform-stress-drop elliptical shear crack (Eshelby 1957; Madariaga 1977, Poisson's
               ratio 0.25) with its own semi-axes, slip along the moment tensor's rake and the moment tensor's
               scalar moment (NC moment tensor of nc75468702).
  foreshocks   positions against the hypocenter and the ellipse; circular crack radii from the catalog magnitude
               taken as Mw, r = (7 M0 / 16 dsigma)^(1/3), M0 = 10^(1.5 M + 9.05), at 3 MPa and at the mainshock's
               stress drop. No source time functions are used.

    import rupture; r = rupture.analyse(); rupture.figure(r)
"""
from __future__ import annotations

import glob
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.special import ellipe, ellipk

import check

MAINSHOCK = "nc75468702"
NC_MT = dict(M0_Nm=3.639e16, rake_deg=175.92)       # NC moment tensor of nc75468702 (ComCat): scalar moment, rake
ZONE_KM, FORESHOCK_WINDOW_H = 7.0, 24.0
GRID = dict(center_along_km=(-1.0, 5.0, 0.2), center_dip_km=(-1.6, 1.6, 0.1), angle_deg=(-90, 80, 10),
            semi_axis_km=(0.2, 4.0, 0.1))
FINE = dict(center_along_km=0.05, center_dip_km=0.025, angle_deg=2.5, semi_axis_km=0.025)
SECTORS, SHELL = 8, 1.5


# ----------------------------------------------------------------------------------------------- positions
def _positions(run_dir, cat):
    """HYPOINVERSE and HypoDD dt.cc positions by ComCat id."""
    from pipeline.core import sumio
    s = sumio.read_sum(glob.glob(str(Path(run_dir) / "1.HypoInv" / "*" / "*.sum"))[0])
    ct = pd.to_datetime(cat.time).dt.tz_localize(None)
    ts = pd.to_datetime([u.datetime for u in s.time])   # ObsPy UTCDateTime -> naive UTC
    k = np.abs(ct.values[None, :] - ts.values[:, None]).argmin(1)
    ok = np.abs(ct.values[k] - ts.values) < np.timedelta64(3, "s")
    hyp = pd.DataFrame(dict(event=cat.id.values[k[ok]], lat=s.lat.values[ok], lon=s.lon.values[ok],
                            depth=s.depth.values[ok])).set_index("event")
    cat2 = cat.rename(columns={"id": "source_id"})
    cc = check.reloc(Path(run_dir) / "2.HypoDD" / "02.dt.cc" / "hypoDD.reloc", cat2)
    cc = cc.set_index("event")[["lat", "lon", "depth"]]
    return hyp, cc


def _km(lat, lon, lat0, lon0):
    return np.c_[(np.asarray(lon) - lon0) * 111.195 * np.cos(np.radians(lat0)), (np.asarray(lat) - lat0) * 111.195]


def classes(cat, hyp):
    m = hyp.loc[MAINSHOCK]
    xy = _km(hyp.lat, hyp.lon, m.lat, m.lon)
    dist = pd.Series(np.sqrt((xy ** 2).sum(1) + (hyp.depth.values - m.depth) ** 2), index=hyp.index)
    t0 = pd.Timestamp(cat.set_index("id").loc[MAINSHOCK, "time"])
    d = cat[["id", "time", "mag"]].copy()
    d["hours"] = (pd.to_datetime(d.time) - t0).dt.total_seconds() / 3600
    d["distance_km"] = d.id.map(dist)
    near = d.distance_km <= ZONE_KM
    d["cls"] = np.where(d.id == MAINSHOCK, "mainshock",
                np.where(near & (d.hours < 0) & (d.hours >= -FORESHOCK_WINDOW_H), "foreshock",
                np.where(near & (d.hours > 0), "aftershock", "other")))
    return d.set_index("id")


def plane_fit(P):
    c = P.mean(0)
    n = np.linalg.svd(P - c)[2][2]
    if n[2] > 0:
        n = -n                                          # upward normal: tilts toward the dip direction
    strike = (np.degrees(np.arctan2(n[0], n[1])) - 90) % 360
    s = np.array([np.sin(np.radians(strike)), np.cos(np.radians(strike)), 0.0])
    dd = np.cross(n, s)
    dd = dd if dd[2] > 0 else -dd
    return strike, float(np.degrees(np.arccos(-n[2]))), s, dd, n


# ----------------------------------------------------------------------------------------------- ellipse
def _search(u, w, cu, cw, th_deg, a_grid, k=0, bcap=3.0):
    best = (0.0, None)
    T = np.radians(np.asarray(th_deg, float))[:, None, None]
    A = np.asarray(a_grid, float)[None, :, None]
    cT, sT = np.cos(T), np.sin(T)
    for u0 in cu:
        for w0 in cw:
            du, dw = (u - u0)[None, None, :], (w - w0)[None, None, :]
            x, y = du * cT + dw * sT, -du * sT + dw * cT
            q = 1 - (x / A) ** 2
            lim = np.where(q > 0, np.abs(y) / np.sqrt(np.clip(q, 1e-12, None)), np.inf)
            b = np.minimum(np.partition(lim, k, axis=-1)[..., k], bcap)        # widest b with <= k events inside
            xn, yn = x / A, y / b[..., None]
            r = np.sqrt(xn ** 2 + yn ** 2)
            sec = ((np.degrees(np.arctan2(yn, xn)) % 360) // (360 / SECTORS)).astype(int)
            ok = (r >= 1 - 1e-9) & (r <= SHELL)
            full = np.ones(b.shape, bool)
            for j in range(SECTORS):
                full &= (ok & (sec == j)).any(-1)
            area = np.where(full & (b < bcap), np.pi * A[..., 0] * b, 0.0)
            i = np.unravel_index(np.argmax(area), area.shape)
            if area[i] > best[0]:
                best = (float(area[i]), (float(u0), float(w0), float(th_deg[i[0]]), float(a_grid[i[1]]), float(b[i])))
    return best


def ellipse(u, w, k=0):
    """The largest enclosed ellipse with at most k aftershocks inside (dict, or None)."""
    rng = lambda lo, hi, st: np.arange(lo, hi + st / 2, st)
    g = GRID
    area, p = _search(u, w, rng(*g["center_along_km"]), rng(*g["center_dip_km"]), rng(*g["angle_deg"]),
                      rng(*g["semi_axis_km"]), k)
    if p is None:
        return None
    u0, w0, th, a, _ = p
    f = FINE
    area, p = _search(u, w, rng(u0 - 4 * f["center_along_km"], u0 + 4 * f["center_along_km"], f["center_along_km"]),
                      rng(w0 - 4 * f["center_dip_km"], w0 + 4 * f["center_dip_km"], f["center_dip_km"]),
                      rng(th - 4 * f["angle_deg"], th + 4 * f["angle_deg"], f["angle_deg"]),
                      rng(max(f["semi_axis_km"], a - 8 * f["semi_axis_km"]), a + 8 * f["semi_axis_km"], f["semi_axis_km"]), k)
    u0, w0, th, a, b = p
    if b > a:
        a, b, th = b, a, th + 90
    th = (th + 90) % 180 - 90                           # major axis from along strike, + down dip toward the SE
    return dict(center_along_km=u0, center_dip_km=w0, angle_deg=th, a_km=a, b_km=b, length_km=2 * a,
                width_km=2 * b, area_km2=area)


def normalized_radius(e, u, w):
    t = np.radians(e["angle_deg"])
    du, dw = np.asarray(u) - e["center_along_km"], np.asarray(w) - e["center_dip_km"]
    x, y = du * np.cos(t) + dw * np.sin(t), -du * np.sin(t) + dw * np.cos(t)
    return np.sqrt((x / e["a_km"]) ** 2 + (y / e["b_km"]) ** 2)


def bootstrap(r, n=100, seed=1128):
    """Lengths and widths of the ellipse on n resamples of the aftershocks (a few seconds each)."""
    a = r["events"][r["events"].cls == "aftershock"]
    u, w = a.u_km.values, a.w_km.values
    out = []
    for i in range(n):
        j = np.random.default_rng(seed + i).integers(0, len(u), len(u))
        e = ellipse(u[j], w[j])
        if e:
            out.append(e)
    return pd.DataFrame(out)


# ----------------------------------------------------------------------------------------------- stress drop
def stress_drop_elliptical(M0, a_km, b_km, rake_deg, angle_up_deg):
    """Uniform-stress-drop elliptical shear crack (Eshelby 1957; Madariaga 1977, Poisson's ratio 0.25), MPa:
    M0 / (pi a b^2) [cos^2 psi g_par + sin^2 psi g_perp], psi = rake - major-axis angle (both from strike,
    + up dip); a = b gives 7 M0 / (16 a^3)."""
    a, b = max(a_km, b_km) * 1e3, min(a_km, b_km) * 1e3
    r2 = (b / a) ** 2
    k2 = 1.0 - r2
    K, E = ellipk(k2), ellipe(k2)
    if k2 > 1e-8:
        g_par, g_perp = (3 * E + r2 * (K - E) / k2) / 4, (3 * E + (E - r2 * K) / k2) / 4
    else:
        g_par = g_perp = 7 * np.pi / 16
    psi = np.radians(rake_deg - angle_up_deg)
    return float(M0 / (np.pi * a * b ** 2) * (np.cos(psi) ** 2 * g_par + np.sin(psi) ** 2 * g_perp) / 1e6)


def crack_radius_km(mag, dsigma_mpa):
    return (7 * 10 ** (1.5 * np.asarray(mag, float) + 9.05) / (16 * dsigma_mpa * 1e6)) ** (1 / 3) / 1e3


# ----------------------------------------------------------------------------------------------- all of it
def analyse(run_dir=check.RUN_DIR, catalog=check.HERE / "comcat_sequence.csv"):
    cat = pd.read_csv(catalog)
    hyp, cc = _positions(run_dir, cat)
    d = classes(cat, hyp).join(cc, how="inner")          # events with a dt.cc position
    d.index.name = "id"
    h = d.loc[MAINSHOCK]
    P = np.c_[_km(d.lat, d.lon, h.lat, h.lon), d.depth.values - h.depth]
    aft = (d.cls == "aftershock").values
    strike, dip, s, dd, n = plane_fit(P[aft])
    if abs((strike - 137.12 + 180) % 360 - 180) > 90:    # u positive toward the south-east
        s = -s
    d["u_km"], d["w_km"], d["off_km"] = P @ s, P @ dd, P @ n
    e = ellipse(d.u_km.values[aft], d.w_km.values[aft])
    ds = stress_drop_elliptical(NC_MT["M0_Nm"], e["a_km"], e["b_km"], NC_MT["rake_deg"], -e["angle_deg"])
    req = np.sqrt(e["a_km"] * e["b_km"])
    f = d[d.cls == "foreshock"].sort_values("time").copy()
    f["minutes_before"] = -f.hours * 60
    f["dist_hypocenter_km"] = np.sqrt(f.u_km ** 2 + f.w_km ** 2 + f.off_km ** 2)
    f["in_ellipse"] = normalized_radius(e, f.u_km, f.w_km)
    for x, lab in ((3.0, "3MPa"), (ds, "mainshock_dsigma")):
        f[f"radius_km_{lab}"] = crack_radius_km(f["mag"], x)
        f[f"dist_in_radii_{lab}"] = f.dist_hypocenter_km / f[f"radius_km_{lab}"]
    return dict(events=d, hypocenter_depth_km=float(h.depth), plane=dict(strike=round(float(strike), 1), dip=round(dip, 1)),
                aftershocks=int(aft.sum()), ellipse=e,
                hypocenter_in_ellipse=float(normalized_radius(e, 0.0, 0.0)),
                stress_drop_MPa=dict(elliptical=round(ds, 2),
                                     circular_equivalent=round(float(7 * NC_MT["M0_Nm"] / (16 * (req * 1e3) ** 3) / 1e6), 2)),
                foreshocks=f.reset_index()[["id", "time", "minutes_before", "mag", "u_km", "w_km", "dist_hypocenter_km",
                                            "in_ellipse", "radius_km_3MPa", "dist_in_radii_3MPa",
                                            "radius_km_mainshock_dsigma", "dist_in_radii_mainshock_dsigma"]])


def figure(r):
    """Fault-plane view at true scale (aftershocks by time, the ellipse, the foreshocks) and a close-up of the
    hypocenter with the foreshocks' crack radii at 3 MPa (solid) and at the mainshock's stress drop (dashed)."""
    import matplotlib.pyplot as plt
    from matplotlib.colors import LogNorm
    d, e, hdep = r["events"], r["ellipse"], r["hypocenter_depth_km"]
    z = lambda w: hdep + np.asarray(w) * np.sin(np.radians(r["plane"]["dip"]))
    t = np.linspace(0, 2 * np.pi, 200)
    th = np.radians(e["angle_deg"])
    x, y = e["a_km"] * np.cos(t), e["b_km"] * np.sin(t)
    eu, ew = e["center_along_km"] + x * np.cos(th) - y * np.sin(th), e["center_dip_km"] + x * np.sin(th) + y * np.cos(th)
    a, f = d[d.cls == "aftershock"], r["foreshocks"]
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(11, 3.8), gridspec_kw=dict(width_ratios=[2.6, 1.15], wspace=0.42))
    sc = ax.scatter(a.u_km, z(a.w_km), c=a.hours, s=6 + 10 * np.clip(a["mag"], 0, 4) ** 1.5, cmap="viridis",
                    norm=LogNorm(1 / 60, 24 * 8), edgecolor="k", lw=0.3, zorder=3)
    for g in (ax, bx):
        g.plot(eu, z(ew), color="k", lw=1.3, zorder=2)
        g.scatter(f.u_km, z(f.w_km), s=30, color="#E69F00", edgecolor="k", lw=0.5, zorder=5)
        g.plot(0, hdep, marker="*", ms=14, color="#D55E00", mec="k", mew=0.6, zorder=6)
        g.set_aspect("equal"); g.grid(alpha=0.25, lw=0.4)
    ax.set_xlabel("Along strike from the hypocenter (km, + south-east)")
    bx.set_xlabel("Along strike (km)")
    for _, q in f.iterrows():
        bx.add_patch(plt.Circle((q.u_km, z(q.w_km)), q.radius_km_3MPa, fc="#E69F00", alpha=0.2, ec="#E69F00"))
        bx.add_patch(plt.Circle((q.u_km, z(q.w_km)), q.radius_km_mainshock_dsigma, fc="none", ec="#B07000", ls="--"))
    ax.set_xlim(-3, 7.5); ax.set_ylim(8.8, 3.6); ax.set_ylabel("Depth (km)")
    bx.set_xlim(-0.6, 0.9); bx.set_ylim(6.0, 5.2)
    ax.set_title("Aftershocks (color: hours after the mainshock), the aftershock-free ellipse, foreshocks (orange)",
                 fontsize=8)
    bx.set_title(f"Foreshock crack radii, 3 MPa (solid)\nand {r['stress_drop_MPa']['elliptical']:.0f} MPa (dashed)", fontsize=8)
    fig.colorbar(sc, ax=ax, fraction=0.025, pad=0.015, label="Hours after the mainshock")
    return fig
