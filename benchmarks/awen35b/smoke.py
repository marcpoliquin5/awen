"""Exercise E-055's real Harbor path against a deterministic model server."""

import json
import os
import subprocess
import sys
import tempfile
import time
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

TASK = Path(__file__).with_name("smoke-task")


def tool(name, arguments, call_id):
    return {"role": "assistant", "content": "", "tool_calls": [{
        "id": call_id,
        "type": "function",
        "function": {"name": name, "arguments": arguments},
    }]}


NO_TOOL = {"role": "assistant", "content": "", "reasoning_content": "Thinking without calling a tool."}
WRITE = tool("bash", json.dumps({"command": "printf '%s\n' 'AWEN smoke test' > /tmp/awen-smoke.txt"}), "write")
VERIFY_FILE = tool("bash", '{"command":"test -s /tmp/awen-smoke.txt"}', "check")
FIRST_FINISH = tool("finish", '{"summary":"Created the file."}', "first-finish")
FINISH = tool("finish", '{"summary":"Created and checked the file."}', "finish")
RESPONSES = [
    tool("bash", '{"command":"printf broken', "cut-off"),
    NO_TOOL,
    WRITE,
    FIRST_FINISH,
    VERIFY_FILE,
    FINISH,
    NO_TOOL,
    WRITE,
    FINISH,
]


def serve(mode, port, directory):
    responses = iter(RESPONSES)

    class Handler(BaseHTTPRequestHandler):
        def write_json(self, body):
            payload = json.dumps(body).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)

        def do_GET(self):
            if self.path == "/health":
                self.write_json({"status": "ok"})
            else:
                self.send_error(404)

        def do_POST(self):
            if self.path != "/v1/chat/completions":
                self.send_error(404)
                return
            request = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            with (directory / f"{mode}.jsonl").open("a", encoding="utf-8") as log:
                log.write(json.dumps(request) + "\n")
            if mode == "crash":
                os._exit(86)  # Drop the connection and stop the server process mid-request.
            try:
                for turn in request["messages"]:
                    for call in turn.get("tool_calls", []):
                        json.loads(call["function"]["arguments"])
                response = next(responses)
            except (json.JSONDecodeError, StopIteration):
                self.send_error(400, "Invalid replayed tool arguments or unexpected completion")
                return
            self.write_json({"choices": [{"message": response}], "usage": {"prompt_tokens": 10, "completion_tokens": 5}})

        def log_message(self, *args):
            pass

    with HTTPServer(("127.0.0.1", port), Handler) as server:
        (directory / f"{mode}.port").write_text(str(server.server_port), encoding="ascii")
        server.serve_forever()


def server_command(mode, port, directory):
    return [sys.executable, str(Path(__file__).resolve()), "--serve", mode, str(port), str(directory)]


def wait_for_port(process, path):
    deadline = time.monotonic() + 10
    while time.monotonic() < deadline and process.poll() is None:
        if path.exists():
            port = path.read_text(encoding="ascii")
            if port:
                return int(port)
        time.sleep(0.05)
    raise RuntimeError("The scripted model server did not start")


def read_jsonl(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


def check_trial(jobs, row, *, reward, end):
    from benchmarks.awen35b.harness import trial_result

    result = trial_result(jobs / row["job"])
    assert row["harbor_exit"] == 0 and result["exception_info"] is None, row
    assert row["agent_started"] and result["verifier"]["finished_at"], row
    assert result["reward_valid"] and row["reward"] == reward, row
    assert row["agent"]["end"] == end, row


def check_transcript(requests):
    from benchmarks.awen35b.awen_agent35 import NUDGE, VERIFY

    assert len(requests) == len(RESPONSES), [r["tool_choice"] for r in requests]
    awen = [r["messages"] for r in requests[:6]]
    plain = [r["messages"] for r in requests[6:]]
    assert [r["tool_choice"] for r in requests] == ["required"] * 6 + ["auto"] * 3
    assert awen[1][-2]["tool_calls"][0]["function"]["arguments"] == "{}"
    assert awen[1][-1]["tool_call_id"] == "cut-off"
    assert "not valid JSON" in awen[1][-1]["content"]
    assert awen[1] == awen[2], "AWEN should retry without carrying forward the no-tool reply"
    assert json.loads(awen[3][-1]["content"])["exit_code"] == 0
    assert awen[4][-1]["content"] == VERIFY
    assert json.loads(awen[5][-1]["content"])["exit_code"] == 0
    assert plain[1][-1] == {"role": "user", "content": NUDGE}
    assert json.loads(plain[2][-1]["content"])["exit_code"] == 0


def smoke(directory):
    from benchmarks.awen35b.harness import TrialHarness

    jobs = directory / "jobs"
    jobs.mkdir()
    crash_process = subprocess.Popen(server_command("crash", 0, directory))
    runner = None
    try:
        port = wait_for_port(crash_process, directory / "crash.port")
        runner = TrialHarness(directory, f"http://127.0.0.1:{port}/v1")
        runner.server_process = crash_process
        runner.restart_args = server_command("recover", port, directory)
        runner.run_trial("benchmark-smoke", "awen", jobs, task_path=TASK)
        runner.run_trial("benchmark-smoke", "plain", jobs, task_path=TASK)

        rows = read_jsonl(directory / "summary.jsonl")
        assert [row["job"] for row in rows] == [
            "benchmark-smoke-awen-attempt-1",
            "benchmark-smoke-awen-crashrerun-1",
            "benchmark-smoke-plain-attempt-1",
        ], rows
        assert crash_process.returncode == 86
        assert len(read_jsonl(directory / "crash.jsonl")) == 1
        check_trial(jobs, rows[0], reward=0, end="server-errors")
        check_trial(jobs, rows[1], reward=1, end="finish")
        check_trial(jobs, rows[2], reward=1, end="finish")
        assert rows[1]["agent"]["malformed"] == 2 and rows[1]["agent"]["commands"] == 2
        assert rows[2]["agent"]["nudges"] == 1 and rows[2]["agent"]["commands"] == 1
        check_transcript(read_jsonl(directory / "recover.jsonl"))
    except Exception:
        for log in sorted(directory.rglob("*.log")):
            if log.is_file():
                tail = log.read_text(encoding="utf-8", errors="replace")[-4000:]
                print(f"\n--- {log.relative_to(directory)} ---\n{tail}", file=sys.stderr)
        raise
    finally:
        processes = {crash_process}
        if runner is not None and runner.server_process is not None:
            processes.add(runner.server_process)
        for process in processes:
            if process.poll() is None:
                process.terminate()
                process.wait(timeout=5)
    print("AWEN smoke passed: truncated arguments, missing tool calls, crash recovery, and Harbor verifier.")


if __name__ == "__main__":
    if len(sys.argv) == 5 and sys.argv[1] == "--serve":
        serve(sys.argv[2], int(sys.argv[3]), Path(sys.argv[4]))
    elif len(sys.argv) == 1:
        with tempfile.TemporaryDirectory(prefix="awen-smoke-") as temp:
            smoke(Path(temp))
    else:
        raise SystemExit("Usage: python -m benchmarks.awen35b.smoke")
