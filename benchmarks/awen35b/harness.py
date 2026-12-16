"""Run and score one AWEN or plain trial through Harbor."""

import http.client
import json
import os
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATASET = "terminal-bench/terminal-bench@4.1.0"
MAX_ATTEMPTS = 3


def trial_result(job_dir):
    results = list(job_dir.glob("*/result.json"))
    if len(results) != 1:
        raise ValueError(f"Expected one trial in {job_dir}, found {len(results)}")
    return json.loads(results[0].read_text(encoding="utf-8"))


class TrialHarness:
    def __init__(self, output, server_url):
        self.output = output
        self.server_url = server_url.rstrip("/")
        self.server_process = None
        self.restart_args = None

    def log(self, message):
        line = time.strftime("%Y-%m-%d %H:%M:%S ") + message
        print(line, flush=True)
        with (self.output / "run.log").open("a", encoding="utf-8") as log:
            log.write(line + "\n")

    def http_json(self, path, body=None, timeout=600):
        request = urllib.request.Request(
            self.server_url.removesuffix("/v1") + path,
            data=None if body is None else json.dumps(body).encode(),
            headers={"Content-Type": "application/json"},
        )
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return json.load(response)

    def healthy(self, timeout=10):
        try:
            return self.http_json("/health", timeout=timeout).get("status") == "ok"
        except (OSError, ValueError, http.client.HTTPException):
            return False

    def launch(self, args):
        with (self.output / "llama-server-experts-in-ram.log").open("a", encoding="utf-8") as log:
            process = subprocess.Popen(args, stdout=log, stderr=subprocess.STDOUT)
        for _ in range(180):
            time.sleep(5)
            if process.poll() is not None:
                return None
            if self.healthy(timeout=5):
                return process
        process.kill()
        process.wait()
        return None

    def ensure_server(self):
        """Return whether a managed server needed to be restarted."""
        if self.restart_args is None or self.healthy():
            return False
        self.log("llama-server is down; restarting")
        if self.server_process is not None:
            self.server_process.kill()
            self.server_process.wait()
        time.sleep(10)
        self.server_process = self.launch(self.restart_args)
        if self.server_process is None:
            raise RuntimeError("llama-server could not be restarted")
        self.log("llama-server restarted")
        return True

    def run_trial(self, name, arm, jobs, prefix="attempt", *, task_path=None):
        self.ensure_server()
        task_args = ["-d", DATASET, "-i", f"terminal-bench/{name}"]
        if task_path is not None:
            task_args = ["-p", str(task_path)]
        for attempt in range(1, MAX_ATTEMPTS + 1):
            job = f"{name}-{arm}-{prefix}-{attempt}"
            job_dir = jobs / job
            if job_dir.exists():
                continue
            command = [
                sys.executable, "benchmarks/v2/run_harbor_host.py", "run", *task_args,
                "-a", "benchmarks.awen35b.awen_agent35:Awen35Agent", "-m", "qwen4-35b-a3b",
                "--ak", f"arm={arm}", "--ak", f"server_url={self.server_url}",
                "-n", "1", "-r", "0", "-e", "benchmarks.v2.harbor_env_static:StaticNoNetworkDocker",
                "--jobs-dir", str(jobs.resolve()), "--job-name", job, "--quiet", "-y",
            ]
            began = time.monotonic()
            with (jobs / f"{job}.log").open("w", encoding="utf-8") as log:
                exit_code = subprocess.run(
                    command, cwd=ROOT, stdout=log, stderr=subprocess.STDOUT,
                    env={**os.environ, "OPENAI_API_KEY": "local"},
                ).returncode
            try:
                result = trial_result(job_dir)
            except ValueError as error:
                self.log(f"{job}: no usable trial result ({error}); Harbor exit {exit_code}")
                result = {}
            started = bool(result.get("agent_execution"))
            verifier = result.get("verifier_result") or {}
            reward = (verifier.get("rewards") or {}).get("reward")
            metadata = (result.get("agent_result") or {}).get("metadata") or {}
            row = {
                "task": name, "arm": arm, "attempt": attempt, "job": job, "harbor_exit": exit_code,
                "agent_started": started, "reward": reward,
                "exception": (result.get("exception_info") or {}).get("exception_type"),
                "final": started or attempt == MAX_ATTEMPTS,
                "seconds": round(time.monotonic() - began, 1), "agent": metadata,
            }
            with (self.output / "summary.jsonl").open("a", encoding="utf-8") as summary:
                summary.write(json.dumps(row) + "\n")
            self.log(
                f"{job}: reward={reward} exc={row['exception']} {row['seconds']}s "
                f"steps={metadata.get('steps')} end={metadata.get('end')}"
            )
            if self.ensure_server() and prefix != "crashrerun":
                self.log(f"{name} {arm}: inference server died during the trial; rerunning once")
                return self.run_trial(name, arm, jobs, prefix="crashrerun", task_path=task_path)
            if row["final"]:
                return
