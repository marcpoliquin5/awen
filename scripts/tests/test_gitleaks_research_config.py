"""Real scanner controls: research-number exceptions must not hide credentials."""
import json
from pathlib import Path
import random
import shutil
import subprocess

import pytest

ROOT = Path(__file__).resolve().parents[2]
CONFIG = ROOT / ".gitleaks.toml"


def test_default_rules_stay_enabled_and_exceptions_require_path_and_value():
    import tomllib
    config = tomllib.loads(CONFIG.read_text(encoding="utf-8"))
    assert config["extend"] == {"useDefault": True}
    assert [r["id"] for r in config["rules"]] == ["generic-api-key"]
    for rule in config["rules"][0]["allowlists"]:
        assert rule["condition"] == "AND" and rule["paths"] and rule["regexes"]
        assert not {"commits", "stopwords"} & set(rule)


def test_actual_scanner_detects_five_positive_controls(tmp_path):
    binary = shutil.which("gitleaks")
    action_binary = Path("/tmp/gitleaks-8.24.3/gitleaks")
    if binary is None and action_binary.is_file():
        binary = str(action_binary)
    if binary is None:
        pytest.skip("gitleaks binary unavailable; real-scanner controls also run in the pinned Docker image")
    pins = json.loads((ROOT / "research/experiments/hold-and-laptop-energy/registration.json").read_text())["pins"]
    digests = {p["path"]: p["sha256"] for p in pins}
    rng = random.Random(812)
    canary = "".join(rng.sample("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789", 40))
    fake_hash = "".join(rng.choices("0123456789abcdef", k=64))
    def write(path, values):
        p = tmp_path / path
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(values, indent=2) + "\n")
    energy = "awen-models/results/continuous-heater-hold/results.json"
    corrected = "awen-models/results/continuous-heater-hold-corrected/results.json"
    environment = "benchmarks/results/laptop-energy-e045/environment.json"
    write(energy, {"min_J_per_token": 2.3916497208729598e-05, "api_key": canary})
    write(corrected, {"min_J_per_token": canary})
    write(environment, {p: digests[p] for p in (
        "awen-models/awen_models/tokenizer.py", "awen-models/awen_models/checkpoints/awen-mini/tokenizer.json")}
        | {"tokenizer.unverified": fake_hash})
    write("unrelated/results.json", {"min_J_per_token": 2.3916497208729598e-05})
    write("unrelated/manifest.json", {"tokenizer.json": digests["awen-models/awen_models/tokenizer.py"]})
    report = tmp_path / "report.json"
    result = subprocess.run([binary, "dir", ".", "--config", str(CONFIG), "--redact",
                             "--report-format", "json", "--report-path", str(report)],
                            cwd=tmp_path, capture_output=True, text=True)
    assert result.returncode == 1
    findings = json.loads(report.read_text())
    assert len(findings) == 5
    assert {f["File"].replace("\\", "/") for f in findings} == {
        energy, corrected, environment, "unrelated/results.json", "unrelated/manifest.json"}
