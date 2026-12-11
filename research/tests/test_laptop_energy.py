"""Synthetic tests: no telemetry access or full registered workload runs."""
import io
import importlib.util
import json
from pathlib import Path
import sys

import pytest

HERE = Path(__file__).resolve().parents[1] / "experiments/hold-and-laptop-energy"
sys.path.insert(0, str(HERE))
from protocol import CONDITIONS, completed_counts, condition_spec, decode_message, gpu_uuid_sha256, relative_error  # noqa: E402
from laptop_energy import analyze_window, capture, descriptive, summarize, summarize_trial  # noqa: E402
from worker import run_chunks  # noqa: E402

spec = importlib.util.spec_from_file_location("energy_record_validator", HERE / "validate.py")
record_validator = importlib.util.module_from_spec(spec)
spec.loader.exec_module(record_validator)


def sample(t, energy, power=1000, status=0):
    def value(v):
        return dict(value=v, status=0, start_ns=int(t * 1e9), end_ns=int(t * 1e9))
    return dict(energy_mJ=value(energy) | {"status": status}, power_mW=value(power), utilization=value({"gpu": 0}))


def window(duration, energy):
    return {"samples": [sample(0, 0), sample(duration, energy)]}


def test_units_stale_power_and_counter_endpoints():
    result = analyze_window([sample(0, 1000), sample(1, 1000), sample(2, 3000)])
    assert result["gross_J"] == 2 and result["average_W"] == 1
    assert result["stale_energy_pairs"] == 1 and result["positive_energy_steps_mJ"] == [2000]
    assert result["secondary_power_integral_J"] == 2


@pytest.mark.parametrize("samples", [[sample(0, 2), sample(1, 1)], [sample(0, 1), sample(1, None, status=3)],
                                     [sample(0, 1)], [sample(1, 1), sample(0, 2)]])
def test_reset_missing_status_and_time_fail(samples):
    with pytest.raises(ValueError):
        analyze_window(samples)


def test_unsupported_optional_power_remains_null():
    samples = [sample(0, 0), sample(1, 1000)]
    samples[0]["power_mW"].update(status=3, value=None)
    assert analyze_window(samples)["secondary_power_integral_J"] is None


def test_negative_incremental_retained_and_completed_counts():
    trial = dict(condition="gemm-64-float32", repeat=1, idle_before=window(10, 20000),
                 idle_after=window(10, 20000), work=window(20, 20000), warmup={"worker_s": 5}, sanity={"passed": True})
    trial["work"]["completion"] = dict(operations=32, counts={"MAC": 32 * 64 ** 3}, worker_s=20)
    result = summarize_trial(trial)
    assert result["incremental_J"] == -20
    assert result["gross_J_per"]["MAC"] == 20 / (32 * 64 ** 3)
    trial["work"]["completion"]["operations"] = 31
    with pytest.raises(ValueError):
        summarize_trial(trial)


def test_protocol_counts_and_framing():
    assert completed_counts("forward-32", 8) == {"forward": 8, "input_position": 8 * 32 * 128}
    assert completed_counts("generate-64", 2) == {"generation": 2, "new_token": 128}
    assert decode_message('{"event":"done","operations":32}\n', "done")["operations"] == 32
    for message in ('{"event":"ready"}', '[]', '{}', 'bad'):
        with pytest.raises((ValueError, json.JSONDecodeError)):
            decode_message(message, "done")
    with pytest.raises(ValueError):
        completed_counts("unregistered", 32)


def test_synchronized_completion_includes_overshoot():
    state = dict(t=0, enqueued=0, completed=0)
    def operation():
        state["enqueued"] += 1
    def sync():
        if state["enqueued"] > state["completed"]:
            state["t"] += 3
        state["completed"] = state["enqueued"]
    completed, seconds = run_chunks(operation, sync, chunk=32, duration=5, clock=lambda: state["t"])
    assert completed == state["completed"] == 64 and seconds == 6


def test_dtype_error_helper_and_interval():
    assert relative_error([1., 2.], [1., 2.]) == 0
    assert relative_error([1.], [1.01]) == pytest.approx(.01)
    with pytest.raises(ValueError):
        relative_error([1.], [float("nan")])
    assert descriptive([-1, 0, 1])["t95_low"] < 0


def test_capture_brackets_action_and_flushes_endpoints():
    state = dict(t=0, energy=0)
    class Sensor:
        def sample(self):
            state["t"] += 1
            return sample(state["t"], state["energy"])
    def action():
        state["energy"] = 1000
        return {"event": "done"}
    sink = io.StringIO()
    result = capture(Sensor(), sink, "synthetic", action=action)
    assert [s["energy_mJ"]["value"] for s in result["samples"]] == [0, 1000]
    assert len(sink.getvalue().splitlines()) == 2 and result["completion"]["event"] == "done"


def test_full_synthetic_grid_and_missing_trial_rejected():
    trials = []
    for condition in CONDITIONS:
        for repeat in (1, 2, 3):
            operations = condition_spec(condition)["chunk"]
            trial = dict(condition=condition, repeat=repeat, idle_before=window(10, 10000),
                         idle_after=window(10, 10000), work=window(20, 100000),
                         warmup={"worker_s": 5}, sanity={"passed": True})
            trial["work"]["completion"] = dict(operations=operations,
                counts=completed_counts(condition, operations), worker_s=20)
            trials.append(trial)
    result = summarize(trials)
    assert result["verdict"] == "pass" and result["prediction_P1"]["kept"]
    with pytest.raises(ValueError):
        summarize(trials[:-1])


def test_gpu_uuid_encodings_match_without_exposing_identifier():
    value = "01234567-89ab-cdef-0123-456789abcdef"
    assert gpu_uuid_sha256("GPU-" + value) == gpu_uuid_sha256(value.upper())
    assert gpu_uuid_sha256(None) is None
    with pytest.raises(ValueError):
        gpu_uuid_sha256("unknown encoding")


def test_global_counter_audit_catches_reset_between_windows():
    assert record_validator.validate_stream([sample(0, 1), sample(1, 1), sample(2, 2)]) == 3
    with pytest.raises(ValueError):
        record_validator.validate_stream([sample(0, 1000), sample(10, 0)])
    with pytest.raises(ValueError):
        record_validator.validate_stream([sample(0, 1), sample(10, None, status=3)])
