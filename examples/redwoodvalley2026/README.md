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
```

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
UTC. The pipeline passes it to SKHASH as a null value, and SKHASH then refuses its whole input ("There are null values
in datasets"), so the run stops at the focal mechanisms. The reference run finished the remaining steps with that
magnitude read as 0.0. That is the placeholder the pipeline already uses for events missing from its catalog, and
SKHASH does not use magnitudes for the mechanisms. The fix belongs in the pipeline (korea-cluster-relocation).

## The files

| file | what it is |
|---|---|
| [`../redwoodvalley2026.sh`](../redwoodvalley2026.sh) | the run: every setting of the example in one place |
| `comcat_sequence.csv` (+ `.request.json`) | ComCat's export of 30 Nov 2026, kept unchanged |
| `moment_tensors.csv` (+ `.request.json`) | the mainshock's solutions with nodal planes: USGS Mww, Mwr, Mwb and NCSN's first motions |
| `redwoodvalley2026_relocated.csv` | **the relocated catalog** of the reference run, one row per ComCat event (columns as for Pinnacles); one dt.cc event (nc75407137) has blank errors because none of its 1,000 bootstrap replicas relocated it |
| `reference.json` | the reference run's main numbers, as quoted below |

## Results of the reference run

- **Picks.** PhaseNet+ P picks against NCSN's analyst picks: median 0.01 s, 93.3 % within 0.1 s, over 6,159 pairs.
  Impulsive onsets reach 96.6 % within 0.1 s, emergent ones 75.7 %. S picks: median 0.03 s, 85.7 % within 0.1 s.
- **Locations.**
  - HYPOINVERSE located 380 events (median RMS 0.12 s); HypoDD dt.ct relocated 335 and dt.cc 359.
  - The dt.cc bootstrap's 95 % half-widths are 15, 19 and 40 m (median; east, north, depth).
  - Against LDEO's real-time double-difference catalog the relocation agrees within 129 m horizontally and 271 m
    vertically, event by event with the centroids removed.
- **The mainshock's mechanism.** SKHASH gives 358/88/−179, quality C from 15 polarities, which is 31.6° (Kagan) from
  USGS Mww. All 15 polarities fit USGS Mww, Mwr, Mwb and NCSN's first-motion solution alike, so the first motions
  alone do not resolve the mechanism.
- **Aftershock mechanisms.**
  - Of 351 SKHASH mechanisms, 82 are of quality A or B with a single solution: 58 strike-slip, 18 oblique, 5 normal,
    1 reverse.
  - NCSN computed automatic first-motion mechanisms for 29 of these 82. Ours differ from NCSN's by a median 30.2°
    (Kagan).
- **The fault plane.**
  - The aftershocks dip north-east, not vertically like USGS Mww's NNW plane (331/86). Free plane fits give 334/34
    (this run) and 340/46 (LDEO's catalog).
  - Of the three USGS solutions' NNW planes, Mwb's (326/53) has the most aftershocks within 0.5 km of it: 132,
    against 122 for Mwr and 77 for Mww.
  - Projected up-dip, a plane dipping 41–50° through the hypocenter reaches the surface within about 1.4 km of the
    mapped Maacama fault trace.
