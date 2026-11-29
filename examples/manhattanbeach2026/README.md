# The Manhattan Beach 2026 example

A second example beside the [Pinnacles benchmark](../pinnacles2026/README.md): the 85 USGS ComCat events
within 10 km of the Mw 5.01 Manhattan Beach mainshock of 28 November 2026 (ci41581136, 17:30:29.73 UTC,
offshore Los Angeles), from 30 days before it to 5.6 h after it.

Pinnacles is the benchmark: a strike-slip fault on land, with stations on both sides. This example is the other
kind of case:
- **The mainshock is a thrust under the sea.** Both nodal planes dip, and every station lies on the land side (azimuthal
  gap about 125°).
- **Southern California:** picks, stations and waveforms come from SCEDC, with SCSN's routine velocity model.

It shows what the package resolves in such a setting, and what it does not.

## Run it

From the repository root, with the environment and tools of the main README's Install section:

```bash
./examples/manhattanbeach2026.sh                    # dry run: catalog, SCSN picks, the 89 stations, the plan
CORES=2 ./examples/manhattanbeach2026.sh apply      # download and the whole chain
python examples/manhattanbeach2026/check.py         # this run's numbers beside the reference values
python examples/manhattanbeach2026/figure.py        # the two figures below, into work/manhattanbeach2026a/
```

Or open [`manhattanbeach2026.ipynb`](manhattanbeach2026.ipynb) from this folder: the same numbers and
figures in one notebook, through the same functions.

Needs: a GPU that PyTorch can use, network access to SCEDC, about 160 GB of disk (mostly the trace cache,
as for Pinnacles). The reference run took 4 h 3 min, with 2 workers on a GPU shared with other jobs. The
cluster name ends in `a` (snapshot A): the sequence was still going on when the catalog was frozen.

## The files

| file | what it is |
|---|---|
| [`../manhattanbeach2026.sh`](../manhattanbeach2026.sh) | the run: every setting of the example in one place |
| `comcat_sequence.csv` (+ `.request.json`) | the catalog: ComCat's export, kept unchanged |
| `scsn_hk.csv` | SCSN's routine 1-D velocity model (Hadley-Kanamori; Hutton et al. 2010, Table 5): layer tops 0, 5.5, 16, 32 km; Vp 5.5, 6.3, 6.7, 7.8 km/s; used with Vp/Vs 1.73 and no station delays, as SCSN does |
| `moment_tensors.csv` (+ `.request.json`) | the moment tensors posted in ComCat for the catalog's events: USGS Mww and Mwr, SCSN's TMTS |
| `manhattanbeach2026.ipynb` | the numbers and figures in one notebook (committed as executed on the reference run) |
| `reference.json` | the reference values that `check.py` prints beside a run's own |
| `check.py` | the numbers of a run: picks against SCSN's analyst picks, located events, depths against SCSN's catalog, mechanisms, the dip test across both USGS nodal planes, the sequence on the fault plane |
| `geometry.py` | positions from the relocated hypocenter, plane coordinates, the dip test, moment tensors drawn in map view or in a vertical section |
| `figure.py` | the two figures |

Each `.request.json` records where its file came from (URL or query), when it was retrieved, and its
SHA-256.

## Which nodal plane

The USGS Mww moment tensor (106/48/78) has two nodal planes: plane 1, 106/48, dipping SSW, and plane 2,
303/43, dipping NE. In the vertical section across each plane's strike, `check.py` fits a line through the 73
relocated aftershocks and asks which way it dips.
- **Across plane 2, the aftershocks deepen toward the NE** at 13.8° (95 %: 4.5–21.1° over 1,000 resamples of the
  events). Plane 2's dip direction is seen, but not its 43° dip.
- **Across plane 1, they do not deepen toward the SSW** (−11.3°, 95 %: −24.3 to 4.6°).
- **Distances:** 57 of the 73 aftershocks lie within 0.5 km of plane 2 through the hypocenter, only 10 within 0.5 km
  of plane 1.

The figures therefore use plane 2 as the fault plane and draw plane 1 for comparison. The aftershocks fit a
gentler plane best, 317/12; it lies 32° from plane 2 and 59° from plane 1.

## The figures

![Map with the moment tensors, and the section looking WNW along the strike of USGS Mww plane 2](../../docs/images/manhattanbeach2026.png)

**`manhattanbeach2026.png`.** (a) Map, in km from the relocated hypocenter (star), with the three moment tensors
as lower-hemisphere beachballs. (b) The true-scale section A–A′, looking WNW along the strike of plane 2.
- **The planes form an X.** Plane 2 (green), dipping NE, goes down to the right; plane 1 (purple, dashed), dipping SSW,
  goes down to the left. Plane 1's strike is 17° off the section, so its trace moves along strike; the band
  shows where it lies over the cloud's length. Dotted: the plane fitted to the aftershocks.
- **The beachballs are drawn as seen in this section** (the hemisphere behind it), so their nodal lines run parallel
  to the X.
- **Error bars** are HypoDD's 95 % bootstrap errors.

![The sequence on USGS Mww plane 2, seen face-on from the hanging wall, with time windows](../../docs/images/manhattanbeach2026_plane2.png)

