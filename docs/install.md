# Installation

PocketQuake-global runs on Linux. It needs a conda environment, a GPU that PyTorch can use (recommended), and four
external tools. No data-centre account is needed.

## 1. Clone with the submodules

```bash
git clone --recurse-submodules https://github.com/seismoseo/PocketQuake-global
cd PocketQuake-global
```

The relocation pipeline comes in nested git submodules: `external/PocketQuake`, and inside it
`external/PocketQuake/external/korea-cluster-relocation`. If you cloned without `--recurse-submodules`:

```bash
git submodule update --init --recursive
```

## 2. The environment

```bash
conda env create -f external/PocketQuake/environment.yml   # the environment "pocketquake"
conda activate pocketquake
pip install -e .
```

The environment brings ObsPy, PyTorch, the notebook tools and the plotting libraries.

- **Skip the lines about `necis-downloader` and Playwright** in that file's header. They serve the Korean data portal
  of PocketQuake, which PocketQuake-global does not use.
- **Install in editable mode only (`pip install -e .`).** The package finds the pipeline in its submodules. A regular
  `pip install .` copies the package away from them, and `import pqglobal` then reports the submodule as missing.

The install provides the command `pocketquake-global` (the same as `python -m pqglobal.run`).

## 3. The GPU

The cross-correlation of all event pairs runs on the GPU through PyTorch. PyTorch must support your card: install a
CUDA build that matches it, for example CUDA 12.8 for an NVIDIA RTX Blackwell card.

```bash
pip install --upgrade --index-url https://download.pytorch.org/whl/cu128 torch
python -c "import torch; print(torch.cuda.is_available(), torch.cuda.get_device_name(0))"
```

Without a usable GPU the pipeline falls back to the CPU. The differential times are the same, but the run takes days
instead of an hour for a sequence of a few hundred events. Each run prints `GPU xcorr: ACTIVE` when the GPU is used.

On a GPU shared with other jobs, limit the cross-correlation's GPU memory:

```bash
export XCORR_VRAM_FRACTION=0.1 XCORR_VRAM_CAP=0.15   # batches up to 10 % of the free memory, the process up to 15 % of the card
```

The differential times do not depend on these limits.

## 4. The external tools

| tool | for | where it must be |
|---|---|---|
| `hyp1.40` (HYPOINVERSE-2000) | absolute locations | on `PATH` |
| `ph2dt`, `hypoDD`, `ncsn2pha` (the HypoDD distribution) | relative relocation | on `PATH` |
| EQNet, with the PhaseNet+ weights | phase picking, first-motion polarities | `EQNET_DIR` in `.env` |
| SKHASH | focal mechanisms | `SKHASH_DIR` in `.env` |

### HYPOINVERSE

From the [USGS HYPOINVERSE page](https://www.usgs.gov/software/hypoinverse-earthquake-location):

```bash
tar xf hyp1.40.tar.gz && cd hyp1.40/source
make                    # gfortran
cp hyp1.40 ~/bin/       # somewhere on PATH
```

### HypoDD

From [Felix Waldhauser's HypoDD page](https://www.ldeo.columbia.edu/~felixw/hypoDD.html):

```bash
tar xf HYPODD_1.3.tar.gz && cd HYPODD/src
make
cp hypoDD/hypoDD ph2dt/ph2dt ncsn2pha/ncsn2pha ~/bin/
```

!!! note "Array sizes"
    HypoDD's array limits are set at compile time. For sequences of a few hundred events with cross-correlation data,
    the pipeline detects an overflow of the SVD solver and switches to the LSQR solver by itself.

### EQNet and the PhaseNet+ weights

```bash
git clone https://github.com/AI4EPS/EQNet.git
cd EQNet
pip install -r requirements.txt
mkdir -p docs/model_phasenet_plus
gh release download PhaseNet-Plus-v1 --repo AI4EPS/EQNet --pattern model_99.pth --dir docs/model_phasenet_plus
```

(Or download `model_99.pth` from the EQNet release page in a browser.) PhaseNet+ gives each pick a first-motion
polarity and an amplitude, which the focal mechanisms need.

### SKHASH

```bash
git clone https://code.usgs.gov/esc/SKHASH.git
ls SKHASH/src/SKHASH/SKHASH.py        # SKHASH_DIR is the folder that holds SKHASH.py
```

## 5. The `.env` file

```bash
cp .env.example .env
```

Then set the two paths:

```bash
EQNET_DIR=/path/to/EQNet
SKHASH_DIR=/path/to/SKHASH/src/SKHASH
```

`.env` is read when the package is imported; variables already set in your shell take precedence. It is not
committed to git.

## 6. Optional

- **The PDF summary** is compiled with [tectonic](https://tectonic-typesetting.github.io/). Without it the run still
  finishes; only the PDF is skipped.
- **PyGMT** draws the Pinnacles benchmark's figures: `conda install -c conda-forge pygmt`.
- **Helvetica** for the figures: `HELVETICA_DIR` in `.env` (DejaVu Sans otherwise).
- **The offline tests** need no network and no seismic tools:

    ```bash
    pip install -e '.[test]'
    pytest -q tests
    ```

- The example scripts use `curl`, `unzip` and `sha256sum` (or `shasum`) to fetch NCSN's velocity-model package.

## 7. Disk

Plan for a lot of disk on the drive that holds the clone: the pipeline writes inside the submodule. Most of it is the
cross-correlation trace cache. The Pinnacles benchmark (176 events, 42 stations) uses about 170 GB, of which the cache
takes 157 GB; Redwood Valley (381 events) about 240 GB. Delete the cache when a run is final
([Outputs](outputs.md#disk)).

## Check the install

```bash
python -c "import pqglobal; print(pqglobal.__version__)"
which hyp1.40 ph2dt hypoDD ncsn2pha
./examples/sanramon2015.sh          # a dry run: catalog, picks and stations, nothing heavy downloaded
```

Then continue with the [Quickstart](quickstart.md).
