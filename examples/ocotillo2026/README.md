# The Ocotillo 2026 example

Three bursts of small events, 26 km north-west of Ocotillo in southern California, each starting with an
ML 3.6–3.8 earthquake: ci41580392 (ML 3.61, 26 November 2026, 07:20:40 UTC), ci41584152 (ML 3.64, 1 December 2026,
22:52:56 UTC) and ci41584856 (ML 3.77, 3 December 2026, 20:22:24 UTC). The catalog holds the USGS ComCat events
within 10 km of the ML 3.64, from 30 days before it, in two snapshots:
- **snapshot A**, 26 events to 2 December 10:51 UTC, exported on 2 December, is run first;
- **snapshot B**, 49 events to 3 December 23:25 UTC, exported on 3 December, is added with `--augment`. The 23 new
  events include the ML 3.77 and the 20 events of its burst.

The results below are those of snapshot B.

What this example adds beside [Pinnacles](../pinnacles2026/README.md),
[Manhattan Beach](../manhattanbeach2026/README.md), [Redwood Valley](../redwoodvalley2026/README.md) and
[Les Diablerets](../lesdiablerets2026/README.md):
- **Three events of nearly the same size in nearly the same place.** Their distances are measured within each of the
  1,000 bootstrap replicas, which relocate all the events together, so each distance comes with its own 95 % range.
- **Which nodal plane the aftershocks follow.** Each of the three events has an SCSN first-motion solution with two
  steep planes. Its aftershocks are tested against both.
- **A small sequence that grew**, added to with `--augment` as for Manhattan Beach.

## Run it

From the repository root, with the environment and tools of the main README's Install section:

```bash
./examples/ocotillo2026.sh                         # dry run: catalog, SCSN picks, the 32 stations, the plan
CORES=2 ./examples/ocotillo2026.sh apply           # snapshot A: download and the whole chain
./examples/ocotillo2026.sh augment                 # dry run of the augmentation: lists the 23 new events
CORES=4 ./examples/ocotillo2026.sh augment apply   # snapshot B: adds them
python examples/ocotillo2026/check.py              # this run's numbers beside the reference values
python examples/ocotillo2026/figure.py             # the three figures, into work/ocotillo2026a/
```

Or open [`ocotillo2026.ipynb`](ocotillo2026.ipynb) from this folder: the same numbers and figures in one notebook,
through the same functions.

**Needs:**
- a GPU that PyTorch can use;
- network access to SCEDC;
- about 55 GB of disk after the augmentation, mostly the cross-correlation trace cache (51 GB; 19 GB after
  snapshot A).

**Run times of the reference run.**

| step | snapshot A (6 workers) | augmentation to B (4 workers) |
|---|---|---|
| download | 7 min | 4 min (the 23 new events) |
| picking | 3 min | 2.7 min (the 23 new events) |
| cross-correlation | 4.5 min (325 pairs, 32 stations) | 12.6 min (all 1,176 pairs) |
| dt.cc | 14 s | 3.4 min |
| mechanisms | 1 min | 1.7 min |
| location bootstrap | 6 min (dt.ct) + 16 min (dt.cc) | 5 min (dt.ct) + 12 min (dt.cc) |
| all | | 46 min |

The augmentation recomputed every cross-correlation pair. The onset window covers every event of M ≥ 2, and it grew
from 7 to 16 events; the pairs among snapshot A's events came out identical.

The bootstrap of snapshot A was started by hand, with 16 workers for each of dt.ct and dt.cc at the same time. The
script runs it with `CORES` workers, so it takes longer there.

**The bootstrap solver.**
- In the augmentation, the package solved the bootstrap replicas with LSQR instead of SVD. One SVD solve took longer
  than its 30 s limit (73 s for dt.ct, 212 s for dt.cc), and the run prints this.
- A check on the reference run re-solved the first 120 dt.cc replicas with SVD. The 95 % half-widths came out 3 %
  wider horizontally and 9 % wider in depth. No result below changed.

## The files

