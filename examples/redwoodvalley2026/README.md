# The Redwood Valley 2026 example

The 381 USGS ComCat events within 10 km of the Mw 5.59 earthquake of 24 June 2026, 11 km north of Redwood Valley
(Mendocino County, northern California; nc75382936, 15:10:40.76 UTC). The catalog runs from 30 days before the
mainshock to 25 November 2026, as exported on 30 November 2026.

What this example adds beside [Pinnacles](../pinnacles2026/README.md) and
[Manhattan Beach](../manhattanbeach2026/README.md):
- **NCSN's model for a region with a single model.** NCSN's routine setup assigns its Maacama model `maa` here, with
  its station delays and its own S relation (S = 1.716 P + 0.557 s). `--velmodel ncsn:maa` reads it from NCSN's
  multiple-model file, exactly as NCSN does.
- **A long, small-magnitude sequence.** It has 381 events, the largest aftershock M 2.6, and runs over five months.
- **A dipping strike-slip fault next to a creeping fault.** The aftershocks dip north-east beneath the creeping
  Maacama fault, not vertically.

## Run it

From the repository root, with the environment and tools of the main README's Install section:

```bash
./examples/redwoodvalley2026.sh                 # dry run: catalog, NCSN picks, the 28 stations, the plan
CORES=2 ./examples/redwoodvalley2026.sh apply   # download and the whole chain
python examples/redwoodvalley2026/check.py      # this run's numbers beside the reference values
python examples/redwoodvalley2026/figure.py     # the four figures, into work/redwoodvalley2026/
```

Or open [`redwoodvalley2026.ipynb`](redwoodvalley2026.ipynb) from this folder: the same numbers and figures in one
notebook, through the same functions.

**Needs:**
- a GPU that PyTorch can use;
- network access to NCEDC;
- about 240 GB of disk, mostly the cross-correlation trace cache (229 GB).

**Run times of the reference run** (2 workers, GPU shared with other jobs):

| step | time |
|---|---|
| download | 22 min |
| picking | 30 min |
| cross-correlation (72,010 pairs, 27 stations) | 3.4 h, of which the trace cache 2.7 h |
| dt.cc | 8 min |
| mechanisms | 5 min |
| location bootstrap | 2.7 h (dt.ct) + 7.8 h (dt.cc) |

The bootstrap's time grows steeply with the number of events.

