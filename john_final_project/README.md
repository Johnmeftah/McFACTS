# McFACTS Final Project

**John Meftah**  
CUNY Graduate Center  
Astrophysical Compact Objects — December 2026

## Overview

I added a new module to McFACTS that allows the simulation to start with a fraction of existing binary black holes.

The goal is to study how an initial binary population affects the BBH merger rate in AGN disks.

For an explanation of the module, see [MODULE.md](MODULE.md).

## Setup

This project is based on McFACTS `main-dev`, commit `56913b3b513a328e97bc3204772ab35d41955817`.

From the main McFACTS directory, run:

```bash
pip install -e .
cd john_final_project
```

## Running the Simulations

To run a single simulation, change `initial_binary_fraction` and `output_dir` in `binary_test.ini`, then run:

```bash
mcfacts run -s binary_test.ini
```

To run all five fractions:

```bash
bash run_all_binary_fractions.sh
```

**Warning:** This script overwrites existing simulation results.

Each run simulates 10 galaxies for 0.7 Myr per galaxy.

## Plotting

From the `john_final_project` directory, run:

```bash
python final_plots_corrected.py
```

The figures are saved in `figures_corrected/`, and the numerical results are saved in `simulation_summary.csv`.

The original plots and plotting script are preserved in `legacy/`.

## Results

| Requested fraction | Initial binaries | Actual fraction | Total mergers |
|---:|---:|---:|---:|
| 0% | 0 | 0.00% | 137 |
| 25% | 3 | 9.09% | 160 |
| 50% | 14 | 42.42% | 179 |
| 75% | 22 | 66.67% | 171 |
| 100% | 33 | 100.00% | 188 |

The total number of mergers increased by 37.2% between the 0% and 100% runs.

The actual binary fractions differ from the requested fractions due to rounding.

The decrease at 75% was investigated further. The results are saved in `initial_binary_outcomes.csv` and `initial_bh_merger_outcomes.csv`. More simulations are needed to understand the cause.

## Testing

From the main McFACTS directory, run:

```bash
pytest -q tests/test_initial_binary_population.py
```

To run the full test suite:

```bash
pytest -q
```

| Test suite | Tests passed |
|---|---:|
| Module tests | 7 |
| Full McFACTS test suite | 5,046 |


To reproduce the investigation of the 75% run, run:


python investigate_mergers.py

## Credits

This project builds upon the original [McFACTS](https://github.com/McFACTS/McFACTS) code.

All credit for the original simulation framework and physical models belongs to the McFACTS developers and contributors.

The original license and development history are preserved.