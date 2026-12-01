# Quickstart

Install the package, look at what a run would do, then relocate a small test set: the 30 largest events of the 2015
San Ramon swarm in Northern California.

## 1. Install

```bash
git clone --recurse-submodules https://github.com/seismoseo/PocketQuake-global
cd PocketQuake-global
conda env create -f external/PocketQuake/environment.yml   # creates the environment "pocketquake"
conda activate pocketquake
pip install -e .
cp .env.example .env             # then set EQNET_DIR and SKHASH_DIR
```

You also need four external tools: HYPOINVERSE, HypoDD, the PhaseNet+ picker and SKHASH. [Installation](install.md)
explains each step, including the GPU.

## 2. Look before you download

```bash
./examples/sanramon2015.sh
```

This **dry run** downloads nothing heavy. It queries ComCat for the swarm's events, fetches the network's own phase
picks for them, chooses the stations, and prints the plan. Look at `work/sanramon2015/station_table/sensors.csv`: it
lists every station the network picked within 60 km, and says why each one was used or not.

## 3. Run a small test

```bash
LARGEST=30 ./examples/sanramon2015.sh apply
```

`LARGEST=30` keeps only the 30 largest events (M 2.55–3.6), so the run is short. `apply` downloads the waveforms and
runs the whole chain: picking, location, relocation, focal mechanisms, the notebook and the PDF summary.

!!! tip "Check that the GPU is used"
    The cross-correlation of event pairs runs on the GPU. Look for the line `GPU xcorr: ACTIVE` in the output. Without
    it the same work falls back to the CPU, which is much slower for larger sets. See
    [Troubleshooting](troubleshooting.md#the-cross-correlation-runs-on-the-cpu).

## 4. Look at the results

The pipeline writes inside the submodule `external/PocketQuake/external/korea-cluster-relocation/`:

```bash
cd external/PocketQuake/external/korea-cluster-relocation
jupyter lab pipeline/notebooks/03_results_sanramon2015top30.ipynb    # the executed results notebook
ls pipeline/runs/sanramon2015top30/summary/                         # the PDF summary of the run
```

The notebook holds maps and depth sections of every location stage, bootstrap error bars, focal mechanisms,
waveform similarity, and a time-lapse of the sequence. [Outputs](outputs.md) lists every file.

## 5. Your own sequence

Export your events from [ComCat](https://earthquake.usgs.gov/earthquakes/search/) as CSV, then:

```bash
pocketquake-global --name mysequence --region MySequence --work work/mysequence \
    --catalog-csv my_comcat_export.csv --velmodel con --stop-after stations     # inspect the station set
pocketquake-global --name mysequence --region MySequence --work work/mysequence \
    --catalog-csv my_comcat_export.csv --velmodel con --apply                   # run it
```

- `--velmodel con` is a Northern California model. Elsewhere use NCSN's regional model or your own layered model
  ([Velocity models](velocity-models.md)).
- For Southern California events (ComCat ids starting with `ci`) add `--data-service SCEDC`
  ([Catalogs and data centres](data.md)).
- To add later events of a sequence that is still going on, use `--augment`
  ([Following a growing sequence](augment.md)).

`pocketquake-global` and `python -m pqglobal.run` are the same command.

## Next

- [How it works](how-it-works.md): the stages and the rules behind them.
- [Examples](examples/index.md): three Californian sequences, with what each one shows.
