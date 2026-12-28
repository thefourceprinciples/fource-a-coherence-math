"""Tests for three physically distinct effective decay channels."""
import math
import numpy as np
import pytest
from nstcc import NI60_J0_J2_BASIS, unpolarized_excited_state
from nstcc.open_system import ni60_e2_collapse_operators, evolve_density_state

ZERO_H = np.zeros((6, 6), dtype=np.complex128)

def test_constructor_returns_fifteen_channel_operators_in_documented_groups():
    jumps = ni60_e2_collapse_operators(0.3, 0.2, pair_formation_rate_s=0.1)
    assert len(jumps) == 15
    assert all(not op.flags.writeable for op in jumps)
    assert [float(abs(jumps[i][0, 1])**2) for i in (0, 5, 10)] == pytest.approx([0.3, 0.2, 0.1])

def test_three_channel_decay_rates_add_without_merging_channel_identity():
    gamma, electron, pair = 0.3, 0.2, 0.1
    jumps = ni60_e2_collapse_operators(gamma, electron, pair_formation_rate_s=pair)
    initial = unpolarized_excited_state(NI60_J0_J2_BASIS)
    result = evolve_density_state(initial, ZERO_H, 0.7, 700, collapse_operators=jumps)
    excited = float(np.trace(result.final_state.matrix[1:, 1:]).real)
    assert excited == pytest.approx(math.exp(-(gamma + electron + pair) * 0.7), rel=2e-9)

def test_each_excited_substate_has_three_distinct_channel_rates():
    jumps = ni60_e2_collapse_operators(0.4, 0.3, pair_formation_rate_s=0.2)
    for excited in range(1, 6):
        group_rates = []
        for start in (0, 5, 10):
            group_rates.append(sum(float(abs(op[0, excited])**2) for op in jumps[start:start+5]))
        assert group_rates == pytest.approx([0.4, 0.3, 0.2])
