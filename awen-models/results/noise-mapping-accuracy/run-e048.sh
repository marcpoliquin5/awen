#!/usr/bin/env bash
# E-048 registered run inside awen-validation:cpu-installed (Python 3.12.16, Torch 2.14.1+cpu, Rust 1.99.1).
set -euo pipefail
commit="$1"
export OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 CUDA_VISIBLE_DEVICES=""
rm -rf /work/e048 && git init -q /work/e048 && cd /work/e048
git remote add origin https://github.com/marcpoliquin5/awen.git
git -c core.autocrlf=false fetch -q origin main "$commit"
git -c core.autocrlf=false checkout -q --detach "$commit"
test "$(git rev-parse HEAD)" = "$commit"
git cat-file -e 5bfc95626bccb8098360aa5b09fcf6b96db46916
python -m pip install -q --no-deps --force-reinstall ./awen-native ./awen-models 2>&1 | tail -2
python -m pip check
python -c "import awen_native,torch,platform;print('native ok', torch.__version__, platform.python_version())"
python -m pytest -q awen-models/tests/test_noise_mapping_accuracy.py awen-models/tests/test_photon_training.py 2>&1 | tail -2
cd awen-models
mkdir -p results/noise-mapping-accuracy
start=$(date -u +%Y-%m-%dT%H:%M:%SZ)
python -m awen_models.noise_mapping_accuracy --registration e048 --out results/noise-mapping-accuracy/results.json || echo "VERDICT NOT PASS (result kept)"
end=$(date -u +%Y-%m-%dT%H:%M:%SZ)
printf '{"started_utc": "%s", "ended_utc": "%s", "commit": "%s"}\n' "$start" "$end" "$commit" > /out/run-metadata.json
cp results/noise-mapping-accuracy/results.json /out/results.json
python -m pip freeze > /out/pip-freeze.txt
python -c "import json;r=json.load(open('/out/results.json'));print(r['verdict'], [f['check'] for f in r['failures']], r['predictions'], round(r['elapsed_seconds']))"
