# Environment and Tooling

## Python Environment Contract

[requirements.lock.txt](../requirements.lock.txt) records the numerical replay environment as Python 3.10.12 with:

- NumPy 2.2.6;
- SciPy 1.15.3;
- Matplotlib 3.10.9;
- Drake 1.51.1.

It is a four-package lock, not a complete dependency manifest for every script in the repository. Its first comment line says the replay harness was verified “12/12” under these versions. That statement predates the current 21-cell manifest and does not describe this tree, where 14 of 21 probes pass.

The local workspace venv used during documentation validation reports:

- Python 3.12.16;
- NumPy 2.2.6;
- SciPy 1.15.3;
- Matplotlib 3.10.9;
- Drake 1.51.1 (`pydrake`);
- pytest 9.2.0;
- Pillow 13.0.0;
- SymPy missing;
- PyArrow missing.

This environment is sufficient for the main NumPy/SciPy/Drake code and most tests, but not for:

- `tier1_sheaf/symbolic/manifest.py`, `tier1_sheaf/tests/test_manifest.py`, `tier1_sheaf/campaign/m17_rate_correlation.py`, `tier1_sheaf/campaign/w3_verify.py`, and `research/references/verify_sheaf.py`, which require SymPy;
- `tier2_drake/blind_harbor/ws0.py`, which requires PyArrow for Parquet.

The package versions match the lock; the Python version (3.12 against 3.10) does not. The Tier-1 replay probes still match their records to `1e-9` in this environment, and the Drake probes match to `1e-6` when run against the code at Git `HEAD`, so the interpreter difference is not what makes the Drake rows fail.

## `PYTHONPATH`

Set the simulation root explicitly:

```bash
export PYTHONPATH="$PWD/simulations"
export PYTHONDONTWRITEBYTECODE=1
```

This is required because the packages are siblings under `simulations/` and import one another by top-level name. Many drivers also insert the absolute path `/home/hadi/WorkSpace/Anholonomy/simulations` into `sys.path` themselves.

## Fixed Repository Location

135 Python files contain the absolute root `/home/hadi/WorkSpace/Anholonomy`. The code therefore runs only at that location. The breakdown is in [Simulation Source](02-simulations.md#absolute-repository-root).

## Development Container

The development-container files are not present in this checkout. Git tracks only two things about them:

- `.gitmodules`, which declares the submodule `DevContainers` with the URL `git@github.com:Hadi-Hajieghrary/DevContainers.git`;
- the submodule pointer, at commit `a4f0d92e3e3ba646aee69fac4de5413d91917964`.

In the current tree the submodule is not initialized: `git submodule status` prints that commit with a leading `-`, and `DevContainers/` is an empty directory. There is no root `.devcontainer/` folder either. The working directory used before 2026-11-30 had both: an initialized `DevContainers/` checkout on its `Drake` branch, and an untracked root `.devcontainer/` that was a byte-identical copy of `DevContainers/.devcontainer/`. Neither was carried over when the tree was moved into this fresh clone.

To obtain them:

```bash
git submodule update --init DevContainers
cp -r DevContainers/.devcontainer .devcontainer
```

VS Code offers to reopen the folder in a container only when a `.devcontainer/` folder exists at the workspace root, which is why the copy is needed. The copy is not a link, so later edits must be made in both places deliberately. Note that `devcontainer-lock.json` was untracked inside the submodule checkout, so a freshly initialized submodule does not contain it.

The container configuration at that submodule commit, read before the move:

- uses Ubuntu 22.04 through an NVIDIA CUDA 12.4.1 development image;
- requests all GPUs, host IPC, shared memory, and X11 access;
- installs Drake C++ 1.25.0;
- creates `/home/vscode/.venv`;
- installs PyTorch (CUDA 12.4 wheels) and an unpinned Python `drake` package, plus NumPy, SciPy, Matplotlib, pandas, Pillow, OpenCV, Meshcat, pyvirtualdisplay, and ipywidgets;
- installs LaTeX, C/C++, CMake, Ninja, GitHub CLI, and FFmpeg dependencies;
- does not install from the repository `requirements.lock.txt`;
- does not explicitly install SymPy or PyArrow;
- does not explicitly install pytest.

The container is therefore a broad development environment, not an exact reproduction of the numerical lock. In particular, the pinned Python Drake 1.51.1 and container Drake C++ 1.25.0 are different version declarations.

`devcontainer.json` sets no `workspaceFolder` or `workspaceMount`, so VS Code mounts the repository at its default `/workspaces/Anholonomy`. The hard-coded root `/home/hadi/WorkSpace/Anholonomy` does not exist there, so most drivers cannot run inside the container as configured.

## Tool Boundaries

- Python and Drake workflows require the Python environment above.
- LaTeX workflows require TeX Live/latexmk and manuscript sources that are not currently in this repository.
- Presentation rendering requires the moved-out presentation data and render programs.
- Figure-export workflows require the moved-out paper `Figures/` destinations and, for some manifests, moved-out presentation NPZ inputs.
- Git status is part of environment state. The working tree is a fresh clone of `git@github.com:Hadi-Hajieghrary/Anholonomy.git` (branch `main`, `HEAD` `a877fad`) into which the reorganized tree was moved; nothing has been staged or committed. `git status --short -uall` reports 681 untracked files, 558 tracked deletions, and 4 modified files (`.gitignore`, `README.md`, `campaign_replay.py`, `requirements.lock.txt`). Git `HEAD` tracks 565 paths, almost all under the pre-reorganization directories `tier1_sheaf/`, `tier2_drake/`, `papers/`, `estimator_core/`, and `analysis/`. None of the files now under `simulations/`, `results/`, `research/`, or `docs/` is tracked.
- One file on disk is hidden by `.gitignore`: `results/02_blind_harbor_tase/render.log` matches the `*.log` rule, so `git add` will skip it unless it is forced.

## Practical Environment Rule

Do not infer environment equivalence from the word “Drake.” Check all of:

1. Python version;
2. `pydrake` version;
3. NumPy/SciPy versions;
4. pytest/SymPy/PyArrow/Pillow availability;
5. native Drake C++ version, if using the dev container;
6. the source and result paths expected by the command.

Continue with [Running and Validation](10-running-and-validation.md).
