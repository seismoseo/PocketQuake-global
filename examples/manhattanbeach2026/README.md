# The Manhattan Beach 2026 example

A second example beside the [Pinnacles benchmark](../pinnacles2026/README.md): the 116 USGS ComCat events within
10 km of the Mw 5.01 Manhattan Beach mainshock of 28 November 2026 (ci41581136, 17:30:29.73 UTC, offshore Los
Angeles), from 30 days before it to 14.3 h after it.

Pinnacles is the benchmark: a strike-slip fault on land, with stations on both sides. This example is the other kind of
case:
- **The mainshock is a thrust under the sea.** Both nodal planes dip, and every station lies on the land side (azimuthal
  gap about 125°).
- **Southern California:** picks, stations and waveforms come from SCEDC, with SCSN's routine velocity model.
- **The sequence was still going on.** The run was made on the catalog at 5.6 h (snapshot A, 85 events), then
  extended to 14.3 h (snapshot B, 116 events) with `--augment`.

It shows what the package resolves in such a setting, and what it does not. It also contains an analysis of whether
the aftershocks lie on one fault plane or two (`planes.py`).

## Run it

From the repository root, with the environment and tools of the main README's Install section:

```bash
./examples/manhattanbeach2026.sh                    # dry run: snapshot A, SCSN picks, the 89 stations, the plan
CORES=2 ./examples/manhattanbeach2026.sh apply      # download and the whole chain on snapshot A (85 events)
./examples/manhattanbeach2026.sh augment            # dry run of the augmentation: the 31 events added in snapshot B
CORES=2 ./examples/manhattanbeach2026.sh augment apply   # add them (--augment): the reference run
python examples/manhattanbeach2026/check.py         # this run's numbers beside the reference values
python examples/manhattanbeach2026/figure.py        # the three figures below, into work/manhattanbeach2026a/
```

Or open [`manhattanbeach2026.ipynb`](manhattanbeach2026.ipynb) from this folder: the same numbers and figures in
one notebook, through the same functions.

**Needs:**
- a GPU that PyTorch can use;
- network access to SCEDC;
- about 225 GB of disk, mostly the trace cache (210 GB), as for Pinnacles.

**Run times of the reference run:**
- the first run took 4 h 3 min;
- the augmentation took 5 h 24 min, 3 h 38 min of it the location bootstrap, which slows steeply with the number of
  events.

Both used 2 workers on a GPU shared with other jobs.

**The augmentation** downloads and picks only the new events. The 85 events of snapshot A keep their picks, and
their HYPOINVERSE solutions and cross-correlation data came out identical. It then re-runs HYPOINVERSE, HypoDD, the
mechanisms, the bootstrap and the notebook over all 116 events, overwriting the previous results (main README, Use).
The cluster name ends in `a` because the cluster was created for snapshot A; an augmentation keeps the name.

## The files

| file | what it is |
|---|---|
| [`../manhattanbeach2026.sh`](../manhattanbeach2026.sh) | the run and the augmentation: every setting of the example in one place |
| `comcat_sequence.csv` (+ `.request.json`) | snapshot A: ComCat's export at 5.6 h, kept unchanged |
| `comcat_sequence_b.csv` (+ `.request.json`) | snapshot B: the same search at 14.3 h, kept unchanged |
| `scsn_hk.csv` | SCSN's routine 1-D velocity model (Hadley-Kanamori; Hutton et al. 2010, Table 5): layer tops 0, 5.5, 16, 32 km; Vp 5.5, 6.3, 6.7, 7.8 km/s; used with Vp/Vs 1.73 and no station delays, as SCSN does |
| `moment_tensors.csv` (+ `.request.json`) | the moment tensors posted in ComCat for the catalog's events: USGS Mww and Mwr, SCSN's TMTS (5 events) |
| `manhattanbeach2026.ipynb` | the numbers and figures in one notebook (committed as executed on the reference run) |
| `manhattanbeach2026_relocated.csv` | **the relocated catalog** of the reference run, one row per ComCat event: ready to download (below) |
| `reference.json` | the reference values that `check.py` prints beside a run's own |
| `check.py` | the numbers of a run (and `--write-catalog`, the relocated catalog): picks against SCSN's analyst picks, located events, depths against SCSN's catalog, mechanisms, the dip test across both USGS nodal planes, one plane or two, the sequence on the fault plane |
| `geometry.py` | positions from the relocated hypocenter, plane coordinates, the dip test, moment tensors drawn in map view or in a vertical section |
| `planes.py` | one fault plane or two: k-planes, the stability test, the null test, the planes' intersection line |
| `figure.py` | the three figures |

