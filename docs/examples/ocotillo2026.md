# Ocotillo 2026: three nearby bursts

Three bursts of small events, 26 km north-west of Ocotillo in southern California, each starting with an
ML 3.6–3.8 earthquake: ci41580392 (ML 3.61, 26 November 2026), ci41584152 (ML 3.64, 1 December) and ci41584856
(ML 3.77, 3 December). The catalog holds the USGS ComCat events within 10 km of the ML 3.64, from 30 days before it.
Snapshot A (26 events, to 2 December 10:51 UTC) was run first; snapshot B (49 events, to 3 December 23:25 UTC) was
added with `--augment`. The results below are those of snapshot B.

What this example adds:

- **Three events of nearly the same size in nearly the same place.** Their distances are measured within each of the
  1,000 bootstrap replicas, which relocate all the events together, so each distance comes with its own 95 % range.
- **Which nodal plane the aftershocks follow,** for each of the three events, against the two steep planes of its
  SCSN first-motion solution.
- **A small sequence that grew,** added to with `--augment` as for Manhattan Beach.

![Stations, and every event in SCSN's catalog and in this relocation](../images/ocotillo2026_overview.png)

*(a) The 32 stations. (b) Every event in SCSN's catalog (open gray) and in this relocation (blue), with the mapped
traces of the Coyote Mountain section of the Elsinore fault zone (reddish purple). (c, d) True-scale sections through
the ML 3.64's relocated hypocenter, along and across the strike of its NE plane.*

## In 3-D

<iframe src="../../interactive/ocotillo2026_3d.html" width="100%" height="680" style="border: 1px solid #ddd; border-radius: 4px;"
        title="ocotillo2026: interactive 3-D view of the relocated sequence" loading="lazy"></iframe>

*Interactive: the relocated sequence with the two nodal planes of SCSN's solution of the ML 3.64, NE (40/89) and NW
(130/89), through the ML 3.64. Seen from the south-west, along the NE plane. Drag to rotate, scroll to zoom,
double-click to reset. Hover over an event for its time, magnitude and 95 % errors. Click a legend entry to hide or
show it: **ComCat (the network's locations)** and the one relocated event farther than 1 km (ci41584120, 4.2 h
before the ML 3.64) are hidden at first. True scale; depth below sea level; km from ComCat's epicenter of the
ML 3.64. [Open it full screen](../interactive/ocotillo2026_3d.html).*

## Settings

| | |
|---|---|
| data | SCEDC: SCSN's picks, the stations, the waveforms |
| stations | the 32 that SCSN picked within 60 km |
| velocity model | SCSN's routine Hadley-Kanamori model, Vp/Vs 1.73, no station delays, from a CSV, as for Manhattan Beach ([Velocity models](../velocity-models.md#a-layered-model-from-a-csv-file)) |
| onset window | pairs with an event of M ≥ 2 cross-correlated on the onset (7 events in snapshot A, 16 in B) |
| snapshots | A run first, B added with `--augment`; the run keeps its own rows of A's events |

## Results

- **Picks:** PhaseNet+ P picks against SCSN's analyst picks: median 0.012 s, 97.2 % within 0.1 s over 179 pairs
  (impulsive onsets 97.8 %, emergent 96.6 %). S picks: median 0.038 s, 74.2 % within 0.1 s.
- **Locations:** HYPOINVERSE located all 49 events (median RMS 0.15 s); HypoDD dt.ct relocated 47 and dt.cc 48, of
  which 47 have cross-correlation data. The dt.cc bootstrap's 95 % errors are 5, 5 and 12 m (median; east, north,
  depth).
- **The bootstrap solver:** in the augmentation, the package solved the replicas with LSQR instead of SVD, because
  one SVD solve took longer than 30 s. Re-solving 120 dt.cc replicas with SVD gave 95 % errors 3 % wider
  horizontally and 9 % wider in depth, and the same results.
- **Against SCSN's catalog:** the relocated events lie a median 1.77 km deeper, as in the Manhattan Beach example
  with the same model ([Known limitations](../limitations.md)). After removing each cloud's centroid, they differ
  event by event by a median 314 m horizontally and 627 m vertically.
- **Mechanisms:** of 48, 33 are of quality A or B with a single solution: 26 strike-slip, 6 oblique, 1 reverse. For
  the 24 of them that SCSN also solved, ours differ from SCSN's by a median 17.6° (Kagan).

