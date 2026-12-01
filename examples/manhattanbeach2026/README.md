# The Manhattan Beach 2026 example

A second example beside the [Pinnacles benchmark](../pinnacles2026/README.md): the USGS ComCat events within 10 km of
the Mw 5.01 Manhattan Beach mainshock of 28 November 2026 (ci41581136, 17:30:29.73 UTC, offshore Los Angeles), from 30
days before it to 2.0 days after it: 164 events in ComCat's export of 1 December, 165 in the run.

Pinnacles is the benchmark: a strike-slip fault on land, with stations on both sides. This example is the other kind of
case:
- **The mainshock is a thrust under the sea.** Both nodal planes dip, and every station lies on the land side (azimuthal
  gap about 125°).
- **Southern California:** picks, stations and waveforms come from SCEDC, with SCSN's routine velocity model.
- **The sequence was still going on.** The run was made on the catalog at 5.6 h (snapshot A, 85 events), then
  extended with `--augment` to 14.3 h (snapshot B, 116 events) and to 2.0 days (snapshot C, 165 events).

It shows what the package resolves in such a setting, and what it does not. It also contains an analysis of whether
the aftershocks lie on one fault plane or two (`planes.py`).

## Run it

From the repository root, with the environment and tools of the main README's Install section:

```bash
./examples/manhattanbeach2026.sh                    # dry run: snapshot A, SCSN picks, the 89 stations, the plan
CORES=2 ./examples/manhattanbeach2026.sh apply      # download and the whole chain on snapshot A (85 events)
./examples/manhattanbeach2026.sh augment            # dry run of the augmentation: the 31 events added in snapshot B
CORES=2 ./examples/manhattanbeach2026.sh augment apply   # add them (--augment)
./examples/manhattanbeach2026.sh augment c          # dry run of the second augmentation: the 49 events added in C
CORES=6 ./examples/manhattanbeach2026.sh augment c apply # add them: the reference run
python examples/manhattanbeach2026/check.py         # this run's numbers beside the reference values
python examples/manhattanbeach2026/figure.py        # the three figures below, into work/manhattanbeach2026a/
```

Or open [`manhattanbeach2026.ipynb`](manhattanbeach2026.ipynb) from this folder: the same numbers and figures in
one notebook, through the same functions.

**Needs:**
- a GPU that PyTorch can use;
- network access to SCEDC;
- about 225 GB of disk after snapshot A, mostly the trace cache (210 GB), as for Pinnacles. The cache grows with every
  augmentation: 316 GB after snapshot C in the reference run. Delete
  `pipeline/runs/manhattanbeach2026a/wf_interp_cache/` when the run is final.

**Run times of the reference run,** on a GPU shared with other jobs:
- the first run took 4 h 3 min (2 workers);
- the augmentation to B took 5 h 24 min (2 workers), 3 h 38 min of it the location bootstrap, which slows steeply
  with the number of events;
- the augmentation to C took 4 h 51 min (6 workers), 2 h 38 min of it the bootstrap.

**The augmentation** downloads and picks only the new events. The events already in the run keep their picks, and
their HYPOINVERSE solutions and cross-correlation data came out identical (85 of 85 at B, 116 of 116 at C). It then
re-runs HYPOINVERSE, HypoDD, the mechanisms, the bootstrap and the notebook over all the events, overwriting the
previous results (main README, Use). An event that ComCat deletes later stays in the run (an augmentation only adds):
at C that is ci41582360, a small automatic event of B. The cluster name ends in `a` because the cluster was created
for snapshot A; an augmentation keeps the name.

## The files

