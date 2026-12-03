# The Ocotillo 2026 example

Two ML 3.6 earthquakes 5.6 days apart, 26 km north-west of Ocotillo in southern California: ci41580392 (ML 3.61,
26 November 2026, 07:20:40 UTC) and ci41584152 (ML 3.64, 1 December 2026, 22:52:56 UTC). Each was followed by a short
burst of small events. The catalog holds the 26 USGS ComCat events within 10 km of the ML 3.64, from 30 days before it
to 2 December 10:51 UTC, as exported on 2 December 2026.

What this example adds beside [Pinnacles](../pinnacles2026/README.md),
[Manhattan Beach](../manhattanbeach2026/README.md) and [Redwood Valley](../redwoodvalley2026/README.md):
- **The smallest sequence.** It has 26 events, M 0.84–3.64.
- **Two events of the same size in nearly the same place.** Their distance is measured within each of the 1,000
  bootstrap replicas, which relocate both events together, so the distance comes with its own 95 % range.
- **Which nodal plane the aftershocks follow.** SCSN's first-motion solution has two near-vertical planes. The
  arrangement of the seven aftershocks of the ML 3.64 picks one of them.

## Run it

From the repository root, with the environment and tools of the main README's Install section:

```bash
./examples/ocotillo2026.sh                 # dry run: catalog, SCSN picks, the 32 stations, the plan
CORES=2 ./examples/ocotillo2026.sh apply   # download and the whole chain
python examples/ocotillo2026/check.py      # this run's numbers beside the reference values
python examples/ocotillo2026/figure.py     # the three figures, into work/ocotillo2026a/
```

Or open [`ocotillo2026.ipynb`](ocotillo2026.ipynb) from this folder: the same numbers and figures in one notebook,
through the same functions.

**Needs:**
- a GPU that PyTorch can use;
- network access to SCEDC;
- about 20 GB of disk, mostly the cross-correlation trace cache (19 GB).

**Run times of the reference run** (6 cross-correlation workers):

| step | time |
|---|---|
| download | 7 min |
| picking | 3 min |
| cross-correlation (325 pairs, 32 stations) | 4.5 min |
| dt.cc | 14 s |
| mechanisms | 1 min |
| location bootstrap | 6 min (dt.ct) + 16 min (dt.cc) |

The reference run's bootstrap was started by hand, with 16 workers for each of dt.ct and dt.cc at the same time.
The script runs it with `CORES` workers, so it takes longer there.

## The files

| file | what it is |
|---|---|
| [`../ocotillo2026.sh`](../ocotillo2026.sh) | the run: every setting of the example in one place |
| `comcat_sequence.csv` (+ `.request.json`) | ComCat's export of 2 Dec 2026, kept unchanged |
| `scsn_hk.csv` | SCSN's routine 1-D model, Hadley–Kanamori (Hutton et al. 2010, Table 5), as for Manhattan Beach |
| `scsn_mechanisms.csv` (+ `.request.json`) | SCSN's automatic first-motion mechanisms posted in ComCat, for 18 of the 26 events; ComCat lists no moment tensor for any of them |
| `usgs_qfaults.geojson` (+ `.request.json`) | the USGS Quaternary fault traces around the sequence (Elsinore fault zone, Coyote Mountain section, and others) |
| `ocotillo2026.ipynb` | the numbers and figures in one notebook (committed as executed on the reference run) |
| `ocotillo2026_relocated.csv` | **the relocated catalog** of the reference run, one row per ComCat event (columns as for Pinnacles); ci41360071, 8.4 km from the others, was not relocated |
| `reference.json` | the reference values that `check.py` prints beside a run's own |
| `check.py` | the numbers of a run (and `--write-catalog`, the relocated catalog): picks against SCSN's analyst picks, located events, locations against SCSN's catalog, the two ML 3.6 events, the two bursts, mechanisms, which of the ML 3.64's planes the aftershocks follow, the nearest mapped trace of the Elsinore fault zone |
| `geometry.py` | positions from the ML 3.64's relocated hypocenter, the two bursts, the bootstrap replicas of every event, plane coordinates, faulting style, Kagan angles, the nearest mapped trace, mechanisms drawn in map view or in a vertical section |
| `figure.py` | the three figures: stations and every relocated event; the two bursts in map, sections and time; the mechanisms |

Each `.request.json` records where its file came from (URL or query), when it was retrieved, and its SHA-256.

## Results of the reference run

- **Picks.** PhaseNet+ P picks against SCSN's analyst picks: median 0.01 s, 96.8 % within 0.1 s, over 93 pairs.
  Impulsive onsets reach 98.1 % within 0.1 s, emergent ones 95.0 %. S picks: median 0.04 s, 73.3 % within 0.1 s,
  over 165 pairs.
- **Locations.**
  - HYPOINVERSE located all 26 events (median RMS 0.13 s); HypoDD dt.ct relocated 24 and dt.cc 25, of which 24 have
    cross-correlation data. ci41584120, 4.2 h before the ML 3.64 and 3.0 km west-north-west of the others in SCSN's
    catalog, was relocated with catalog differential times only.
  - The dt.cc bootstrap's 95 % half-widths are 6, 6 and 18 m (median; east, north, depth).
  - Against SCSN's catalog, the relocated events lie a median 1.7 km deeper, 0.16 km west and 0.27 km north. After
    removing each cloud's centroid, the two differ event by event by a median 260 m horizontally and 585 m vertically.
    The depth offset is the same as in the Manhattan Beach example with the same model: the pipeline weights S picks
    like P picks, where SCSN weights S less ([Known limitations](../../docs/limitations.md)). It does not change the
    positions of the events relative to each other.