Each `.request.json` records where its file came from (URL or query), when it was retrieved, and its SHA-256.

## Which nodal plane

The USGS Mww moment tensor (106/48/78) has two nodal planes: plane 1, 106/48, dipping SSW, and plane 2, 303/43,
dipping NE. In the vertical section across each plane's strike, `check.py` fits a line through the 104 relocated
aftershocks and asks which way it dips.
- **Across plane 2, the aftershocks deepen toward the NE** at 12.1° (95 %: 5.1–18.1° over 1,000 resamples of the
  events). Plane 2's dip direction is seen, but not its 43° dip.
- **Across plane 1, they do not deepen toward the SSW** (−9.5°, 95 %: −19.1 to 1.3°).
- **Distances:** 80 of the 104 aftershocks lie within 0.5 km of plane 2 through the hypocenter, only 15 within
  0.5 km of plane 1.

So when one plane is asked for, the aftershocks favor plane 2. The best single plane through them is gentler still,
317/10.

## One fault plane or two

The single best plane leaves the aftershocks scattered 261 m (RMS) about it, which is more than the location errors
(50–70 m). So `planes.py` asks whether two planes describe them better.

**How the planes are found (k-planes).**
1. Split the aftershocks into two groups at random.
2. Fit a plane to each group (total least squares).
3. Move every event to the plane it is nearer to, and repeat until no event moves.
4. Do this from 200 random starts and keep the split with the smallest sum of squared distances.

**When it counts as two planes.** All four must hold:
- at least 15 events per plane;
- the RMS distance at most half the single plane's;
- each plane's orientation within 20° (95 %) over 200 resamples of the events;
- the planes at least 30° apart.

They count as **conjugate** if each lies within 30° of a *different* USGS nodal plane (or they meet at 50–90°).

**Null test.** Two planes always fit better than one. So 500 clouds are built that *are* one plane: the aftershocks
projected onto the best single plane, keeping their positions within it, then scattered off it with the observed
thickness (Gaussian, RMS 261 m). Each is split the same way. The real split counts as distinct from one noisy plane if
its RMS ratio is below the 5th percentile of the 500.

**Result:**

| | |
|---|---|
| plane A | 100/22, 60 aftershocks; 26° from USGS Mww plane 1 (106/48, SSW) |
| plane B | 319/30, 44 aftershocks; 16° from USGS Mww plane 2 (303/43, NE) |
| RMS ratio, two planes / one | 0.455 (single-plane clouds: 0.535–0.616, 5–95 %; none of 500 as low) |
| stability (95 % of resamples) | 4° and 15° |
| angle between the planes | 49.5° |
| verdict | **conjugate planes**, distinct from one noisy plane |

![The two-plane split: map, the planes edge-on along their intersection line, distances, poles, null test](../../docs/images/manhattanbeach2026_planes.png)

**`manhattanbeach2026_planes.png`:**
- (a) Map with the two groups; each plane is drawn as its strike line, with a dip tick.
- (b) **The view along the line where the two planes meet** (trending 123°, plunging 9°). From there both planes are
  edge-on: each group lines up along its own plane, and the planes cross in an X. Plane A dips SSW and plane B dips
  NNE.
- (c) Each aftershock's distance to both planes. The events lie a median 74 m from their own plane, about the
  location error, and 397 m from the other.
- (d) The planes' poles with their 200 bootstrap orientations, next to the poles of the USGS Mww planes.
- (e) The null test: single-plane clouds (gray) never split as well as the real one (vermilion).

**Reading.**
- **Two crossing planes.** The aftershocks of the first 14 hours lie on two planes, oriented like the two nodal planes
  of the USGS moment tensor, but gentler: 22° and 30°, against 48° and 43°.
- **The mainshock started on plane B,** the NE-dipping one. The hypocenter lies 0.18 km from plane B and 0.81 km from
  plane A. Plane B is also the plane the aftershocks favor when only one is fitted (above).
- **Plane A** is a second, SSW-dipping structure. It lies above and west of the hypocenter and meets plane B about
  0.9 km from it.
- **One noisy plane does not produce such a split.**

**What it does not decide:**
- **A bending fault.** A single fault whose dip changes along strike or with depth could also split into two
  plane-like groups. The null test only rules out one flat, noisy plane.
- **The near-station relocation.** Relocated with the stations within 30 km only (a HypoDD re-run outside this
  example), the same X appears, but plane A's orientation is not stable (28°).
- **Later aftershocks.** With more of them (a later snapshot, added with `--augment`), the split may sharpen or fade.

On snapshot A (73 aftershocks), the same kind of split was suggestive but unstable (found in the project analysis
this example comes from; the scripts here reproduce snapshot B only). So the second plane emerged as the sequence
grew.

