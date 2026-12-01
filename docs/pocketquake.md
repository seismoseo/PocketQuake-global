# PocketQuake and PocketQuake-global

PocketQuake-global grew out of [PocketQuake](https://pocketquake.readthedocs.io/), a package for Korean earthquake
sequences. You do not need to know PocketQuake to use PocketQuake-global; this page is for readers who do, or who wonder
which parts are shared.

## What is shared

Everything after the waveforms are on disk is PocketQuake's pipeline, unchanged: PhaseNet+ picking, HYPOINVERSE,
HypoDD with catalog and cross-correlation data, SKHASH, the bootstrap errors, the results notebook, the PDF summary,
and the augmentation of a run. PocketQuake (v1.18.1 or later) is a git submodule of PocketQuake-global,
`external/PocketQuake`, and brings the pipeline (`korea-cluster-relocation`) with it.

## What PocketQuake-global adds

| | PocketQuake (Korea) | PocketQuake-global |
|---|---|---|
| catalog | a CSV of events, e.g. from the Korea Meteorological Administration | USGS ComCat (CSV export or query), UTC |
| waveforms | KMA's NECIS portal (an account and browser automation), the STP archive, KIGAM | any FDSN data centre, through ObsPy; no account |
| stations | the network's stations within a radius of the epicenter | the stations the network itself picked for the events, within a radius, with three components at ≥ 100 samples/s ([Catalogs and data centres](data.md#the-stations)) |
| the network's picks | — | fetched from the network's FDSN event service; they choose the stations and check the automatic picks |
| waveform handling | per the Korean archives | divided by the signed sensitivity, rotated to Z/N/E with the metadata's orientation |
| velocity models | Korean 1-D models (Kim 1983, Kim et al. 2011) | NCSN's built-in CON, NCSN's own regional models with their station delays and two-model setups, or any layered model ([Velocity models](velocity-models.md)) |
| augmentation | adds the events of a newer catalog | the same, and also merges ComCat exports by event id, refetches the network picks of the new days, and extends the onset-window list ([Following a growing sequence](augment.md)) |

## What PocketQuake-global does not use

- PocketQuake's Korean data sources (NECIS, STP, KIGAM), their credentials and tools (Playwright, `mseed2sac`,
  `bsdtar`, the STP client).
- PocketQuake's Python relocation backends (HypoSVI, relocDD-py): `pocketquake-global` runs the HYPOINVERSE and HypoDD
  chain.
- The `pocketquake.sh` wrapper: `pocketquake-global` replaces it.

The pipeline still lives in a folder named `korea-cluster-relocation`, and some of its files keep Korean names (for
example `kma_waveforms/` for the downloaded waveforms); they hold whatever data PocketQuake-global puts there.