| file | what it is |
|---|---|
| [`../ocotillo2026.sh`](../ocotillo2026.sh) | the run: every setting of the example in one place |
| `comcat_sequence.csv` (+ `.request.json`) | snapshot A: ComCat's export of 2 Dec 2026, kept unchanged |
| `comcat_sequence_b.csv` (+ `.request.json`) | snapshot B: ComCat's export of 3 Dec 2026, kept unchanged. It revises two of A's events: ci41584256 moved 456 m and 0.64 km deeper, and ci41584336 changed from ML 2.24 to 2.23. The run keeps its own rows for them. |
| `scsn_hk.csv` | SCSN's routine 1-D model, Hadley–Kanamori (Hutton et al. 2010, Table 5), as for Manhattan Beach |
| `scsn_mechanisms.csv` (+ `.request.json`) | SCSN's automatic first-motion mechanisms posted in ComCat, for 30 of the 49 events, retrieved with snapshot B; ComCat lists no moment tensor for any of them |
| `usgs_qfaults.geojson` (+ `.request.json`) | the USGS Quaternary fault traces around the sequence (Elsinore fault zone, Coyote Mountain section, and others) |
| `ocotillo2026.ipynb` | the numbers and figures in one notebook (committed as executed on the reference run) |
| `ocotillo2026_relocated.csv` | **the relocated catalog** of the reference run, one row per event of the run (columns as for Pinnacles); ci41360071, 8.4 km from the others, was not relocated |
| `reference.json` | the reference values that `check.py` prints beside a run's own (129 quantities) |
| `check.py` | the numbers of a run (and `--write-catalog`, the relocated catalog): picks against SCSN's analyst picks, located events, locations against SCSN's catalog, the three burst events two at a time, the three bursts, mechanisms, which of each burst event's planes its aftershocks follow, the nearest mapped trace of the Elsinore fault zone |
| `geometry.py` | positions from the ML 3.64's relocated hypocenter, the three bursts, the bootstrap replicas of every event, plane coordinates, faulting style, Kagan angles, the nearest mapped trace, mechanisms drawn in map view or in a vertical section |
| `figure.py` | the three figures: stations and every relocated event; the three bursts in map, sections and time; the mechanisms |

Each `.request.json` records where its file came from (URL or query), when it was retrieved, and its SHA-256.

## Results of the reference run (snapshot B)

- **Picks.** PhaseNet+ P picks against SCSN's analyst picks: median 0.012 s, 97.2 % within 0.1 s, over 179 pairs.
  Impulsive onsets reach 97.8 % within 0.1 s, emergent ones 96.6 %. S picks: median 0.038 s, 74.2 % within 0.1 s,
  over 275 pairs.
- **Locations.**
  - HYPOINVERSE located all 49 events (median RMS 0.15 s); HypoDD dt.ct relocated 47 and dt.cc 48, of which 47 have
    cross-correlation data. ci41584120, 4.2 h before the ML 3.64 and 2.9 km west-north-west of the others in
    SCSN's catalog, was relocated with catalog differential times only.
  - The dt.cc bootstrap's 95 % half-widths are 5, 5 and 12 m (median; east, north, depth).
  - Against SCSN's catalog, the relocated events lie a median 1.77 km deeper, 0.24 km west and 0.24 km north. After
    removing each cloud's centroid, the two differ event by event by a median 314 m horizontally and 627 m
    vertically. The depth offset is the same as in the Manhattan Beach example with the same model: the pipeline
    weights S picks like P picks, where SCSN weights S less ([Known limitations](../../docs/limitations.md)). It does
    not change the positions of the events relative to each other.
- **The three burst events.**
  - **The ML 3.64 and the ML 3.61** are 92 m apart (95 %: 43–146 m), 43 m horizontally. The ML 3.64 is 82 m deeper
    (95 %: 26–143 m). In snapshot A alone this range (−12 to 173 m) included zero.
  - **The ML 3.77** lies 309 m from the ML 3.64 (95 %: 290–334 m), 168 m away horizontally and 259 m deeper
    (236–290 m). It lies 370 m from the ML 3.61 and 341 m deeper (286–400 m).
  - SCSN's catalog has the opposite depth order in all three pairs. There the ML 3.64 is 380 m shallower than the
    ML 3.61, and the ML 3.77 is 700 m shallower than the ML 3.64.
- **The three bursts** (events with cross-correlation data):
  - burst 1: 15 events, 26–28 November, with the ML 3.61;
  - burst 2: 11 events, the ML 3.64 and the 19.6 h after it;
  - burst 3: 20 events, the ML 3.77 and the 2.6 h after it. Snapshot B ends 3.1 h after the ML 3.77.

  Findings:
  - **Each burst lies deeper than the one before.** Burst 2's centroid is 198 m below burst 1's (95 %: 191–205 m),
    37 m away horizontally. Burst 3's is 337 m below burst 2's (95 %: 333–348 m), 108 m away horizontally.
  - **Burst 3 spreads downward from the ML 3.77.** Its events lie 173–589 m below the ML 3.64.
  - The events of each burst lie a median 127, 212 and 229 m from that burst's event.