| file | what it is |
|---|---|
| [`../manhattanbeach2026.sh`](../manhattanbeach2026.sh) | the run and the augmentation: every setting of the example in one place |
| `comcat_sequence.csv` (+ `.request.json`) | snapshot A: ComCat's export at 5.6 h, kept unchanged |
| `comcat_sequence_b.csv` (+ `.request.json`) | snapshot B: the same search at 14.3 h, kept unchanged |
| `comcat_sequence_c.csv` (+ `.request.json`) | snapshot C: the same search on 1 December (2.0 days), kept unchanged |
| `scsn_hk.csv` | SCSN's routine 1-D velocity model (Hadley-Kanamori; Hutton et al. 2010, Table 5): layer tops 0, 5.5, 16, 32 km; Vp 5.5, 6.3, 6.7, 7.8 km/s; used with Vp/Vs 1.73 and no station delays, as SCSN does |
| `moment_tensors.csv` (+ `.request.json`) | the moment tensors posted in ComCat for the catalog's events: USGS Mww and Mwr, SCSN's TMTS (11 solutions, 6 events) |
| `manhattanbeach2026.ipynb` | the numbers and figures in one notebook (committed as executed on the reference run) |
| `manhattanbeach2026_relocated.csv` | **the relocated catalog** of the reference run, one row per ComCat event: ready to download (below) |
| `reference.json` | the reference values that `check.py` prints beside a run's own |
| `check.py` | the numbers of a run (and `--write-catalog`, the relocated catalog): picks against SCSN's analyst picks, located events, depths against SCSN's catalog, mechanisms, the dip test across both USGS nodal planes, one plane or two (with and without the remote burst), the sequence on the fault plane |
| `geometry.py` | positions from the relocated hypocenter, plane coordinates, the dip test, moment tensors drawn in map view or in a vertical section |
| `planes.py` | one fault plane or two: k-planes, the stability test, the null test, the planes' intersection line; the same without the aftershocks beyond 5 km |
| `figure.py` | the three figures |

Each `.request.json` records where its file came from (URL or query), when it was retrieved, and its SHA-256.

## The burst of 30 November

Snapshot C brought 49 new events, none large: the largest is an M 3.55. The notable new feature is small events at a
new place. On 30 November, 40–43 h after the mainshock, **seven events of M 1.4–2.5 occurred 6.2 km from the
relocated hypocenter**, about 5 km ENE of the mainshock (ComCat: 3.8–4.9 km east) and 1.4 km shallower, near the
coast. The main aftershock cloud ends at 4.1 km. HypoDD relocated them in the same cluster as the rest, tied by
catalog and cross-correlation differential times, so their offset is measured, not assumed. Six of the seven were
still automatic in ComCat. Whether the burst was triggered by the mainshock or is independent, and whether it grows,
needs a later snapshot.

The burst matters below: a straight line or a plane through all the aftershocks bends toward these seven events.

## Which nodal plane

The USGS Mww moment tensor (106/48/78) has two nodal planes: plane 1, 106/48, dipping SSW, and plane 2, 303/43,
dipping NE. In the vertical section across each plane's strike, `check.py` fits a line through the relocated
aftershocks and asks which way it dips.

| | snapshot B (104 aftershocks) | snapshot C (152 aftershocks) |
|---|---|---|
| across plane 2: deeper toward the NE | 12.1° (95 %: 5.1 to 18.1°) | −3.9° (−6.7 to 2.8°) |
| across plane 1: deeper toward the SSW | −9.5° (−19.1 to 1.3°) | 4.6° (−4.6 to 9.1°) |
| within 0.5 km of plane 2 / plane 1 | 80 / 15 | 111 / 23 |
| median distance from plane 2 / plane 1 | 0.23 / 0.82 km | 0.26 / 0.83 km |

- **On B the aftershocks deepen toward the NE,** plane 2's dip direction, though not at its 43° dip.
- **On C the line is flat,** because the burst lies 4.5 km out along these sections and 1.4 km shallower. B's events
  alone, at their positions in C's relocation, still deepen toward the NE at 12.5° (project analysis).
- **The aftershocks lie much closer to plane 2 than to plane 1** on both snapshots, so the figures use plane 2 as the
  fault plane. The best single plane through all of C's aftershocks is nearly flat, 142/3 (B: 317/10).

## One fault plane or two

The single best plane leaves the aftershocks scattered 339 m (RMS) about it (B: 261 m), more than the location errors.
So `planes.py` asks whether two planes describe them better.

**How the planes are found (k-planes).**
1. Split the aftershocks into two groups at random.
2. Fit a plane to each group (total least squares).
3. Move every event to the plane it is nearer to, and repeat until no event moves.
4. Do this from 200 random starts and keep the split with the smallest sum of squared distances.

Plane A is the one nearer USGS Mww plane 1, plane B the other.

**When it counts as two planes.** All four must hold:
- at least 15 events per plane;
- the RMS distance at most half the single plane's;
- each plane's orientation within 20° (95 %) over 200 resamples of the events;
- the planes at least 30° apart.

