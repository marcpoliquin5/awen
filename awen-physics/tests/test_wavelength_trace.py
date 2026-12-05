import hashlib
import math

import numpy as np
import pytest

from awen_physics.fidelity import Fidelity
from awen_physics.rings import replay_all_pass_wavelength_trace
from awen_physics.wavelength_trace import WavelengthTrace


def test_replays_native_ring_on_fixed_wavelength_trace():
    trace = WavelengthTrace(((0, 1549.91), (2, 1549.96), (5, 1550.14), (9, 1550.18), (15, 1549.98)), 6)
    ts = (0, 1, 3.5, 7, 12, 15)
    wl = (1549.91, 1549.935, 1550.05, 1550.16, 1550.08, 1549.98)
    result = replay_all_pass_wavelength_trace(trace, (t for t in ts), 1550.0, 0.88, 0.93)
    assert result.elapsed_s == ts
    assert result.fidelity is Fidelity.NUMERICAL_PROPAGATION
    assert len(bytes.fromhex(result.trace_sha256)) == hashlib.sha256().digest_size
    assert result.trace_sha256 == trace.sha256()
    assert result.trace_sha256 == WavelengthTrace(list(trace.samples_s_nm), 6.0).sha256()
    assert result.trace_sha256 != WavelengthTrace(trace.samples_s_nm, 7).sha256()
    np.testing.assert_allclose(result.wavelength_nm, wl, atol=1e-10, rtol=0)
    expected = []
    for nm in wl:
        phase = math.tau * 1550.0 / (nm / 1000)
        z = complex(math.cos(phase), math.sin(phase))
        expected.append(abs((0.88 - 0.93 * z) / (1 - 0.88 * 0.93 * z)) ** 2)
    np.testing.assert_allclose(result.through_power_fraction, expected, atol=1e-10, rtol=0)


def test_trace_rejects_unobserved_time_gap_but_accepts_observed_endpoints():
    trace = WavelengthTrace(((0, 1549), (8, 1551)), 4)
    assert trace.at_nm(0) == 1549
    assert trace.at_nm(8) == 1551
    for t in (-1, 9, float("nan"), float("inf"), 2):
        with pytest.raises(ValueError):
            replay_all_pass_wavelength_trace(trace, [0, t], 1550, .88, .93)


@pytest.mark.parametrize("knots,gap", [
    ([(0, 1550)], 5), ([(0, 1550), (0, 1551)], 5),
    ([(1, 1550), (0, 1551)], 5), ([(0, 1550), (1, 1551)], 0),
    ([(0, 1550), (1, 0)], 5), ([(0, 1550), (1, float("inf"))], 5),
])
def test_invalid_trace_is_rejected(knots, gap):
    with pytest.raises(ValueError):
        WavelengthTrace(knots, gap)


def test_invalid_ring_replay_configuration_is_rejected():
    trace = WavelengthTrace(((0, 1549), (2, 1551)), 2)
    for path in (0, -1, float("nan"), float("inf")):
        with pytest.raises(ValueError, match="optical_path_um"):
            replay_all_pass_wavelength_trace(trace, [1], path, .88, .93)
    with pytest.raises(ValueError, match="at least one"):
        replay_all_pass_wavelength_trace(trace, [], 1550, .88, .93)
    with pytest.raises(ValueError, match="did not converge"):
        replay_all_pass_wavelength_trace(trace, [1], 1550, .99999, .99999)
