import numpy as np
import pytest
from mcfacts.modules.initial_binary_population import select_initial_binaries

# creating a small binary population for testing
class FakeBinaryPopulation:
    def __init__(self, ids):
        self.unique_id = np.array(ids)

    def __len__(self):
        return len(self.unique_id)

    def copy(self):
        return FakeBinaryPopulation(self.unique_id.copy())

    def keep_only(self, ids):
        self.unique_id = self.unique_id[np.isin(self.unique_id, ids)]

# testing the selection of different binary fractions
@pytest.mark.parametrize("fraction, expected_count", [(0, 0), (0.25, 5), (0.33, 6), (0.5, 10), (1, 20)])
def test_selection(fraction, expected_count):
    binaries = FakeBinaryPopulation(range(20))
    selected_binaries = select_initial_binaries(binaries, fraction, np.random.default_rng(42))

    assert len(selected_binaries) == expected_count # correct number of binaries
    assert np.array_equal(binaries.unique_id, np.arange(20)) # original ids are unchanged
    assert len(set(selected_binaries.unique_id)) == expected_count # no duplicate ids
    assert set(selected_binaries.unique_id).issubset(binaries.unique_id)

# testing fractions outside the allowed range
@pytest.mark.parametrize("fraction", [-0.1, 1.5])
def test_invalid_fraction(fraction):
    with pytest.raises(ValueError):
        select_initial_binaries(FakeBinaryPopulation(range(20)), fraction, np.random.default_rng(42))