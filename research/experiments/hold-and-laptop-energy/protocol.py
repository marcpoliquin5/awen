"""Shared, standard-library-only registration and completed-operation protocol."""
from __future__ import annotations

import hashlib
import json
import math
import re
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
REGISTRATION_COMMIT = "c973c474c3b973cde181104f3b5c6ae1456744bc"
DTYPES = ("float32", "float16", "bfloat16")
CONDITIONS = [f"gemm-{n}-{dtype}" for n in (64, 512, 2048) for dtype in DTYPES] + [
    "forward-1", "forward-32", "generate-64"]


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def gpu_uuid_sha256(value: str | None) -> str | None:
    """Hash the same 16 UUID bytes despite NVML's GPU- prefix / Torch spelling."""
    if not value:
        return None
    match = re.search(r"[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}", value)
    if not match:
        raise ValueError("unrecognized GPU UUID encoding")
    return digest(bytes.fromhex(match.group().replace("-", "")))


def git(*args: str) -> bytes:
    return subprocess.check_output(["git", "-C", str(ROOT), *args])


def provenance() -> dict:
    registration = json.loads((HERE / "registration.json").read_text())
    paths = [p["path"] for p in registration["pins"]]
    source_paths = [str(p.relative_to(ROOT)).replace("\\", "/") for p in HERE.glob("*.py")]
    source_paths += ["awen-models/awen_models/heater_hold.py", "awen-models/tests/test_heater_hold.py",
                     "research/tests/test_laptop_energy.py"]
    for item in registration["pins"]:
        actual = digest(git("show", "HEAD:" + item["path"]))
        if actual != item["sha256"]:
            raise ValueError("registered input mismatch: " + item["path"])
    dirty = git("status", "--porcelain", "--", *(paths + source_paths)).decode().strip()
    if dirty:
        raise ValueError("experiment source must be committed and clean: " + dirty)
    return {"implementation_commit": git("rev-parse", "HEAD").decode().strip(),
            "registration_commit": REGISTRATION_COMMIT, "pins": registration["pins"],
            "new_code_sha256": {p: digest(git("show", "HEAD:" + p)) for p in source_paths}}


def condition_spec(condition: str) -> dict:
    if condition not in CONDITIONS:
        raise ValueError("unregistered condition")
    parts = condition.split("-")
    if parts[0] == "gemm":
        n = int(parts[1])
        return {"chunk": 32, "MAC": n ** 3}
    if parts[0] == "forward":
        return {"chunk": 8, "forward": 1, "input_position": int(parts[1]) * 128}
    return {"chunk": 1, "generation": 1, "new_token": 64}


def completed_counts(condition: str, operations: int) -> dict:
    spec = condition_spec(condition)
    if type(operations) is not int or operations <= 0 or operations % spec["chunk"]:
        raise ValueError("invalid completed operation count")
    return {k: operations * v for k, v in spec.items() if k != "chunk"}


def decode_message(line: str, expected: str) -> dict:
    message = json.loads(line)
    if not isinstance(message, dict) or message.get("event") != expected:
        raise ValueError(f"expected {expected}: {message!r}")
    return message


def relative_error(reference, actual) -> float:
    # Lists deliberately keep this numerical sanity helper testable without torch.
    numerator = sum((a - b) ** 2 for a, b in zip(reference, actual, strict=True))
    denominator = sum(a * a for a in reference)
    value = math.sqrt(numerator / max(denominator, 1e-300))
    if not math.isfinite(value):
        raise ValueError("nonfinite numerical error")
    return value


if __name__ == "__main__":
    print(json.dumps(provenance(), sort_keys=True))