## The three bursts

![The three bursts: map, sections across the planes, and depth against time](../images/ocotillo2026_bursts.png)

*Blue: burst 1 (26–28 November, the ML 3.61); vermilion: burst 2 (the ML 3.64 until the ML 3.77); green: burst 3
(the ML 3.77 and after); in metres from the ML 3.64's relocated hypocenter. (a) Map with the ML 3.64's two planes
(black) and the ML 3.77's (green). (b, c) Sections across the ML 3.64's planes. (d) Height against hours after each
burst's event. Bars: 95 % bootstrap errors.*

- **The ML 3.64 lies 92 m from the ML 3.61** (95 %: 43–146 m) and 82 m deeper (95 %: 26–143 m). In snapshot A alone
  the range of the depth difference (−12 to 173 m) included zero.
- **The ML 3.77 lies 309 m from the ML 3.64** (95 %: 290–334 m), 168 m away horizontally and 259 m deeper
  (236–290 m). SCSN's catalog has the opposite depth order in all three pairs.
- **Each burst lies deeper than the one before:** burst 2's centroid 198 m below burst 1's (95 %: 191–205 m), burst
  3's 337 m below burst 2's (95 %: 333–348 m). Burst 3 spreads downward from the ML 3.77: its 20 events, all within
  2.6 h of it, lie 173–589 m below the ML 3.64.
- **The mechanisms of the three:** SKHASH gives 146/81/−173 (ML 3.61), 320/88/172 (ML 3.64) and 313/73/−158
  (ML 3.77), all quality A from 30 or more polarities. The first two are 12.4° apart (Kagan). The ML 3.77's is 34.8°
  from the ML 3.64's and 34.1° from SCSN's own solution of it; SCSN's solutions of the ML 3.77 and the ML 3.64 are
  only 7.0° apart.

## The fault planes

![The reliable mechanisms in map view and in the section across the NE plane](../images/ocotillo2026_mechanisms.png)

- **The ML 3.64's 10 aftershocks follow its NE plane** (40/89): a median 41 m from it, against 151 m from the NW
  plane (130/89). The plane fitted through them (20/77) is 23° from the NE plane. Ten events are few: this describes
  their arrangement, and is not a measurement of the fault. On the NE plane the slip would be left-lateral.
- **The ML 3.77's 19 aftershocks follow neither of its planes:** 57 m from the NE plane (45/84) and 96 m from the NW
  plane (135/88); the plane fitted through them (357/67) is 48–49° from both.
- **The ML 3.61's 13 aftershocks do not choose:** they lie 70 m from each of its two planes.
- **The mapped Elsinore fault:** the ML 3.64's relocated epicenter lies 100 m from a mapped trace of the Coyote
  Mountain section (strike 166° there), and the ML 3.77's 7 m from one (155°); the two events lie 12.65 and
  12.91 km below them. The ML 3.64's NE plane crosses the trace at 54°. A steep left-lateral fault beside the
  right-lateral Elsinore fault zone is one reading for the ML 3.64; these data do not show how it connects to the
  mapped fault at depth.

## Run it

```bash
./examples/ocotillo2026.sh                         # dry run: catalog, SCSN's picks, the 32 stations, the plan
CORES=2 ./examples/ocotillo2026.sh apply           # snapshot A: download and the whole chain
CORES=4 ./examples/ocotillo2026.sh augment apply   # snapshot B: adds the 23 new events
python examples/ocotillo2026/check.py              # your numbers beside the reference values
python examples/ocotillo2026/figure.py             # the three figures
```

Needs about 55 GB of disk after the augmentation (51 GB of it the cross-correlation cache) and network access to
SCEDC. Snapshot A's main steps took about 17 minutes before the location bootstrap. The augmentation took 46 minutes
with 4 workers, 12.6 minutes of it cross-correlation: the onset window grew from 7 to 16 events, so all 1,176 event
pairs were recomputed.

**Download the relocated catalog:**
[`ocotillo2026_relocated.csv`](https://raw.githubusercontent.com/seismoseo/PocketQuake-global/main/examples/ocotillo2026/ocotillo2026_relocated.csv):
49 events, 48 relocated with cross-correlation; median 95 % errors 5 m east, 5 m north and 12 m in depth.

Every input and file, with the full analysis: [`examples/ocotillo2026/`](https://github.com/seismoseo/PocketQuake-global/tree/main/examples/ocotillo2026).
