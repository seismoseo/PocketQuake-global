# Troubleshooting

## `PocketQuake submodule missing at .../external/PocketQuake`

The submodules were not cloned. From the repository root:

```bash
git submodule update --init --recursive
```

The same message after `pip install .`: install in editable mode instead (`pip install -e .`). A regular install
copies the package away from its submodules.

## `No module named 'pipeline'`

Import `pqglobal` first (the command does): it puts PocketQuake and its pipeline on the Python path. If you call the
pipeline's own code from a script, `import pqglobal` at the top.

## `hyp1.40` / `hypoDD` / `ph2dt`: command not found

The compiled tools must be on `PATH` ([Installation](install.md#4-the-external-tools)):

```bash
which hyp1.40 ph2dt hypoDD ncsn2pha
```

## `EQNet (PhaseNet+) requires EQNET_DIR` / `Focal-mechanism stage requires SKHASH_DIR`

Set both in `.env` at the repository root:

```bash
EQNET_DIR=/path/to/EQNet
SKHASH_DIR=/path/to/SKHASH/src/SKHASH      # the folder that holds SKHASH.py
```

PhaseNet+ also needs its weights in `$EQNET_DIR/docs/model_phasenet_plus/model_99.pth`.

## The cross-correlation runs on the CPU

The log says `GPU xcorr: UNAVAILABLE in this env → CPU fallback`, or the line `GPU xcorr: ACTIVE` is missing. The
environment's PyTorch cannot use the card:

```bash
python -c "import torch; print(torch.cuda.is_available(), torch.cuda.get_arch_list())"
```

- Install a PyTorch build that supports the card, e.g. CUDA 12.8 for an RTX Blackwell (`sm_120`)
  ([Installation](install.md#3-the-gpu)).
- A container or sandbox may hide the GPU; run outside it.

The results are the same on the CPU; only the time differs.

## No picks, or no stations

- **`[picks]` reports no picks.** The pick service is chosen from the ComCat ids (`nc`/`bk` → NCEDC, `ci` → SCEDC). For
  other networks, name the service with `--picks-service`. A network that serves no picks over FDSN cannot be used yet.
- **Southern California events get no stations or waveforms.** Add `--data-service SCEDC`; the default is NCEDC.
- **Fewer stations than expected.** Read `station_table/sensors.csv`: it lists every picked sensor within the radius
  and why it was not used (`vertical-only`, `below 100 sps`, …). Picked stations the data centre has no metadata for
  are listed as `no station metadata at <service>`.

## A data centre times out

The package sends bulk requests of 40 sensors, at most two at a time. If a centre is slow or a request fails, rerun:
stages 1–3 and every finished event are reused, so only the missing parts are fetched again.

## The last events have fewer records

The data centre may not have archived them yet. Rerun later, or follow the sequence with
[`--augment`](augment.md).

## `--velmodel ncsn:<code> needs --ncsn-multmod`

Download NCSN's HYPOINVERSE package and point `--ncsn-multmod` at its `multmod5a.hyp`
([Velocity models](velocity-models.md#ncsncode-ncsns-own-setup)). The example scripts do this for you.

## The disk fills up

The cross-correlation trace cache (`pipeline/runs/<name>/wf_interp_cache/`) takes most of the space and grows with
reruns. Delete it when a run is final ([Outputs](outputs.md#disk)).

## The notebook or the PDF is missing

- **The PDF summary** needs tectonic; without it, only the PDF is skipped.
- **The notebook** is executed at the end of the run. If it failed, its error is in the run's log; rerun it with
  `jupyter nbconvert --to notebook --execute --inplace pipeline/notebooks/03_results_<name>.ipynb` from
  `external/PocketQuake/external/korea-cluster-relocation/`.

## Something else

PocketQuake's [troubleshooting page](https://pocketquake.readthedocs.io/en/latest/TROUBLESHOOTING/) covers the shared
pipeline in more detail; skip its entries about the Korean data portals. Or open an
[issue](https://github.com/seismoseo/PocketQuake-global/issues).
