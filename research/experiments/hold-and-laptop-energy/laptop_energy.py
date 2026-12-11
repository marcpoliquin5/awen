"""E-045 Windows NVML cumulative-energy supervisor; no torch dependency on host."""
from __future__ import annotations

import argparse
import ctypes as ct
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import platform
import statistics
import subprocess
import sys
import threading
import time

from protocol import CONDITIONS, completed_counts, decode_message, gpu_uuid_sha256, provenance

T_CRIT_3 = 4.302652729911275


class Utilization(ct.Structure):
    _fields_ = [("gpu", ct.c_uint), ("memory", ct.c_uint)]


class NVML:
    def __init__(self):
        self.path = Path("C:/Windows/System32/nvml.dll")
        self.library = ct.CDLL(str(self.path))
        self.handle = ct.c_void_p()
        self.call("nvmlInit_v2", [], [])
        count = ct.c_uint()
        self.call("nvmlDeviceGetCount_v2", [ct.POINTER(ct.c_uint)], [ct.byref(count)])
        if count.value != 1:
            raise ValueError("exactly one NVML GPU required")
        self.call("nvmlDeviceGetHandleByIndex_v2", [ct.c_uint, ct.POINTER(ct.c_void_p)], [0, ct.byref(self.handle)])
        name = self.string("nvmlDeviceGetName", device=True)
        uuid = self.string("nvmlDeviceGetUUID", device=True)
        self.inventory = {"device_count": count.value, "device_name": name,
                          "uuid_sha256": gpu_uuid_sha256(uuid), "uuid_sha256_scheme": "canonical_16_UUID_bytes",
                          "driver": self.string("nvmlSystemGetDriverVersion"),
                          "NVML": self.string("nvmlSystemGetNVMLVersion"),
                          "library_path": str(self.path), "library_sha256": hashlib.sha256(self.path.read_bytes()).hexdigest(),
                          "platform": platform.platform(), "python": sys.version}

    def call(self, name, types, args, *, required=True):
        function = getattr(self.library, name, None)
        if function is None:
            status = -1
        else:
            function.argtypes, function.restype = types, ct.c_int
            status = int(function(*args))
        if required and status:
            raise RuntimeError(f"{name} status {status}")
        return status

    def string(self, name, device=False):
        buf = ct.create_string_buffer(256)
        types, args = ([ct.c_void_p], [self.handle]) if device else ([], [])
        status = self.call(name, types + [ct.c_char_p, ct.c_uint], args + [buf, 256], required=False)
        return buf.value.decode() if status == 0 else None

    def sample(self):
        record = {"sample_start_ns": time.perf_counter_ns(), "utc": datetime.now(timezone.utc).isoformat()}
        queries = [("energy_mJ", "nvmlDeviceGetTotalEnergyConsumption", ct.c_ulonglong, []),
                   ("power_mW", "nvmlDeviceGetPowerUsage", ct.c_uint, []),
                   ("temperature_C", "nvmlDeviceGetTemperature", ct.c_uint, [0]),
                   ("graphics_clock_MHz", "nvmlDeviceGetClockInfo", ct.c_uint, [0]),
                   ("memory_clock_MHz", "nvmlDeviceGetClockInfo", ct.c_uint, [2]),
                   ("utilization", "nvmlDeviceGetUtilizationRates", Utilization, [])]
        for key, name, typ, extra in queries:
            value = typ()
            start = time.perf_counter_ns()
            status = self.call(name, [ct.c_void_p] + [ct.c_uint] * len(extra) + [ct.POINTER(typ)],
                               [self.handle, *extra, ct.byref(value)], required=False)
            end = time.perf_counter_ns()
            result = {"gpu": value.gpu, "memory": value.memory} if typ is Utilization else value.value
            record[key] = {"status": status, "value": result if status == 0 else None,
                           "start_ns": start, "end_ns": end}
        record["sample_end_ns"] = time.perf_counter_ns()
        return record

    def close(self):
        self.call("nvmlShutdown", [], [], required=False)


def timestamp(sample, key="energy_mJ"):
    field = sample[key]
    return (field["start_ns"] + field["end_ns"]) / 2e9


