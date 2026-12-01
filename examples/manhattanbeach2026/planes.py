"""One fault plane or two? The plane test of the Manhattan Beach 2026 example, and its null test.

k-planes (k = 2): split the aftershocks into two groups at random, fit a plane to each (total least squares), move every
event to the nearer plane, repeat until nothing moves; best of 200 random starts by the sum of squared distances.
k = 1 is the single best plane.

Two planes are supported only if the split (i) holds >= 15 events per plane, (ii) at least halves the RMS distance to the
planes, (iii) is stable (each plane's normal within 20 deg, 95 %, over 200 bootstrap resamples of the events, 50 starts
each) and (iv) has planes >= 30 deg apart. Conjugate if, in addition, they meet at 50-90 deg or each lies within 30 deg of
a different USGS Mww nodal plane. Otherwise: one plane (or an unresolved volume).

Null test: NSIM clouds that are one plane - the aftershocks projected onto the single best plane, keeping their positions
in it, scattered off it with the observed RMS (Gaussian) - each split the same way. The split is distinct from one noisy
plane if its RMS ratio is below the 5th percentile of theirs.

Positions: east, north, down (km) from the relocated hypocenter (geometry.positions). The seeds and the order of the random
draws are those of the project analysis this example comes from, so the numbers are reproduced exactly.
"""
from __future__ import annotations

import numpy as np

import geometry as G

SEED, SEED_NULL = 20261129, 20261130


def fit_plane(P):
    c = P.mean(0)
    n = np.linalg.svd(P - c, full_matrices=False)[2][2]
    return c, (n if n[2] <= 0 else -n)                    # upward normal (down is +z)


def kplanes(P, k, starts, rng):
    best = None
    for _ in range(starts):
        lab = rng.integers(0, k, len(P))
        for _ in range(100):
            if min(np.bincount(lab, minlength=k)) < 3:
                break
            fits = [fit_plane(P[lab == j]) for j in range(k)]
            d = np.abs(np.stack([(P - c) @ n for c, n in fits], 1))
            new = d.argmin(1)
            if (new == lab).all():
                break
            lab = new
        if min(np.bincount(lab, minlength=k)) < 3:
            continue
        fits = [fit_plane(P[lab == j]) for j in range(k)]
        ssd = float(sum((((P[lab == j] - c) @ n) ** 2).sum() for j, (c, n) in enumerate(fits)))
        if best is None or ssd < best[0]:
            best = (ssd, lab.copy(), fits)
    return best


def sd(n):
    """Strike, dip (right-hand rule) of an upward normal (east, north, down)."""
    dip = float(np.degrees(np.arccos(abs(n[2]))))
    return (float(np.degrees(np.arctan2(n[0], n[1]))) - 90) % 360, dip


def plane_test(P, rng, nboot=200):
    """The two-plane test. Returns (result dict, labels, one-plane fit, two-plane fit, bootstrap normals)."""
    one = kplanes(P, 1, 1, rng)
    two = kplanes(P, 2, 200, rng)
    # label order fixed: plane A is the one nearer USGS Mww plane 1 (106/48), plane B the other (k-planes returns them in
    # random order; the split, its numbers and the random draws are unchanged by this)
    n1 = G.normal_of(*G.USGS_MWW_1[:2])
    if G.angle_between_planes(two[2][0][1], n1) > G.angle_between_planes(two[2][1][1], n1):
        two = (two[0], 1 - two[1], [two[2][1], two[2][0]])
    rms1, rms2 = np.sqrt(one[0] / len(P)), np.sqrt(two[0] / len(P))
    n_ref = [f[1] for f in two[2]]
    dev, boot = [[], []], [[], []]
    for _ in range(nboot):
        idx = rng.integers(0, len(P), len(P))
        b = kplanes(P[idx], 2, 50, rng)
        if b is None:
            continue
        nb = [f[1] for f in b[2]]
        a0 = G.angle_between_planes(nb[0], n_ref[0]) + G.angle_between_planes(nb[1], n_ref[1])
        a1 = G.angle_between_planes(nb[1], n_ref[0]) + G.angle_between_planes(nb[0], n_ref[1])
        pair = (0, 1) if a0 <= a1 else (1, 0)
        for j in range(2):
            dev[j].append(G.angle_between_planes(nb[pair[j]], n_ref[j]))
            boot[j].append(nb[pair[j]])
    sizes = np.bincount(two[1], minlength=2).tolist()
    between = G.angle_between_planes(*n_ref)
    mww = {"plane 1 (106/48)": G.normal_of(*G.USGS_MWW_1[:2]), "plane 2 (303/43)": G.normal_of(*G.USGS_MWW_2[:2])}
    to_mww = [{k: round(G.angle_between_planes(n, v), 1) for k, v in mww.items()} for n in n_ref]
    wob = [round(float(np.percentile(d, 95)), 1) for d in dev]
    crit = dict(i_each_plane_ge_15=min(sizes) >= 15, ii_rms_halved=bool(rms2 <= 0.5 * rms1),
                iii_stable_95pct_le_20deg=bool(max(wob) <= 20), iv_planes_differ_ge_30deg=bool(between >= 30))
    several = all(crit.values())
    match = (min(to_mww[0].values()) <= 30 and min(to_mww[1].values()) <= 30 and
             min(to_mww[0], key=to_mww[0].get) != min(to_mww[1], key=to_mww[1].get))
    conj = several and (50 <= between <= 90 or match)
    res = dict(n=int(len(P)), one_plane=[round(v, 1) for v in sd(one[2][0][1])], one_plane_rms_km=round(float(rms1), 3),
               two_planes=[dict(strike=round(sd(n)[0], 1), dip=round(sd(n)[1], 1), events=s, normal_wobble_95pct_deg=w, angle_to=t)
                           for n, s, w, t in zip(n_ref, sizes, wob, to_mww)],
               rms_ratio=round(float(rms2 / rms1), 3), angle_between_deg=round(between, 1), criteria=crit,
               verdict="conjugate planes" if conj else "several planes" if several else "one plane (or an unresolved volume)")
    return res, two[1], one, two, boot


