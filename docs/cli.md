# Command reference

```bash
pocketquake-global --name NAME --region REGION --work DIR
                   (--catalog-csv FILE | --usgs-box LAT0,LAT1,LON0,LON1 --start T --end T)
                   --velmodel MODEL [options] [--apply]
```

`pocketquake-global` and `python -m pqglobal.run` are the same command. Without `--apply` it runs stages 1–3
(catalog, network picks, stations) and prints the cluster it would build; nothing heavy is downloaded.

## Required

| option | meaning |
|---|---|
| `--name NAME` | the cluster's name, a lower-case slug, e.g. `pinnacles2026`; names the run folder and the notebook |
| `--region REGION` | the display name, e.g. `Pinnacles2026`; prefixes the cluster's source folder and HYPOINVERSE's files |
| `--work DIR` | the folder for stages 1–3: catalog, network picks, station table; reused on a rerun |
| `--catalog-csv FILE` | a USGS ComCat CSV export, or an FDSN event service's text export such as SED's ([Catalogs](data.md#an-fdsn-event-services-text-export-eg-seds)); or use `--usgs-box` |
| `--usgs-box LAT0,LAT1,LON0,LON1` | query ComCat in this box (with `--start` and `--end`) |
| `--velmodel MODEL` | `con`, `ncsn:<code>`, or a CSV of layers ([Velocity models](velocity-models.md)) |

## Catalog

| option | default | meaning |
|---|---|---|
| `--start`, `--end` | | catalog time window, UTC (`YYYY-MM-DD[THH:MM:SS]`), with `--usgs-box` |
| `--minmag M` | | the smallest magnitude, with `--usgs-box` |
| `--largest N` | all | keep only the N largest events, e.g. for a test |

## Data centres and stations

| option | default | meaning |
|---|---|---|
| `--picks-service S` | from the event ids | FDSN event service with the network's picks: NCEDC for `nc`/`bk` ids, SCEDC for `ci`, ETH for SED's ids (`smi:ch.ethz.sed/...`) |
| `--data-service S` | `NCEDC` | FDSN station and dataselect service; `SCEDC` for Southern California; `eida-routing` for Europe (each network from its own EIDA data centre) |
| `--radius-km R` | 60 | use the stations the network picked within R km of the catalog centroid |
| `--min-sps F` | 100 | three-component sensors at F samples/s or more |
| `--pre`, `--post` | 240, 360 | waveform window: seconds before and after the origin |
| `--fetch-workers N` | 2 | events downloaded at a time |

## Velocity model

| option | default | meaning |
|---|---|---|
| `--ncsn-multmod FILE` | | NCSN's `multmod5a.hyp` (NCEDC's HYPOINVERSE package), for `--velmodel ncsn:<code>` |
| `--alternate-extra FILE` | | stations to add to NCSN's alternate-model list (`STA   NET  A` lines) |
| `--vpvs R` | 1.747 (NCSN's own with `ncsn:`) | Vp/Vs for S and for HypoDD |
| `--con-layers a,b,c,d` | `5,8,5,1` | layers per gradient segment when cutting CON (20 in all at most, half-space included) |

## Cross-correlation and computation

| option | default | meaning |
|---|---|---|
| `--onset-mag M` | 2.0 | pairs with an event of magnitude ≥ M are cross-correlated on the onset only (±0.05 s, 1–40 Hz instead of ±0.5 s, 5–20 Hz); `none` turns it off |
| `--cores N` | 2 | worker cap for the cross-correlation and the location bootstrap; each worker needs memory |
| `--s-on-t` | off | measure S on the transverse component ([S on the transverse component](orientation.md)) |
| `--orientation-csv FILE` | | residual misorientation table; implies `--s-on-t` |
| `--orientation-missing` | `error` | `error`, `zero` or `skip` for sensor epochs the table lacks |
| `--rotation-reference LAT,LON` | each event | one source point for the R/T back azimuths |

## Control

| option | meaning |
|---|---|
| `--stop-after STAGE` | stop after `catalog`, `picks` or `stations` (default: `run`, everything) |
| `--augment` | add the new events of `--catalog-csv` to the cluster `--name` ([Following a growing sequence](augment.md)) |
| `--apply` | download and run; without it, only stages 1–3 and the plan |

## Environment variables

| variable | meaning |
|---|---|
| `EQNET_DIR` | the EQNet clone (PhaseNet+), in `.env` |
| `EQNET_WEIGHTS` | other PhaseNet+ weights (optional) |
| `SKHASH_DIR` | the folder that holds `SKHASH.py`, in `.env` |
| `HELVETICA_DIR` | Helvetica fonts for the figures (optional) |
| `XCORR_VRAM_FRACTION`, `XCORR_VRAM_CAP` | GPU memory limits of the cross-correlation, as shares of the free memory and of the card |

## Examples

```bash
# Northern California, query by box, the built-in model, a quick subset
pocketquake-global --name sanramon2015 --region SanRamon2015 --work work/sanramon2015 \
    --usgs-box 37.75,37.83,-122.01,-121.91 --start 2015-10-01 --end 2015-12-01 \
    --velmodel con --largest 30 --apply

# Northern California, NCSN's two-model setup across the San Andreas fault
pocketquake-global --name pinnacles2026 --region Pinnacles2026 --work work/pinnacles2026 \
    --catalog-csv examples/pinnacles2026/comcat_sequence.csv --cores 6 \
    --velmodel ncsn:gab --ncsn-multmod work/ncsn_hypoinverse/multmod5a.hyp \
    --alternate-extra examples/pinnacles2026/alternate_extra_newer_stations.txt --apply

# Southern California: SCEDC, and a layered model from a file
pocketquake-global --name manhattanbeach2026a --region ManhattanBeach2026A --work work/manhattanbeach2026a \
    --catalog-csv examples/manhattanbeach2026/comcat_sequence.csv --data-service SCEDC \
    --velmodel examples/manhattanbeach2026/scsn_hk.csv --vpvs 1.73 --apply

# the same cluster, two days later
pocketquake-global --name manhattanbeach2026a --region ManhattanBeach2026A --work work/manhattanbeach2026a \
    --catalog-csv examples/manhattanbeach2026/comcat_sequence_c.csv --data-service SCEDC \
    --velmodel examples/manhattanbeach2026/scsn_hk.csv --vpvs 1.73 --augment --apply
```

!!! note "The last example skips snapshot B"
    It adds everything after the first catalog at once. The example's reference run went through B first, so it also
    keeps one small event of B that ComCat deleted later ([Following a growing sequence](augment.md#events-comcat-changed)).
