# Initial Binary Population Module

**Author:** John Meftah

## Purpose

This module allows McFACTS to start with an initial population of binary black holes by selecting existing binaries from a previous simulation.

## Files Added or Modified

| File | Purpose |
|---|---|
| `initial_binary_population.py` | Selects and initializes binaries. |
| `settings_manager.py` | Adds the new input parameters. |
| `simulation.py` | Adds the module to the simulation. |

## Input Parameters

| Parameter | Description |
|---|---|
| `initial_binary_fraction` | Fraction of available binaries to select, between 0 and 1. |
| `initial_binary_file` | Location of the source binary file. |

Example:

```ini
initial_binary_fraction = 0.50
initial_binary_file = runs_source_10/gal{galaxy_id:02d}/first_gen_blackholes_binary.txt
```

Setting the fraction to zero disables the module.

## How It Works

For each galaxy, the module:

1. Loads the existing binary population.
2. Calculates how many binaries to select.
3. Randomly selects binaries without replacement.
4. Checks that their components exist in the single BH population.
5. Removes those components from the single BH population.
6. Adds the selected binaries to the binary population.
7. Checks for duplicate entries.

The module runs before the active simulation begins. The initialized population is saved in the `s01` snapshots.

## Example

Assume we have 100 single BHs and 20 available binaries.

| Fraction | Selected binaries | BHs in binaries | Single BHs | Total BHs |
|---:|---:|---:|---:|---:|
| 0% | 0 | 0 | 100 | 100 |
| 25% | 5 | 10 | 90 | 100 |
| 50% | 10 | 20 | 80 | 100 |
| 75% | 15 | 30 | 70 | 100 |
| 100% | 20 | 40 | 60 | 100 |

No additional BHs are created.

## Rounding

The number of selected binaries is calculated separately for each galaxy:

```python
number_selected = int(number_available * fraction)
```

For example, selecting 50% of three available binaries gives one binary instead of 1.5.

## Limitations

- The fraction refers to available source binaries, not all BHs.
- Rounding can reduce the actual selected fraction.
- Binaries selected at a lower fraction may not appear at a higher fraction.
- Binary properties are inherited from a previous simulation and may not be fully consistent with the new galaxy.
- Binary selection may affect later random processes.
- More tests are needed to fully validate the module.

## Testing

All seven binary selection tests passed, along with all 5,046 tests in the full McFACTS test suite. These results do not establish complete physical validation of the module.