def analyze_window(samples):
    if len(samples) < 2:
        raise ValueError("missing endpoints")
    values = [s["energy_mJ"] for s in samples]
    if any(s["status"] != 0 or type(s["value"]) is not int for s in values):
        raise ValueError("unavailable cumulative energy counter")
    if any(b["value"] < a["value"] for a, b in zip(values, values[1:])):
        raise ValueError("cumulative energy reset/decrease")
    duration = timestamp(samples[-1]) - timestamp(samples[0])
    if duration <= 0 or any(timestamp(b) <= timestamp(a) for a, b in zip(samples, samples[1:])):
        raise ValueError("nonmonotonic telemetry time")
    joules = (values[-1]["value"] - values[0]["value"]) / 1000.
    powers = [s for s in samples if s["power_mW"]["status"] == 0 and s["power_mW"]["value"] is not None]
    power_integral = sum((a["power_mW"]["value"] + b["power_mW"]["value"]) / 2000
                         * (timestamp(b, "power_mW") - timestamp(a, "power_mW"))
                         for a, b in zip(powers, powers[1:])) if len(powers) == len(samples) else None
    steps = [b["value"] - a["value"] for a, b in zip(values, values[1:])]
    return {"duration_s": duration, "gross_J": joules, "average_W": joules / duration,
            "secondary_power_integral_J": power_integral,
            "secondary_power_time_span_s": timestamp(powers[-1], "power_mW") - timestamp(powers[0], "power_mW") if len(powers) >= 2 else None,
            "stale_energy_pairs": steps.count(0), "positive_energy_steps_mJ": sorted(set(s for s in steps if s > 0)),
            "background_utilization_above_10pct": any(s["utilization"]["status"] == 0 and s["utilization"]["value"]["gpu"] > 10 for s in samples)}


def summarize_trial(trial):
    before, work, after = [analyze_window(trial[k]["samples"]) for k in ("idle_before", "work", "idle_after")]
    done = trial["work"]["completion"]
    counts = completed_counts(trial["condition"], done["operations"])
    if counts != done["counts"] or done["worker_s"] < 20 or work["duration_s"] < 20 or work["gross_J"] <= 0:
        raise ValueError("invalid workload completion/duration/energy")
    if min(before["duration_s"], after["duration_s"]) < 10 or trial["warmup"]["worker_s"] < 5 or not trial["sanity"]["passed"]:
        raise ValueError("invalid idle/warmup/sanity")
    idle = (before["average_W"] + after["average_W"]) / 2
    incremental = work["gross_J"] - idle * work["duration_s"]
    return {"condition": trial["condition"], "repeat": trial["repeat"], "operations": done["operations"], "counts": counts,
            "worker_s": done["worker_s"], "work": work, "idle_before": before, "idle_after": after,
            "idle_W": idle, "idle_drift_W": after["average_W"] - before["average_W"],
            "incremental_J": incremental, "incremental_average_W": incremental / work["duration_s"],
            "gross_J_per": {k: work["gross_J"] / v for k, v in counts.items()},
            "incremental_J_per": {k: incremental / v for k, v in counts.items()}}


def descriptive(values):
    if len(values) != 3 or not all(math.isfinite(v) for v in values):
        raise ValueError("three finite repetitions required")
    mean, sd = statistics.mean(values), statistics.stdev(values)
    half = T_CRIT_3 * sd / math.sqrt(3)
    return {"values": values, "mean": mean, "sample_SD": sd, "t95_low": mean - half, "t95_high": mean + half}


def summarize(trials):
    expected = {(c, r) for c in CONDITIONS for r in (1, 2, 3)}
    if len(trials) != 36 or {(t["condition"], t["repeat"]) for t in trials} != expected:
        raise ValueError("incomplete/duplicate registered trial grid")
    summaries = [summarize_trial(t) for t in trials]
    by_condition = {}
    for c in CONDITIONS:
        group = sorted((t for t in summaries if t["condition"] == c), key=lambda t: t["repeat"])
        metrics = {k: descriptive([t[k] for t in group]) for k in ("incremental_average_W", "incremental_J")}
        for k in group[0]["counts"]:
            metrics["gross_J_per_" + k] = descriptive([t["gross_J_per"][k] for t in group])
            metrics["incremental_J_per_" + k] = descriptive([t["incremental_J_per"][k] for t in group])
        by_condition[c] = metrics
    primary = by_condition["gemm-2048-float32"]["incremental_average_W"]
    return {"trials": summaries, "by_condition": by_condition,
            "prediction_P1": {"kept": min(primary["values"]) > 0 and primary["t95_low"] > 0, **primary}, "verdict": "pass"}


class Worker:
    def __init__(self, container, stderr):
        self.process = subprocess.Popen(["docker", "exec", "-i", container, "python", "-u",
                                        "/work/awen/research/experiments/hold-and-laptop-energy/worker.py"],
                                       stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=stderr, text=True, bufsize=1)
        self.inventory = decode_message(self.process.stdout.readline(), "hello")

    def request(self, command, expected, **fields):
        self.process.stdin.write(json.dumps(dict(command=command, **fields)) + "\n")
        self.process.stdin.flush()
        return decode_message(self.process.stdout.readline(), expected)

    def close(self):
        if self.process.poll() is None:
            self.request("stop", "stopped")
            self.process.wait(timeout=20)