**One event without a magnitude.** ComCat lists one event without a magnitude: nc75383741, 2026-06-25 05:27:52.77
UTC. The pipeline used to pass it to SKHASH as a null value, and SKHASH then refused its whole input ("There are null
values in datasets"), so the reference run stopped at the focal mechanisms. It finished the remaining steps with that
magnitude read as 0.0, the placeholder the pipeline already used for events missing from its catalog; SKHASH does not
use magnitudes for the mechanisms. The pipeline now does this itself (korea-cluster-relocation 2ab468a), giving SKHASH
the same input as the reference run, so the example runs through without stopping.

## The files

| file | what it is |
|---|---|
| [`../redwoodvalley2026.sh`](../redwoodvalley2026.sh) | the run: every setting of the example in one place |
| `comcat_sequence.csv` (+ `.request.json`) | ComCat's export of 30 Nov 2026, kept unchanged |
| `moment_tensors.csv` (+ `.request.json`) | the mainshock's solutions with nodal planes: USGS Mww, Mwr, Mwb and NCSN's first motions |
| `ncsn_mechanisms.csv` (+ `.request.json`) | NCSN's automatic first-motion mechanisms posted in ComCat for the catalog's events |
| `ldeo_ddrt_sequence.txt` (+ `.request.json`) | LDEO's real-time double-difference relocations of the catalog's events (Waldhauser's DDRT), as copied on 30 Nov 2026 |
| `usgs_qfaults.geojson` (+ `.request.json`) | the USGS Quaternary fault traces around the sequence (Maacama fault zone) |
| `redwoodvalley2026.ipynb` | the numbers and figures in one notebook (committed as executed on the reference run) |
| `redwoodvalley2026_relocated.csv` | **the relocated catalog** of the reference run, one row per ComCat event (columns as for Pinnacles); one dt.cc event (nc75407137) has blank errors because none of its 1,000 bootstrap replicas relocated it |
| `reference.json` | the reference values that `check.py` prints beside a run's own |
| `check.py` | the numbers of a run (and `--write-catalog`, the relocated catalog): picks against NCSN's analyst picks, located events, locations against NCSN's catalog and LDEO's relocations, mechanisms, which of the mainshock's planes the aftershocks follow, the sequence on that plane, where the planes reach the surface |
| `geometry.py` | positions from the relocated hypocenter (events matched by HypoDD's event id), plane coordinates, faulting style, Kagan angles, the Maacama traces in a section, moment tensors drawn in map view or in a vertical section |
| `figure.py` | the four figures: stations and every relocated event; against LDEO's real-time DD catalog; map and section across strike with the mechanisms and the mainshock's solutions; the sequence on the fault plane |

Each `.request.json` records where its file came from (URL or query), when it was retrieved, and its SHA-256.

## Results of the reference run

- **Picks.** PhaseNet+ P picks against NCSN's analyst picks: median 0.01 s, 93.3 % within 0.1 s, over 6,159 pairs.
  Impulsive onsets reach 96.6 % within 0.1 s, emergent ones 75.7 %. S picks: median 0.03 s, 85.7 % within 0.1 s.
- **Locations.**
  - HYPOINVERSE located 380 events (median RMS 0.12 s); HypoDD dt.ct relocated 335 and dt.cc 359.
  - The dt.cc bootstrap's 95 % half-widths are 15, 19 and 40 m (median; east, north, depth).
  - LDEO's real-time double-difference catalog (DDRT) holds every event; it relocated 379 of the 381 by DD. On the
    357 events in both relocations, ours and LDEO's differ by a median 127 m horizontally and 270 m vertically, event
    by event after removing each cloud's centroid (offset about 0.1 km). Both are about equally sharp: across USGS
    Mwb's plane the first-30-day aftershocks spread 327 m in ours and 315 m in LDEO's, against 440 m in NCSN's
    catalog. NCSN's mainshock lies about 2 km below its own aftershock band; LDEO's and ours lie on it.
- **The mainshock's mechanism.** SKHASH gives 358/88/−179, quality C from 15 polarities, which is 31.6° (Kagan) from
  USGS Mww. All 15 polarities fit USGS Mww, Mwr, Mwb and NCSN's first-motion solution alike, so the first motions
  alone do not resolve the mechanism.
- **Aftershock mechanisms.**
  - Of 351 SKHASH mechanisms, 82 are of quality A or B with a single solution: 58 strike-slip, 18 oblique, 5 normal,
    1 reverse.
  - NCSN computed automatic first-motion mechanisms for 29 of these 82. Ours differ from NCSN's by a median 30.2°
    (Kagan).
- **The fault plane.**
  - The aftershocks dip north-east, not vertically like USGS Mww's NNW plane (331/86). Free plane fits on the same
    222 first-30-day aftershocks give 334/34 (this run), 339/37 (LDEO's) and 343/41 (NCSN's). A single plane fits
    this cloud poorly: LDEO's fitted dip moves between 37° and 46° with the events used (46° on the 234 it places
    within 10 km of NCSN's epicenter).
  - Of the three USGS solutions' NNW planes, Mwb's (326/53) has the most aftershocks within 0.5 km of it: 132,
    against 122 for Mwr and 77 for Mww.
  - In the section across strike, the aftershocks through the hypocenter line up along Mwb's plane from about 5 to
    9 km depth. Three groups lie off it: one 4–7 km to the south-west at about 6.5 km depth, a few shallow events
    above the hypocenter, and the 6 normal and reverse mechanisms, all on the footwall side.
  - The mechanisms on that band are steeper than the band: their NNW nodal planes dip a median 77° (quartiles
    62–82°), nearer USGS Mww's 86° than the band's 53°. The band may be a zone of steep strike-slip fractures stepping
    down to the north-east, or the first-motion dips may be poorly resolved; the mechanisms alone do not decide.
  - Projected up-dip without bending, Mwb's plane reaches the surface 5.1 km south-west of the hypocenter, about
    2 km short of the mapped Maacama fault traces (7.1–7.3 km). A plane dipping about 43° would reach them. The
    sequence is consistent with the Maacama fault zone dipping north-east beneath its creeping trace.
  - On the plane, the aftershocks are densest at and just below the hypocenter (3.2 times the density of the 1–2 km
    ring), so no aftershock-free patch outlines the rupture. The first day's aftershocks span 4.1 by 4.7 km
    (5–95 %), about the diameter of a 10 MPa crack with the mainshock's moment.

![Stations, and every event in NCSN's catalog and in this relocation](../../docs/images/redwoodvalley2026_overview.png)

**`redwoodvalley2026_overview.png`.** (a) The 28 stations. (b) Every event in NCSN's catalog (open gray) and in this
relocation (blue); symbol size grows with magnitude. (c, d) True-scale sections through the relocated hypocenter,
along USGS Mwb's strike (B–B′) and across it (A–A′), with every event.

![The same events in NCSN's catalog, LDEO's real-time DD and this relocation](../../docs/images/redwoodvalley2026_ldeo_ddrt.png)

**`redwoodvalley2026_ldeo_ddrt.png`.** The 357 events in both LDEO's real-time DD and this relocation. (a–c) Map of
each catalog, in km from our relocated hypocenter. (d–f) Sections across USGS Mwb's strike (events within 5 km along
strike) with Mwb's plane through each catalog's own mainshock. (g, h) Ours (blue) and LDEO's (green) after removing
the median offset; gray lines tie each event's two positions.

![Map and the section across strike, with the mechanisms](../../docs/images/redwoodvalley2026_map_section.png)

**`redwoodvalley2026_map_section.png`.** (a) Map. Blue dots lie within 0.5 km of USGS Mwb's plane through the
relocated hypocenter, gray ones farther. Vermilion lines: that plane where it would reach the surface (solid) and at
5 and 10 km depth (dashed). Black lines: where USGS Mwr's and Mww's planes would reach the surface. Thick vermilion
traces: the Maacama fault zone (USGS Quaternary faults). Beachballs: the reliable mechanisms (lower hemisphere),
coloured by class (against USGS Mww, the reference solution); the large vermilion one is USGS Mwb, whose plane is the
guideline. (b) The true-scale section A–A′ across the strike, with the events within 3 km along strike, the
mainshock's planes through the hypocenter, and the mechanisms seen from the side (the hemisphere behind the section).
(c) The mainshock's four solutions in map view and seen from the side as in (b): only the moderately dipping planes
(Mwr, Mwb, NCSN) run along the aftershock band.

![The sequence on USGS Mwb's plane, seen face-on from the hanging wall](../../docs/images/redwoodvalley2026_fault_plane.png)

**`redwoodvalley2026_fault_plane.png`.** The events within 0.5 km of USGS Mwb's plane, seen face-on from the hanging
wall (along strike to the right is north-west, up is up-dip): (a) all, coloured by time after the mainshock;
(b) the first week, with its kernel density. Circles: the radius of a circular crack with the USGS Mww moment at 3
and 10 MPa stress drop, for scale.