def null_ratios(P, one, rms, nsim=500, seed=SEED_NULL):
    """RMS ratios (two planes / one) of nsim synthetic single-plane clouds."""
    c, n = one[2][0]
    Pproj = P - np.outer((P - c) @ n, n)
    out = []
    for s in np.random.SeedSequence(seed).spawn(nsim):
        rng = np.random.default_rng(int(s.generate_state(1)[0]))
        Q = Pproj + np.outer(rng.normal(0.0, rms, len(P)), n)
        o, t = kplanes(Q, 1, 1, rng), kplanes(Q, 2, 200, rng)
        out.append(float(np.sqrt(t[0] / o[0])))
    return np.array(out)


def enu(v):
    return np.asarray(v, float) * np.array([1, 1, -1])


def intersection(two):
    """The line where the two planes meet: unit direction (east, north, up) and its point nearest the hypocenter."""
    (cA, nA), (cB, nB) = two[2]
    a, b = enu(nA), enu(nB)
    L = np.cross(a, b)
    L /= np.linalg.norm(L)
    L = -L if L[0] < 0 else L                           # look along the line toward the east, from the same side every time
    x = np.linalg.solve(np.vstack([a, b, L]), np.array([a @ enu(cA), b @ enu(cB), 0.0]))
    return L, x


def trend_plunge(v):
    v = np.asarray(v, float) / np.linalg.norm(v)
    v = -v if v[2] > 0 else v                           # the downward end
    return round(float(np.degrees(np.arctan2(v[0], v[1])) % 360), 1), round(float(np.degrees(np.arcsin(-v[2]))), 1)


def view_basis(L):
    """Screen axes (east, north, up) for looking along L: up = vertical without its L part, right = L x up."""
    L = np.asarray(L, float) / np.linalg.norm(L)
    up = np.array([0, 0, 1.0]) - L[2] * L
    up /= np.linalg.norm(up)
    return np.cross(L, up), up


def analyse(pos, nsim=500):
    """The plane test on the relocated aftershocks of `pos`, the null test, the groups and the intersection line."""
    aft = pos[(pos.minutes > 0) & ~pos.ms].reset_index(drop=True)
    P = aft[["east", "north", "down"]].values
    res, lab, one, two, boot = plane_test(P, np.random.default_rng(SEED))
    null = null_ratios(P, one, res["one_plane_rms_km"], nsim)
    (cA, nA), (cB, nB) = two[2]
    L, x0 = intersection(two)
    aft["group"] = np.where(lab == 0, "A", "B")
    aft["dist_to_A_km"], aft["dist_to_B_km"] = (P - cA) @ nA, (P - cB) @ nB
    own = np.where(lab == 0, aft.dist_to_A_km, aft.dist_to_B_km)
    other = np.where(lab == 0, aft.dist_to_B_km, aft.dist_to_A_km)
    res.update(null_rms_ratio_5_50_95=[round(float(v), 3) for v in np.percentile(null, [5, 50, 95])],
               null_share_at_or_below_observed=round(float((null <= res["rms_ratio"]).mean()), 4),
               null_verdict=("distinct from one noisy plane" if res["rms_ratio"] < np.percentile(null, 5)
                             else "not distinct from one noisy plane"),
               median_distance_own_other_km=[round(float(np.median(np.abs(own))), 3), round(float(np.median(np.abs(other))), 3)],
               hypocenter_distance_to_A_B_km=[round(float(abs(cA @ nA)), 3), round(float(abs(cB @ nB)), 3)],
               intersection_trend_plunge=list(trend_plunge(L)), intersection_distance_from_hypocenter_km=round(float(np.linalg.norm(x0)), 3))
    return res, aft, one, two, boot, null, L, x0


BURST_KM = 5.0     # snapshot C: a burst of 7 events on 30 Nov, 6.2 km from the hypocenter; the main cloud ends at 4.1 km


def main_cloud(pos, max_km=BURST_KM):
    """The plane test without the aftershocks farther than max_km from the hypocenter (the remote burst of snapshot C):
    the events left out, and the same test on the rest (no null test). Reported, not graded (as in the project analysis)."""
    aft = pos[(pos.minutes > 0) & ~pos.ms]
    dist = np.sqrt(aft.east ** 2 + aft.north ** 2 + aft.down ** 2)
    far, main = aft[dist > max_km], aft[dist <= max_km]
    res = plane_test(main[["east", "north", "down"]].values, np.random.default_rng(SEED))[0]
    out = dict(beyond_km=max_km, events_beyond=int(len(far)),
               beyond_hours_after_mainshock=[round(float(far.minutes.min() / 60), 2), round(float(far.minutes.max() / 60), 2)] if len(far) else None,
               beyond_distance_km=[round(float(dist[dist > max_km].min()), 2), round(float(dist[dist > max_km].max()), 2)] if len(far) else None,
               main_cloud_max_distance_km=round(float(dist[dist <= max_km].max()), 2))
    return out, res