def capture(sensor, sink, label, *, duration=None, action=None):
    """Endpoints bracket GO/DONE. Raw samples are flushed even on failure."""
    samples = []
    errors = []
    stop = threading.Event()

    def sample():
        s = sensor.sample()
        samples.append(s)
        sink.write(json.dumps({"window": label, "sample": s}) + "\n")
        sink.flush()

    sample()

    def poll():
        next_time = time.perf_counter() + .1
        try:
            while not stop.wait(max(0., next_time - time.perf_counter())):
                sample()
                next_time = max(next_time + .1, time.perf_counter())
        except Exception as error:
            errors.append(repr(error))

    thread = threading.Thread(target=poll, daemon=True)
    thread.start()
    completion = None
    try:
        if action:
            completion = action()
        else:
            time.sleep(duration)
    finally:
        stop.set()
        thread.join(timeout=5)
        if thread.is_alive():
            raise RuntimeError("telemetry sampler failed to stop")
        sample()
    if errors:
        raise RuntimeError(str(errors))
    # Diagnose unsupported/reset counters immediately; raw samples already persist.
    analyze_window(samples)
    return {"samples": samples, "completion": completion}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--registration", choices=["e045"], required=True)
    parser.add_argument("--container", required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args(argv)
    proof = provenance()
    if args.out.exists():
        raise ValueError("fresh output directory required; preserve every prior trial")
    args.out.mkdir(parents=True)
    def write(name, value):
        (args.out / name).write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")
    sensor, worker = None, None
    trials = []
    try:
        sensor = NVML()
        with (args.out / "worker-stderr.log").open("w") as stderr, (args.out / "raw-samples.ndjson").open("w") as raw:
            worker = Worker(args.container, stderr)
            host, remote = sensor.inventory, worker.inventory
            if remote["provenance"] != proof or host["device_name"] != remote["device_name"] or remote["device_count"] != 1:
                raise ValueError("host/worker source or device identity mismatch")
            if host["uuid_sha256"] and remote["uuid_sha256"] and host["uuid_sha256"] != remote["uuid_sha256"]:
                raise ValueError("host/worker GPU UUID mismatch")
            write("environment.json", {"host": host, "worker": remote, "provenance": proof,
                                      "requested_period_s": .1, "boundary": "GPU-device telemetry; vendor-defined sensor coverage/calibration; no wall/CPU energy"})
            pilot = capture(sensor, raw, "pilot", duration=10.)
            write("pilot.json", {**pilot, "analysis": analyze_window(pilot["samples"])})
            print("Pilot complete", flush=True)
            for repeat, offset in ((1, 0), (2, 4), (3, 8)):
                for condition in CONDITIONS[offset:] + CONDITIONS[:offset]:
                    label = f"r{repeat}/{condition}"
                    trial = {"condition": condition, "repeat": repeat}
                    trial["sanity"] = worker.request("prepare", "prepared", condition=condition, repeat=repeat)["sanity"]
                    write("current-trial.json", trial)
                    trial["idle_before"] = capture(sensor, raw, label + "/idle-before", duration=10.)
                    write("current-trial.json", trial)
                    trial["warmup"] = worker.request("warmup", "ready")
                    write("current-trial.json", trial)
                    trial["work"] = capture(sensor, raw, label + "/work", action=lambda: worker.request("go", "done"))
                    write("current-trial.json", trial)
                    trial["idle_after"] = capture(sensor, raw, label + "/idle-after", duration=10.)
                    trials.append(trial)
                    write("trials.json", trials)
                    summary = summarize_trial(trial)
                    print(json.dumps({"completed": len(trials), "condition": condition, "repeat": repeat,
                                      "gross_J": summary["work"]["gross_J"], "incremental_J": summary["incremental_J"]}), flush=True)
            result = summarize(trials)
            result.update(provenance=proof, boundary="GPU-device telemetry, not whole-system energy or photonic evidence")
            write("results.json", result)
            print(json.dumps({"verdict": result["verdict"], "prediction_P1": result["prediction_P1"]}), flush=True)
    except Exception as error:
        write("failure.json", {"verdict": "fail", "error": repr(error), "completed_trials": len(trials), "provenance": proof})
        raise
    finally:
        if worker:
            try:
                worker.close()
            except Exception as error:
                write("worker-close-error.json", {"error": repr(error)})
        if sensor:
            sensor.close()


if __name__ == "__main__":
    main()