They count as **conjugate** if each lies within 30° of a *different* USGS nodal plane (or they meet at 50–90°).

**Null test.** Two planes always fit better than one. So 500 clouds are built that *are* one plane: the aftershocks
projected onto the best single plane, keeping their positions within it, then scattered off it with the observed
thickness (Gaussian, the single plane's RMS). Each is split the same way. The real split counts as distinct from one
noisy plane if its RMS ratio is below the 5th percentile of the 500.

**Result:**

| | snapshot B (104 aftershocks) | snapshot C (152) | C without the burst (145) |
|---|---|---|---|
| plane A | 100/22 (60 events) | 94/18 (82) | 97/20 (74) |
| plane B | 319/30 (44 events) | 308/18 (70) | 307/18 (71) |
| RMS ratio, two planes / one | 0.455 | 0.382 | 0.54 |
| single-plane clouds (5–95 %) | 0.535–0.616 | 0.549–0.620 | — |
| stability (95 % of resamples) | 4° and 15° | 7° and 5° | 32° and 8° |
| angle between the planes | 49.5° | 34.6° | 37.2° |
| verdict | **conjugate planes** | **several planes** | one plane (or an unresolved volume) |

![The two-plane split: map, the planes edge-on along their intersection line, distances, poles, null test](../../docs/images/manhattanbeach2026_planes.png)

**`manhattanbeach2026_planes.png`** (snapshot C; panels note the events beyond their frames, the burst among them):
- (a) Map with the two groups; each plane is drawn as its strike line, with a dip tick.
- (b) **The view along the line where the two planes meet** (trending 111°, plunging 5°). From there both planes are
  edge-on: each group lines up along its own plane, and the planes cross in an X. Plane A dips S and plane B dips NE.
- (c) Each aftershock's distance to both planes. The events lie a median 66 m from their own plane and 314 m from
  the other.
- (d) The planes' poles with their 200 bootstrap orientations, next to the poles of the USGS Mww planes.
- (e) The null test: single-plane clouds (gray) never split as well as the real one (vermilion).

**Reading.**
- **On snapshot B the aftershocks of the first 14 hours split into two crossing planes,** oriented like the two nodal
  planes of the moment tensor but gentler (22° and 30°, against 48° and 43°), and the mainshock started on the
  NE-dipping one.
- **With two days of aftershocks (C) that picture fades.** The split still passes the four criteria, but only because
  the burst anchors one group; it is no longer conjugate (35° apart). Without the burst, the main cloud does not
  split: the RMS ratio stays above 0.5 and plane A's orientation is not stable. B's events alone still give B's two
  planes (project analysis); the events added after B fill the space between them.
- **What holds** on A, B and C is a gently dipping cloud close to the NE-dipping nodal plane, with the mainshock on
  it (0.15 km from plane B on C).

**What it does not decide:**
- **A bending fault.** A single fault whose dip changes along strike or with depth could also split into two
  plane-like groups. The null test only rules out one flat, noisy plane.
- **The burst's nature.** Seven events, mostly automatic in ComCat; a later snapshot will show more.

The split was first seen on snapshot A (73 aftershocks), suggestive but unstable (project analysis); it emerged on B
and faded on C. That is why a growing sequence is worth following snapshot by snapshot.

## The other figures

![Map with the moment tensors, and the section looking WNW along the strike of USGS Mww plane 2](../../docs/images/manhattanbeach2026.png)

**`manhattanbeach2026.png`.** (a) Map, in km from the relocated hypocenter (star), with the six moment tensors as
lower-hemisphere beachballs (one per event; the burst is at the right edge, near the coast). (b) The true-scale section A–A′, looking WNW along the strike of plane 2.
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
- **On plane 2:** 129 of the 152 aftershocks lie up-dip (shallower) of the hypocenter, and 109 within the mainshock's
  3-MPa crack radius (1.82 km).
- **The foreshocks** (6 relocated) all lie up-dip of the hypocenter, within 0.40 km of it.
- **The first 10 minutes** (5 relocated aftershocks) lie a median 1.43 km from the hypocenter, the later ones
  1.19 km. The burst of 30 November shows at the lower left of the last windows, far off the plane.

## Results of the reference run

| | result |
|---|---|
| P picks against SCSN's analysts (681 pairs) | median 0.022 s; 83.4 % within 0.1 s (Pinnacles: 93.8 %): 98.2 % of the 285 SCSN labels impulsive, 72.7 % of the 396 it labels emergent |
| S picks (599 pairs) | median 0.088 s; 53.3 % within 0.1 s (571 of the 599 labelled emergent) |
| located | HYPOINVERSE 165 of 165 (median RMS 0.35 s); HypoDD dt.ct 162, dt.cc 159 |
| depth against SCSN's catalog (159 events) | 4.14 km deeper (median 16.3 against 12.0 km); 0.29 km west, 1.29 km south |
| mechanisms | 157 events, none of quality A or B; the mainshock's (342/82/−168, gap 125°) is 84° from the USGS Mww |
| fault plane | see Which nodal plane and One fault plane or two above |

The pick comparison covers the events SCSN's analysts had reviewed by 1 December (25 events).

## What this example shows about the package

- **Pick timing:** where SCSN's analysts call the onset impulsive, PhaseNet+ agrees with them closely (97.4 % within
  0.1 s; Pinnacles overall: 93.8 %). Where they call it emergent, which here is most P and nearly all S picks, it
  agrees much less often (72.7 % for P).