- **Mechanisms.**
  - Of 48 SKHASH mechanisms, 33 are of quality A or B with a single solution: 26 strike-slip, 6 oblique, 1 reverse.
  - SCSN computed automatic first-motion mechanisms for 30 events. On the 24 reliable events with both, ours differ
    from SCSN's by a median 17.6° (Kagan).
  - All three burst events have quality A mechanisms:

    | event | ours | polarities | from SCSN's solution |
    |---|---|---|---|
    | ML 3.61 | 146/81/−173 | 31 | 2.0° |
    | ML 3.64 | 320/88/172 | 30 | 12.3° |
    | ML 3.77 | 313/73/−158 | 30 | 34.1° |

  - The ML 3.61 and the ML 3.64 have nearly the same strike-slip mechanism: 12.4° apart (ours), 18.7° (SCSN's).
  - The ML 3.77 is 34.8° from the ML 3.64 in our mechanisms, but only 7.0° in SCSN's.
- **The fault planes.** Each burst event's aftershocks in its burst, against the two planes of its SCSN solution
  through its relocated hypocenter:
  - **The ML 3.64's 10 aftershocks follow its NE plane** (40/89). They lie a median 41 m from it, against 151 m from
    the NW plane (130/89). The plane fitted through them strikes 20° and dips 77° (strike 11–26°, dip 70–87°, 16–84 %
    over 1,000 resamples of the events), 23° from the NE plane. On the NE plane the slip would be left-lateral. Ten
    events are few: this describes their arrangement, and is not a measurement of the fault. In snapshot A, seven
    aftershocks gave 32 m against 162 m.
  - **The ML 3.77's 19 aftershocks follow neither of its planes.** They lie 57 m from the NE plane (45/84) and 96 m
    from the NW plane (135/88). The plane fitted through them (357/67) is 48–49° from both.
  - **The ML 3.61's 13 aftershocks do not choose either.** They lie 70 m from each of its planes, and the plane fitted
    through them is 41–49° from both.
- **The mapped Elsinore fault.**
  - The ML 3.64's relocated epicenter lies 100 m from a mapped trace of the Coyote Mountain section of the Elsinore
    fault zone, which strikes 166° there. The ML 3.77's lies 7 m from one, which strikes 155° there.
  - The two events lie 12.65 and 12.91 km deep (11.53 and 10.83 km in SCSN's catalog).
  - This run's epicenters are shifted about 0.3 km from SCSN's (above). So this places the sequence beneath the
    mapped fault zone, not under one strand.
  - The ML 3.64's NE plane crosses the trace at 54°; the ML 3.77's NW plane runs 20° from it.
  - A steep left-lateral fault striking north-east, beside the right-lateral Elsinore fault zone, is one reading for
    the ML 3.64. These data do not show how such a fault connects to the mapped one at depth.

**What this example does not settle:**
- **Which plane slipped** in the three events themselves. Each mechanism has two steep planes, and only the
  ML 3.64's aftershocks point to one of them.
- **The ML 3.77's mechanism.** Ours and SCSN's differ by 34°.
- **The absolute depths.** The relocation lies about 1.8 km below SCSN's catalog. The steps between the bursts are
  relative differences and do not depend on that.
- **The end of burst 3.** Snapshot B ends 3.1 h after the ML 3.77, and the burst may have gone on.
- **A comparison with moment tensors.** ComCat lists none for these events, so the mechanisms are compared only with
  SCSN's automatic first-motion solutions.

![Stations, and every event in SCSN's catalog and in this relocation](../../docs/images/ocotillo2026_overview.png)

**`ocotillo2026_overview.png`.**
- (a) The 32 stations.
- (b) Every event in SCSN's catalog (open gray) and in this relocation (blue). Symbol size grows with magnitude.
  Reddish purple: the mapped traces of the Coyote Mountain section of the Elsinore fault zone (USGS Quaternary
  faults).
- (c, d) True-scale sections through the ML 3.64's relocated hypocenter (star), with every event: along the strike of
  its NE plane (40°, B–B′) and across it (A–A′).

![The three bursts: map, sections across the planes, and depth against time](../../docs/images/ocotillo2026_bursts.png)

**`ocotillo2026_bursts.png`.** The events with cross-correlation data: blue for burst 1, vermilion for burst 2, green
for burst 3; stars mark the three burst events.
- (a) Map, in metres from the ML 3.64's relocated hypocenter. Black: the ML 3.64's two nodal planes (SCSN's first
  motions). Green: the ML 3.77's, through the ML 3.77. Reddish purple: the mapped traces of the Coyote Mountain
  section at the surface.
- (b) The section across the ML 3.64's NE plane, which is the black vertical line through 0. The ML 3.77's NE plane is
  drawn through the ML 3.77.
- (c) The same for the NW planes.
- (d) Height above the ML 3.64 against hours after each burst's event. Dashed: each burst's mean.

Bars: the 95 % bootstrap errors.

![The reliable mechanisms in map view and in the section across the NE plane](../../docs/images/ocotillo2026_mechanisms.png)

**`ocotillo2026_mechanisms.png`.** SKHASH's mechanisms of quality A or B with a single solution, coloured by class:
within 30° (Kagan) of SCSN's solution of the ML 3.64 ("like the ML 3.64"), other strike-slip or oblique, reverse.
- (a) Map (lower hemisphere). Large: the three burst events.
- (b) The section across the ML 3.64's NE plane, with the mechanisms seen from the side (the hemisphere behind the
  section).
- (c) The three burst events: SCSN's automatic first-motion solution and this run's.
