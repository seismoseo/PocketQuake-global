# Ocotillo 2026: two nearby ML 3.6 bursts

Two ML 3.6 earthquakes 5.6 days apart, 26 km north-west of Ocotillo in southern California: ci41580392 (ML 3.61,
26 November 2026) and ci41584152 (ML 3.64, 1 December 2026). Each was followed by a short burst of small events. The
catalog holds the 26 USGS ComCat events within 10 km of the ML 3.64, from 30 days before it to 2 December 10:51 UTC.

What this example adds:

- **The smallest sequence:** 26 events, M 0.84–3.64.
- **Two events of the same size in nearly the same place.** Their distance is measured within each of the 1,000
  bootstrap replicas, which relocate both events together, so the distance comes with its own 95 % range.
- **Which nodal plane the aftershocks follow.** SCSN's first-motion solution of the ML 3.64 has two near-vertical
  planes; the arrangement of its seven aftershocks picks one of them.

![Stations, and every event in SCSN's catalog and in this relocation](../images/ocotillo2026_overview.png)

*(a) The 32 stations. (b) Every event in SCSN's catalog (open gray) and in this relocation (blue), with the mapped
traces of the Coyote Mountain section of the Elsinore fault zone (vermilion). (c, d) True-scale sections through the
ML 3.64's relocated hypocenter, along and across the strike of its NE plane.*

## In 3-D

<iframe src="../../interactive/ocotillo2026_3d.html" width="100%" height="680" style="border: 1px solid #ddd; border-radius: 4px;"
        title="ocotillo2026: interactive 3-D view of the relocated sequence" loading="lazy"></iframe>

*Interactive: the relocated sequence with the two nodal planes of SCSN's solution of the ML 3.64, NE (40/89) and NW
(130/89). Seen from the south-west, along the NE plane, the December aftershocks line up on it. Drag to rotate,
scroll to zoom, double-click to reset. Hover over an event for its time, magnitude and 95 % errors. Click a legend
entry to hide or show it: **ComCat (the network's locations)** and the one relocated event farther than 1 km
(ci41584120, 4.2 h before the ML 3.64) are hidden at first. True scale; depth below sea level; km from ComCat's
epicenter of the ML 3.64. [Open it full screen](../interactive/ocotillo2026_3d.html).*

## Settings

| | |
|---|---|
| data | SCEDC: SCSN's picks, the stations, the waveforms |
| stations | the 32 that SCSN picked within 60 km |
| velocity model | SCSN's routine Hadley-Kanamori model, Vp/Vs 1.73, no station delays, from a CSV, as for Manhattan Beach ([Velocity models](../velocity-models.md#a-layered-model-from-a-csv-file)) |
| onset window | pairs with an event of M ≥ 2 cross-correlated on the onset |

## Results

- **Picks:** PhaseNet+ P picks against SCSN's analyst picks: median 0.01 s, 96.8 % within 0.1 s over 93 pairs
  (impulsive onsets 98.1 %, emergent 95.0 %). S picks: median 0.04 s, 73.3 % within 0.1 s.
- **Locations:** HYPOINVERSE located all 26 events (median RMS 0.13 s); HypoDD dt.ct relocated 24 and dt.cc 25, of
  which 24 have cross-correlation data. The dt.cc bootstrap's 95 % errors are 6, 6 and 18 m (median; east, north,
  depth).
- **Against SCSN's catalog:** the relocated events lie a median 1.7 km deeper, as in the Manhattan Beach example with
  the same model ([Known limitations](../limitations.md)). After removing each cloud's centroid, they differ event by
  event by a median 260 m horizontally and 585 m vertically.
- **Mechanisms:** of 25, 17 are of quality A or B with a single solution: 15 strike-slip, 1 oblique, 1 reverse. For
  the 14 of them that SCSN also solved, ours differ from SCSN's by a median 16.1° (Kagan).

## The two bursts

![The two bursts: map, sections across both planes, and depth against time](../images/ocotillo2026_bursts.png)

*Blue: 26–28 November (the ML 3.61 and after); vermilion: 1–2 December (the ML 3.64 and after); in metres from the
ML 3.64's relocated hypocenter. (a) Map with the ML 3.64's two planes. (b, c) Sections across each plane. (d) Height
against hours after each burst's ML 3.6. Bars: 95 % bootstrap errors.*

- **The two ML 3.6 events are 111 m apart** (95 %: 36–177 m), 43 m horizontally. Which of the two is deeper is not
  resolved: the depth difference (102 m, 95 %: −12 to 173 m) includes zero. SCSN's catalog puts them 415 m apart.
- **They have nearly the same mechanism:** SKHASH gives 146/81/−173 for the ML 3.61 and 320/88/172 for the ML 3.64,
  both quality A from 30 or more polarities, 12.4° apart (Kagan); SCSN's two solutions are 18.7° apart.
- **The December burst lies 253 m below the November one** (95 %: 233–267 m), at nearly the same epicenter (89 m
  apart). The November events stay close to the ML 3.61 (median 118 m); the December ones spread farther (median
  246 m from the ML 3.64).

## The fault plane

![The reliable mechanisms in map view and in the section across the NE plane](../images/ocotillo2026_mechanisms.png)

- **The seven December aftershocks follow the NE plane** of the ML 3.64 (40/89): a median 32 m from it, against 162 m
  from the NW plane (130/89). The plane fitted through them (24/89) is 16° from the NE plane. Seven events are few:
  this describes their arrangement, and is not a measurement of the fault. On the NE plane the slip would be
  left-lateral.
- **The November events do not choose:** they lie about equally near the ML 3.61's two planes (67 and 71 m).
- **The mapped Elsinore fault:** the ML 3.64's relocated epicenter lies 40 m from a mapped trace of the Coyote
  Mountain section, which strikes 166° there, 12.6 km above the sequence. The NE plane crosses it at 54°. A steep
  left-lateral fault beside the right-lateral Elsinore fault zone is one reading; these data do not show how it
  connects to the mapped fault at depth.

## Run it

```bash
./examples/ocotillo2026.sh                 # dry run: catalog, SCSN's picks, the 32 stations, the plan
CORES=2 ./examples/ocotillo2026.sh apply   # download and the whole chain
python examples/ocotillo2026/check.py      # your numbers beside the reference values
python examples/ocotillo2026/figure.py     # the three figures
```

Needs about 20 GB of disk (19 GB of it the cross-correlation cache) and network access to SCEDC. The main steps of
the reference run took about 17 minutes before the location bootstrap (4.5 min of cross-correlation for 325 event
pairs); its bootstrap, run with 16 workers for each of dt.ct and dt.cc at once, took 16 minutes.

**Download the relocated catalog:**
[`ocotillo2026_relocated.csv`](https://raw.githubusercontent.com/seismoseo/PocketQuake-global/main/examples/ocotillo2026/ocotillo2026_relocated.csv):
26 events, 25 relocated with cross-correlation; median 95 % errors 6 m east, 6 m north and 18 m in depth.

Every input and file, with the full analysis: [`examples/ocotillo2026/`](https://github.com/seismoseo/PocketQuake-global/tree/main/examples/ocotillo2026).
