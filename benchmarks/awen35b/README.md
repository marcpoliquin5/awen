# AWEN benchmark smoke test

Run from the repository root with Python 3.12 and Docker running Linux containers:

```sh
python -m pip install -r benchmarks/awen35b/smoke-requirements.txt
python -m benchmarks.awen35b.smoke
```

The required quality gate gives the smoke test five minutes. It uses Harbor
0.28.0, a small digest-pinned CPU image, and a scripted HTTP server on a free
loopback port. The first run may need to pull the image. It needs no model
weights, GPU, API key, or Terminal-Bench dataset download.

The smoke test runs a checked-in Harbor task with a real Docker environment and
verifier. It checks that truncated tool arguments are repaired before replay,
that both agent arms handle a missing tool call, and that the supervisor
restarts a crashed inference server and reruns the trial once. The verifier
must score both successful trials at 1. The jobs and server logs go into a
temporary directory. The test exercises the E-055 supervisor's per-trial path
without starting the experiment or accessing the E-053 container.