**`manhattanbeach2026_plane2.png`.** The sequence on plane 2, seen face-on from the hanging wall (from the NNE, above).
Along strike to the right is WNW, and up is up-dip (shallower).
- (a) Every event projected onto the plane. Filled symbols lie within 0.5 km of it, open ones farther. Shaded circles
  are crack sizes at 3 MPa for M ≥ 3; the dashed circle is the mainshock's, for scale. The arrow is the hanging wall's
  slip from the USGS Mww rake.
- (b) Edge-on view: the distance from the plane.
- (c–g) Five time windows, earlier events in gray.
- (h, i) Position along strike and up-dip against time.

What the figures show:
- **On plane 2:** 67 of the 73 aftershocks lie up-dip (shallower) of the hypocenter, and 56 within the
  mainshock's 3-MPa crack radius (1.82 km).
- **The foreshocks** (6 relocated) all lie up-dip of the hypocenter, within 0.39 km of it.
- **The first 10 minutes** (5 relocated aftershocks) lie a median 1.31 km from the hypocenter, the later ones
  1.04 km.

## Results of the reference run

| | result |
|---|---|
| P picks against SCSN's analysts (343 pairs) | median 0.022 s; 80.8 % within 0.1 s (Pinnacles: 93.8 %): 97.4 % of the 155 SCSN labels impulsive, 67.0 % of the 188 it labels emergent |
| S picks (259 pairs) | median 0.108 s; 48.6 % within 0.1 s (246 of the 259 labelled emergent) |
| located | HYPOINVERSE 85 of 85 (median RMS 0.34 s); HypoDD dt.ct 80, dt.cc 80 |
| depth against SCSN's catalog (80 events) | 4.28 km deeper (median 16.3 against 11.9 km); 0.47 km west, 1.38 km south |
| mechanisms | 78 events, none of quality A or B; the mainshock's (342/82/−168, gap 125°) is 84° from the USGS Mww |
| fault plane | see Which nodal plane above |

## What this example shows about the package

- **Pick timing:** where SCSN's analysts call the onset impulsive, PhaseNet+ agrees with them closely (97.4 %
  within 0.1 s; Pinnacles overall: 93.8 %). Where they call it emergent, which here is most P and nearly all S picks, it
  agrees much less often (67.0 % for P).
- **Mechanisms are not resolved by first motions** when all stations lie on one side. SKHASH marks every
  mechanism quality D (its rule: azimuthal gap > 90°), and the mainshock's preferred solution is 84° from the
  USGS Mww. Use the moment tensors (`moment_tensors.csv`) for this sequence.
- **The depths are 4.3 km deeper than SCSN's.** Compare relative positions, as the figures do.

Found with the same run outside this example (its scripts do not reproduce these):
- **The depth offset comes from how S is weighted.** The package weights S picks like P picks. HYPOINVERSE re-runs
  as here showed:
  - SCSN's own picks give the same deep depths;
  - P picks alone give about 12 km;
  - S weighted at SCSN's ratio (about 0.3 of P) brings both pick sets within 0.6–0.8 km of SCSN's depths.
- **SCSN's automatic first-motion solutions** are also 36–58° from the moment tensors of the same events.
- **The dip depends on the data.** With stations within 30 km only, HypoDD's aftershock cloud dips 31° toward the
  NE instead of 14°.

## Reading `check.py`

One line per quantity: its value in this run and in the reference run (`reference.json`). The reference run:
PocketQuake-global v0.3.2 plus the SCEDC fixes released as v0.3.3, PocketQuake v1.18.0. It ran on 2026-11-29 from
an empty folder, with PyTorch 2.11 and CUDA 12.8 on an NVIDIA RTX PRO 6000 Blackwell. The cluster settings that
`examples/manhattanbeach2026.sh` prints are identical to that run's.

| group | quantities |
|---|---|
| `picks_P`, `picks_S` | PhaseNet+ against SCSN's analyst picks at the same station and phase: pairs, median absolute difference (s), share within 0.1 s; pairs and share within 0.1 s where SCSN labels the onset impulsive or emergent |
| `located` | events in the catalog, located by HYPOINVERSE, relocated by HypoDD (dt.ct, dt.cc); HYPOINVERSE's median RMS |
| `depth` | the dt.cc relocation against SCSN's catalog on the same events: median offset east, north, down (km); median depths |
| `mechanisms` | SKHASH: events, quality A or B; the mainshock's mechanism, quality, azimuthal gap, Kagan angles to the USGS Mww and SCSN TMTS moment tensors |
| `fault_plane` | for each USGS Mww plane: the apparent dip of the aftershocks across its strike (+ = toward the plane's dip direction) with its 95 % range and the share of resamples dipping that way, median distance from the plane, aftershocks within 0.5 km of it and on its hanging-wall side; the free plane and its angles to both |
| `on_plane2` | on plane 2: the foreshocks (number, farthest from the hypocenter, up-dip of it); aftershocks up-dip of the hypocenter, the mainshock's crack radius at 3 MPa and the aftershocks within it, the median distance of the first 10 minutes and of the rest |

As for Pinnacles, another PyTorch build or GPU can change a few picks, and the numbers with them. So can a
rerun in a folder used before (main README, Known limitations).

## References

Hutton, K., Woessner, J., & Hauksson, E. (2010). Earthquake monitoring in southern California for seventy-seven
years (1932–2008). *Bulletin of the Seismological Society of America*, 100(2), 423–446.
