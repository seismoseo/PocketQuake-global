# Examples

Five earthquake sequences of 2026, four in California and one in the Swiss Alps, each run end to end with
PocketQuake-global, and one validation. Each
example page has an **interactive 3-D view** of the relocated sequence that you can rotate and zoom. Each
example comes with a script that holds every setting, its frozen inputs, the reference values of its run, a check
script, figures, an executed notebook, and **its relocated catalog as one CSV that you can download without running
anything**.

| | [Pinnacles](pinnacles2026.md) | [Manhattan Beach](manhattanbeach2026.md) | [Redwood Valley](redwoodvalley2026.md) | [Ocotillo](ocotillo2026.md) | [Les Diablerets](lesdiablerets2026.md) |
|---|---|---|---|---|---|
| role | the benchmark | a one-sided network; a growing sequence | a long sequence; a single-model region | three nearby bursts, ML 3.61–3.77; a growing sequence | data outside the US (SED, EIDA); stations high above sea level |
| mainshock | Mw 4.98, 20 Nov 2026 | Mw 5.01, 28 Nov 2026 | Mw 5.59, 24 Jun 2026 | ML 3.77, 3 Dec 2026 (after an ML 3.61 and an ML 3.64) | ML 3.54, 22 Oct 2026 |
| setting | creeping San Andreas fault | thrust under the sea, offshore Los Angeles | strike-slip beside the creeping Maacama fault | strike-slip beneath the Elsinore fault zone | a strike-slip swarm in the western Swiss Alps |
| events | 176 | 165 (three snapshots, `--augment`) | 381 over five months | 49 (two snapshots, `--augment`) | 47 |
| data centre | NCEDC | SCEDC | NCEDC | SCEDC | ETH, RESIF, INGV (EIDA) |
| velocity model | NCSN, two models across the fault (`ncsn:gab`) | SCSN's Hadley-Kanamori (CSV) | NCSN, one model (`ncsn:maa`) | SCSN's Hadley-Kanamori (CSV) | Bagagli et al. (2025), surface 1.2 km above sea level (CSV) |
| stations | 42 | 89, all on land | 28 | 32 | 62 |
| P picks within 0.1 s of the analysts | 94 % | 83 % | 93 % | 97 % | 96 % |
| relocated with cross-correlation | 172 of 176 | 159 of 165 | 359 of 381 | 48 of 49 | 42 of 47 (39 with cross-correlation data) |
| median 95 % error (dt.cc; east, north, depth) | 9, 8, 21 m | 81, 65, 92 m | 15, 19, 40 m | 5, 5, 12 m | 4, 5, 22 m |
| checked against | LDEO's real-time DD catalog, the fault trace | SCSN's catalog, USGS moment tensors | LDEO's real-time DD catalog, mapped fault traces | SCSN's catalog and first-motion mechanisms, mapped fault traces | SED's catalog and manual picks |
| relocated catalog | [CSV](https://raw.githubusercontent.com/seismoseo/PocketQuake-global/main/examples/pinnacles2026/pinnacles2026_relocated.csv) | [CSV](https://raw.githubusercontent.com/seismoseo/PocketQuake-global/main/examples/manhattanbeach2026/manhattanbeach2026_relocated.csv) | [CSV](https://raw.githubusercontent.com/seismoseo/PocketQuake-global/main/examples/redwoodvalley2026/redwoodvalley2026_relocated.csv) | [CSV](https://raw.githubusercontent.com/seismoseo/PocketQuake-global/main/examples/ocotillo2026/ocotillo2026_relocated.csv) | [CSV](https://raw.githubusercontent.com/seismoseo/PocketQuake-global/main/examples/lesdiablerets2026/lesdiablerets2026_relocated.csv) |

The error bars depend on the network around the sequence: they are smallest where stations surround it and largest
where every station lies on one side (Manhattan Beach).

[San Ramon 2015](sanramon2015.md) is the validation: the 30 largest events of a swarm, against an independent
relocation and the network's analyst picks.

## What every example has

| file | what |
|---|---|
| `examples/<name>.sh` | the run: every setting in one place. `./examples/<name>.sh` is a dry run; `apply` runs it |
| `examples/<name>/comcat_sequence.csv` (+ `.request.json`) | the catalog exactly as ComCat returned it, with the query, the retrieval time and the SHA-256 (Les Diablerets: `sed_catalog.txt`, as SED's event service returned it) |
| `examples/<name>/<name>_relocated.csv` | the relocated catalog of the reference run ([columns](../outputs.md#a-relocated-catalog-in-one-file)) |
| `examples/<name>/reference.json` | the reference values of the run |
| `examples/<name>/check.py` | prints your run's numbers beside the reference values |
| `examples/<name>/figure.py` | the figures on these pages |
| `examples/<name>/<name>.ipynb` | the numbers and figures in one notebook, committed as executed on the reference run |

## Reproducing an example

```bash
./examples/pinnacles2026.sh                  # dry run: catalog, the network's picks, the stations, the plan
CORES=6 ./examples/pinnacles2026.sh apply    # the whole chain
python examples/pinnacles2026/check.py       # your numbers beside the reference values
```

Another PyTorch build or GPU can change a few picks, and the numbers with them: counts by a few events, medians by
milliseconds, positions and widths by metres to tens of metres. The reference runs used PyTorch 2.11 with CUDA 12.8
on an NVIDIA RTX PRO 6000 Blackwell.

**Before you run one,** check the disk ([Installation](../install.md#7-disk)) and the GPU. The runs take hours;
most of it is the cross-correlation and the location bootstrap.