- **The two ML 3.6 events.**
  - They are 111 m apart (95 %: 36–177 m), 43 m horizontally (19–64 m).
  - The ML 3.64 is 102 m deeper than the ML 3.61, but the 95 % range (−12 to 173 m) includes zero, so which one is
    deeper is not resolved.
  - SCSN's catalog puts them 415 m apart, with the ML 3.64 380 m shallower.
- **The two bursts.** The November burst has 15 events (26–28 November, with the ML 3.61), the December one 8 (the
  ML 3.64 and the 7 after it, to 2 December 08:21 UTC).
  - The December burst lies 253 m below the November one (95 %: 233–267 m), 89 m away horizontally.
  - The November events stay close to the ML 3.61 (median 118 m from it). The December events spread farther
    (median 246 m from the ML 3.64).
- **Mechanisms.**
  - Of 25 SKHASH mechanisms, 17 are of quality A or B with a single solution: 15 strike-slip, 1 oblique, 1 reverse.
  - SCSN computed automatic first-motion mechanisms for 18 events. On the 14 events with both, ours differ from
    SCSN's by a median 16.1° (Kagan).
  - The ML 3.61: 146/81/−173, quality A from 31 polarities, 2.0° from SCSN's solution. The ML 3.64: 320/88/172,
    quality A from 30 polarities, 12.3° from SCSN's. The two events' mechanisms differ by 12.4° (ours) and 18.7°
    (SCSN's): nearly the same strike-slip mechanism.
- **The fault plane.** SCSN's solution of the ML 3.64 has a plane striking north-east (40/89) and one striking
  north-west (130/89).
  - The seven December aftershocks follow the NE plane through the ML 3.64: they lie a median 32 m from it, against
    162 m from the NW plane. The plane fitted through them strikes 24° and dips 89° (strike 20–26°, 16–84 % over
    1,000 resamples of the events), 16° from the NE plane. Seven events are few: this describes their arrangement,
    and is not a measurement of the fault.
  - On the NE plane the slip would be left-lateral.
  - The 13 November events after the ML 3.61 do not choose: they lie about equally near its two planes (67 and 71 m),
    and the plane fitted through them is 42–48° from both.
- **The mapped Elsinore fault.** The ML 3.64's relocated epicenter lies 40 m from a mapped trace of the Coyote
  Mountain section of the Elsinore fault zone, which strikes 166° there; the sequence lies 12.6 km below it (11.5 km
  in SCSN's catalog). This run's epicenters are shifted about 0.3 km from SCSN's (above), so this places the sequence
  beneath the mapped fault zone, not under one strand. The NE plane crosses the trace at 54°, the NW plane at 36°. A steep
  left-lateral fault striking north-east, beside the right-lateral Elsinore fault zone, is one reading; these data do
  not show how such a fault connects to the mapped one at depth.

**What this example does not settle:**
- which plane slipped in the two ML 3.6 events themselves: both mechanisms have two steep planes, and only the seven
  December aftershocks, not the mechanisms, point to the NE plane;
- the depth order of the two ML 3.6 events (above);
- the absolute depths: the relocation lies about 1.7 km below SCSN's catalog; the 253 m between the bursts is a
  relative difference and does not depend on that;
- a comparison with moment tensors: ComCat lists none for these events, so the mechanisms are compared only with
  SCSN's automatic first-motion solutions.

![Stations, and every event in SCSN's catalog and in this relocation](../../docs/images/ocotillo2026_overview.png)

**`ocotillo2026_overview.png`.** (a) The 32 stations. (b) Every event in SCSN's catalog (open gray) and in this
relocation (blue); symbol size grows with magnitude; vermilion: the mapped traces of the Coyote Mountain section of
the Elsinore fault zone (USGS Quaternary faults). (c, d) True-scale sections through the ML 3.64's relocated
hypocenter (star), along the strike of its NE plane (40°, B–B′) and across it (A–A′), with every event.

![The two bursts: map, sections across both planes, and depth against time](../../docs/images/ocotillo2026_bursts.png)

**`ocotillo2026_bursts.png`.** The events with cross-correlation data, blue for 26–28 November and vermilion for 1–2
December. (a) Map, in metres from the ML 3.64's relocated hypocenter, with its two nodal planes (SCSN's first
motions) and the mapped traces of the Coyote Mountain section at the surface, 12.6 km above. (b) The section across
the NE plane and (c) across the NW plane: each plane is the vertical line through 0. (d) Height above the ML 3.64
against hours after each burst's ML 3.6; dashed: each burst's mean. Bars: the 95 % bootstrap errors.

![The reliable mechanisms in map view and in the section across the NE plane](../../docs/images/ocotillo2026_mechanisms.png)

**`ocotillo2026_mechanisms.png`.** SKHASH's mechanisms of quality A or B with a single solution, coloured by class:
within 30° (Kagan) of SCSN's solution of the ML 3.64 ("like the ML 3.64"), other strike-slip or oblique, reverse.
(a) Map (lower hemisphere); large: the two ML 3.6 events. (b) The section across the NE plane, mechanisms seen from
the side (the hemisphere behind the section). (c) The two ML 3.6 events: SCSN's automatic first-motion solution and
this run's.