- **Mechanisms are not resolved by first motions** when all stations lie on one side. SKHASH marks every mechanism
  quality D (its rule: azimuthal gap > 90°), and the mainshock's preferred solution is 84° from the USGS Mww. Use the
  moment tensors (`moment_tensors.csv`) for this sequence.
- **The depths are 4.1 km deeper than SCSN's.** Compare relative positions, as the figures do.
- **`--augment` extends a run without re-picking it.** A growing sequence can be followed snapshot by snapshot, and
  here the second augmentation changed the reading (One fault plane or two).

**Found with the same run outside this example** (its scripts do not reproduce these):
- **The depth offset comes from how S is weighted.** The package weights S picks like P picks. HYPOINVERSE re-runs as
  here showed:
  - SCSN's own picks give the same deep depths;
  - P picks alone give about 12 km;
  - S weighted at SCSN's ratio (about 0.3 of P) brings both pick sets within 0.6–0.8 km of SCSN's depths.
- **SCSN's automatic first-motion solutions** are 7–58° from the moment tensors of the same events.
- **The dip depends on the data.** On snapshot B, with stations within 30 km only, HypoDD's aftershock cloud dipped 26°
  toward the NE instead of 12°.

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

- **Snapshot C, 165 events, to 2.0 days after the mainshock:** 165 located by HYPOINVERSE, 162 relocated from catalog
  differences (dt.ct) and 159 with cross-correlation (dt.cc). The median 95 % half-widths for dt.cc are 81 m east,
  65 m north and 92 m in depth. The package computed them with HypoDD's LSQR solver (its SVD probe was over its time
  limit); snapshot B's, from SVD, were 137, 96 and 127 m, so the two are not like for like.
- **The file has one row more than ComCat's export of 1 December:** ci41582360, an event of snapshot B that ComCat
  deleted later; the run keeps it (an augmentation only adds).
- **Absolute depths are about 4.1 km deeper than SCSN's,** because S picks are weighted like P picks (see "What this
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
- **augmented to snapshot C:** on 2026-12-01, with PocketQuake-global d2a85f7, PocketQuake c5813a8 and 6 workers;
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
| `main_cloud` | the same split without the aftershocks farther than 5 km from the hypocenter: the events left out (number, hours after the mainshock, distances), the farthest of the rest, planes A and B, the RMS ratio, the stability, the angle between the planes, the verdict |
| `on_plane2` | on plane 2: the foreshocks (number, farthest from the hypocenter, up-dip of it); aftershocks up-dip of the hypocenter, the mainshock's crack radius at 3 MPa and the aftershocks within it, the median distance of the first 10 minutes and of the rest |

As for Pinnacles, another PyTorch build or GPU can change a few picks, and the numbers with them. So can a rerun in a
folder used before (main README, Known limitations).

## References

Hutton, K., Woessner, J., & Hauksson, E. (2010). Earthquake monitoring in southern California for seventy-seven
years (1932–2008). *Bulletin of the Seismological Society of America*, 100(2), 423–446.
