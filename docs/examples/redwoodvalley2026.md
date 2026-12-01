# Redwood Valley 2026: a long sequence on a dipping fault

The 381 USGS ComCat events within 10 km of the Mw 5.59 earthquake of 24 June 2026, 11 km north of Redwood Valley
(Mendocino County, northern California; nc75382936, 15:10:40 UTC), from 30 days before it to 25 November 2026.

What this example adds:

- **NCSN's model for a region with a single model.** NCSN locates events here with its Maacama model, with station
  delays and its own S relation (S = 1.716 P + 0.557 s). `--velmodel ncsn:maa` reads it exactly as NCSN does.
- **A long, small-magnitude sequence:** 381 events over five months, the largest aftershock M 2.6.
- **A dipping strike-slip fault next to a creeping fault.** The aftershocks dip north-east beneath the creeping
  Maacama fault, not vertically.

![Stations, and every event in NCSN's catalog and in this relocation](../images/redwoodvalley2026_overview.png)

*(a) The 28 stations. (b) Every event in NCSN's catalog (open gray) and in this relocation (blue). (c, d) True-scale
sections through the relocated hypocenter, along and across the strike of the USGS Mwb nodal plane.*

## In 3-D

<iframe src="../../interactive/redwoodvalley2026_3d.html" width="100%" height="680" style="border: 1px solid #ddd; border-radius: 4px;"
        title="redwoodvalley2026: interactive 3-D view of the relocated sequence" loading="lazy"></iframe>

*Interactive: the relocated sequence with the NNW planes of USGS Mwb (53°) and Mww (86°), and the Maacama fault traces at the surface. Seen along strike, the events follow the gently dipping Mwb plane, not the near-vertical one. Drag to rotate, scroll to zoom, double-click to reset. Hover over an event for its time,
magnitude and 95 % errors. Click a legend entry to hide or show it: **ComCat (the network's locations)** is hidden at
first; show it to compare the network's catalog with the relocation. True scale; depth below sea level; km from
ComCat's mainshock epicenter. [Open it full screen](../interactive/redwoodvalley2026_3d.html).*

## Settings

| | |
|---|---|
| data | NCEDC: NCSN's picks, the stations, the waveforms |
| stations | the 28 that NCSN picked within 60 km |
| velocity model | NCSN's Maacama model, `ncsn:maa` ([Velocity models](../velocity-models.md#a-region-with-one-model)) |
| onset window | pairs with an event of M ≥ 2 cross-correlated on the onset |

## Results

- **Picks:** PhaseNet+ P picks against NCSN's analyst picks: median 0.01 s, 93.3 % within 0.1 s over 6,159 pairs
  (impulsive onsets 96.6 %, emergent 75.7 %). S picks: median 0.03 s, 85.7 % within 0.1 s.
- **Locations:** HYPOINVERSE located 380 events (median RMS 0.12 s); HypoDD dt.ct relocated 335 and dt.cc 359. The
  dt.cc bootstrap's 95 % errors are 15, 19 and 40 m (median; east, north, depth).
- **The mainshock's mechanism:** SKHASH gives 358/88/−179, quality C from 15 polarities, 31.6° from the USGS Mww. All 15
  polarities fit the USGS Mww, Mwr and Mwb solutions and NCSN's first-motion solution alike, so the first motions
  alone do not resolve it.
- **Aftershock mechanisms:** of 351, 82 are of quality A or B with a single solution: 58 strike-slip, 18 oblique,
  5 normal, 1 reverse. For the 29 of them that NCSN also solved, ours differ from NCSN's by a median 30° (Kagan).

## Against an independent relocation

![The same events in NCSN's catalog, LDEO's real-time DD and this relocation](../images/redwoodvalley2026_ldeo_ddrt.png)

LDEO's real-time double-difference catalog holds every event. On the 357 events relocated by both, ours and LDEO's
differ by a median 127 m horizontally and 270 m vertically, event by event, after removing each cloud's centroid. Both
are about equally sharp: across the USGS Mwb plane the first-30-day aftershocks spread 327 m in ours and 315 m in
LDEO's, against 440 m in NCSN's catalog. NCSN's mainshock lies about 2 km below its own aftershock band; LDEO's and
ours lie on it.

## The fault plane

![Map and the section across strike, with the mechanisms](../images/redwoodvalley2026_map_section.png)

- **The aftershocks dip north-east, not vertically** like the USGS Mww's NNW plane (331/86). Planes fitted to the same
  222 first-30-day aftershocks give 334/34 (this run), 339/37 (LDEO's) and 343/41 (NCSN's).
- **Of the three USGS solutions' NNW planes, Mwb's (326/53) fits best:** 132 aftershocks lie within 0.5 km of it,
  against 122 for Mwr and 77 for Mww.
- **The mechanisms on that band are steeper than the band:** their NNW planes dip a median 77°, nearer the Mww's 86°
  than the band's 53°. The band may be a zone of steep strike-slip fractures stepping down to the north-east.
- **Projected up-dip,** Mwb's plane reaches the surface 5.1 km south-west of the hypocenter, about 2 km short of the
  mapped Maacama fault traces (7.1–7.3 km); a plane dipping about 43° would reach them. The sequence is consistent
  with the Maacama fault zone dipping north-east beneath its creeping trace.

![The sequence on the USGS Mwb plane, seen face-on from the hanging wall](../images/redwoodvalley2026_fault_plane.png)

*The events within 0.5 km of the Mwb plane, seen face-on from the hanging wall: (a) all, by time after the mainshock;
(b) the first week, with its density. The aftershocks are densest at and just below the hypocenter, so no
aftershock-free patch outlines the rupture; the first day's aftershocks span 4.1 by 4.7 km, about the size of a
10 MPa crack with the mainshock's moment.*

## Run it

```bash
./examples/redwoodvalley2026.sh                 # dry run: catalog, NCSN's picks, the 28 stations, the plan
CORES=2 ./examples/redwoodvalley2026.sh apply   # download and the whole chain
python examples/redwoodvalley2026/check.py      # your numbers beside the reference values
python examples/redwoodvalley2026/figure.py     # the four figures
```

Needs about 240 GB of disk (229 GB of it the cross-correlation cache) and network access to NCEDC. The main steps of
the reference run (2 workers) took about 15 hours in all: 3.4 h of cross-correlation for 72,010 event pairs, and
10.5 h of location bootstrap, whose time grows steeply with the number of events.

**One event without a magnitude.** ComCat lists one event without a magnitude (nc75383741). The pipeline gives such an
event a placeholder magnitude for SKHASH, which does not use magnitudes for the mechanisms.

**Download the relocated catalog:**
[`redwoodvalley2026_relocated.csv`](https://raw.githubusercontent.com/seismoseo/PocketQuake-global/main/examples/redwoodvalley2026/redwoodvalley2026_relocated.csv):
381 events, 359 relocated with cross-correlation; median 95 % errors 15 m east, 19 m north and 40 m in depth.

Every input and file, with the full analysis: [`examples/redwoodvalley2026/`](https://github.com/seismoseo/PocketQuake-global/tree/main/examples/redwoodvalley2026).