## The other figures

![Map with the moment tensors, and the section looking WNW along the strike of USGS Mww plane 2](../../docs/images/manhattanbeach2026.png)

**`manhattanbeach2026.png`.** (a) Map, in km from the relocated hypocenter (star), with the five moment tensors as
lower-hemisphere beachballs. (b) The true-scale section A–A′, looking WNW along the strike of plane 2.
- **The planes form an X.** Plane 2 (green), dipping NE, goes down to the right; plane 1 (purple, dashed), dipping SSW,
  goes down to the left. Plane 1's strike is 17° off the section, so its trace moves along strike; the band shows
  where it lies over the cloud's length. Dotted: the plane fitted to the aftershocks.
- **The beachballs are drawn as seen in this section** (the hemisphere behind it), so their nodal lines run parallel
  to the X.
- **Error bars** are HypoDD's 95 % bootstrap errors.

![The sequence on USGS Mww plane 2, seen face-on from the hanging wall, with time windows](../../docs/images/manhattanbeach2026_plane2.png)

**`manhattanbeach2026_plane2.png`.** The sequence on plane 2, seen face-on from the hanging wall (from the NNE,
above). Along strike to the right is WNW, and up is up-dip (shallower).
- (a) Every event projected onto the plane. Filled symbols lie within 0.5 km of it, open ones farther. Shaded circles
  are crack sizes at 3 MPa for M ≥ 3; the dashed circle is the mainshock's, for scale. The arrow is the hanging
  wall's slip from the USGS Mww rake.
- (b) Edge-on view: the distance from the plane.
- (c–g) Five time windows, earlier events in gray.
- (h, i) Position along strike and up-dip against time.

**What the figures show:**
- **On plane 2:** 96 of the 104 aftershocks lie up-dip (shallower) of the hypocenter, and 83 within the mainshock's
  3-MPa crack radius (1.82 km).
- **The foreshocks** (6 relocated) all lie up-dip of the hypocenter, within 0.42 km of it.
- **The first 10 minutes** (5 relocated aftershocks) lie a median 1.38 km from the hypocenter, the later ones
  1.19 km.

## Results of the reference run

| | result |
|---|---|
| P picks against SCSN's analysts (343 pairs) | median 0.022 s; 80.8 % within 0.1 s (Pinnacles: 93.8 %): 97.4 % of the 155 SCSN labels impulsive, 67.0 % of the 188 it labels emergent |
| S picks (259 pairs) | median 0.108 s; 48.6 % within 0.1 s (246 of the 259 labelled emergent) |
| located | HYPOINVERSE 116 of 116 (median RMS 0.35 s); HypoDD dt.ct 112, dt.cc 111 |
| depth against SCSN's catalog (111 events) | 4.18 km deeper (median 16.4 against 12.2 km); 0.52 km west, 1.36 km south |
| mechanisms | 109 events, none of quality A or B; the mainshock's (342/82/−168, gap 125°) is 84° from the USGS Mww |
| fault plane | see Which nodal plane and One fault plane or two above |

SCSN had reviewed none of the 31 events added in snapshot B, so the pick comparison is that of snapshot A's events.

## What this example shows about the package

- **Pick timing:** where SCSN's analysts call the onset impulsive, PhaseNet+ agrees with them closely (97.4 % within
  0.1 s; Pinnacles overall: 93.8 %). Where they call it emergent, which here is most P and nearly all S picks, it
  agrees much less often (67.0 % for P).
- **Mechanisms are not resolved by first motions** when all stations lie on one side. SKHASH marks every mechanism
  quality D (its rule: azimuthal gap > 90°), and the mainshock's preferred solution is 84° from the USGS Mww. Use the
  moment tensors (`moment_tensors.csv`) for this sequence.
- **The depths are 4.2 km deeper than SCSN's.** Compare relative positions, as the figures do.
- **`--augment` extends a run without re-picking it.** A growing sequence can be followed snapshot by snapshot.

**Found with the same run outside this example** (its scripts do not reproduce these):
- **The depth offset comes from how S is weighted.** The package weights S picks like P picks. HYPOINVERSE re-runs as
  here showed:
  - SCSN's own picks give the same deep depths;
  - P picks alone give about 12 km;
  - S weighted at SCSN's ratio (about 0.3 of P) brings both pick sets within 0.6–0.8 km of SCSN's depths.
- **SCSN's automatic first-motion solutions** are 13–58° from the moment tensors of the same events.
- **The dip depends on the data.** With stations within 30 km only, HypoDD's aftershock cloud dips 26° toward the NE
  instead of 12°.

## The relocated catalog: `manhattanbeach2026_relocated.csv`

For a quick look without running anything: the reference run's locations, one row per ComCat event, with blanks where
an event was not located.

| columns | what they hold |
|---|---|
| `event`, `time`, `magnitude`, `magnitude_type` | the ComCat event id, origin time (UTC) and magnitude |
| `comcat_latitude`, `comcat_longitude`, `comcat_depth_km` | the network's own location, as in ComCat |
| `hypoinverse_*` | the absolute location from PocketQuake-global's picks: origin time, latitude, longitude, depth (km), RMS residual (s) |
| `dtct_*` | the HypoDD relocation from catalog differential times: origin time, latitude, longitude, depth (km), and the bootstrap 95 % half-widths east, north and in depth (m) |
| `dtcc_*` | the same for the relocation with waveform cross-correlation, the one the figures use |

- **Snapshot B, 116 events, to 14.3 h after the mainshock:** 116 located by HYPOINVERSE, 112 relocated from catalog
  differences (dt.ct) and 111 with cross-correlation (dt.cc). The median 95 % half-widths for dt.cc are 137 m east,
  96 m north and 127 m in depth.
- **Absolute depths are about 4.2 km deeper than SCSN's,** because S picks are weighted like P picks (see "What this
  example shows about the package"). Relative positions are the strong part.
- **The errors are relative errors** from 1,000 bootstrap replicas with the velocity model and damping held fixed. With
  every station on the land side they are larger than for Pinnacles. PocketQuake's own maps hide events whose 95 %
  error exceeds 100 m; this file lists every event with its errors, so a reader can choose a cutoff.
- **For later aftershocks,** augment the run with a newer catalog and write the file again (`check.py --write-catalog`).

`python examples/manhattanbeach2026/check.py --write-catalog` writes the same file from your own run. `check.py` compares the
committed file with the run (group `relocated_catalog`: events located; the largest dt.cc difference from the file,
0 m for the reference run).

## Reading `check.py`

One line per quantity: its value in this run and in the reference run (`reference.json`).

The reference run:
- **snapshot A:** PocketQuake-global v0.3.2 plus the SCEDC fixes released as v0.3.3, with PocketQuake v1.18.0, from an
  empty folder on 2026-11-29;
- **augmented to snapshot B:** the same day, with PocketQuake-global's `--augment` and PocketQuake v1.18.1;
- **hardware:** PyTorch 2.11 and CUDA 12.8 on an NVIDIA RTX PRO 6000 Blackwell.

The cluster settings that `examples/manhattanbeach2026.sh` prints are identical to that run's.

| group | quantities |
|---|---|
| `picks_P`, `picks_S` | PhaseNet+ against SCSN's analyst picks at the same station and phase: pairs, median absolute difference (s), share within 0.1 s; pairs and share within 0.1 s where SCSN labels the onset impulsive or emergent |
| `located` | events in the catalog, located by HYPOINVERSE, relocated by HypoDD (dt.ct, dt.cc); HYPOINVERSE's median RMS |
| `depth` | the dt.cc relocation against SCSN's catalog on the same events: median offset east, north, down (km); median depths |
| `mechanisms` | SKHASH: events, quality A or B; the mainshock's mechanism, quality, azimuthal gap, Kagan angles to the USGS Mww and SCSN TMTS moment tensors |
| `fault_plane` | for each USGS Mww plane: the apparent dip of the aftershocks across its strike (+ = toward the plane's dip direction) with its 95 % range and the share of resamples dipping that way, median distance from the plane, aftershocks within 0.5 km of it and on its hanging-wall side; the free plane and its angles to both |
| `planes` | the single best plane and its RMS (m); planes A and B (strike, dip, events); the RMS ratio; the stability (95 % of resamples); the angle between the planes and from each to the nearest USGS Mww plane; the verdict; the null test (5th, 50th, 95th percentiles of the single-plane ratios, verdict); the median distance of the events to their own and to the other plane (m); the hypocenter's distance to A and B; the intersection line (trend, plunge; distance from the hypocenter) |
| `on_plane2` | on plane 2: the foreshocks (number, farthest from the hypocenter, up-dip of it); aftershocks up-dip of the hypocenter, the mainshock's crack radius at 3 MPa and the aftershocks within it, the median distance of the first 10 minutes and of the rest |

As for Pinnacles, another PyTorch build or GPU can change a few picks, and the numbers with them. So can a rerun in a
folder used before (main README, Known limitations).

## References

Hutton, K., Woessner, J., & Hauksson, E. (2010). Earthquake monitoring in southern California for seventy-seven
years (1932–2008). *Bulletin of the Seismological Society of America*, 100(2), 423–446.
