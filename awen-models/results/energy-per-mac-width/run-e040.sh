set -euo pipefail
commit=698dcbffcb71716dfeb9b59091dd3447921d6682
git init /work/awen
cd /work/awen
git remote add origin https://github.com/marcpoliquin5/awen.git
git -c core.autocrlf=false fetch --depth 1 origin "$commit"
git -c core.autocrlf=false checkout --detach FETCH_HEAD
test "$(git rev-parse HEAD)" = "$commit"
export PYTHONPATH=/work/awen/awen-models:/work/awen/awen-ecosystem/python_awen
python -m pip check
python -m pytest awen-models/tests/test_width_scaling.py awen-native/tests awen-ecosystem/python_awen/tests research/tests -q
python scripts/validate_repository.py
python scripts/hardcoded_defaults.py --check
python scripts/validate_json.py
cd awen-models
mkdir -p results/energy-per-mac-width
python - <<'PY'
import datetime,json,pathlib,subprocess,time
start=datetime.datetime.now(datetime.timezone.utc).isoformat()
t=time.perf_counter()
subprocess.run(['python','-m','awen_models.width_scaling','--registration','e040','--out','results/energy-per-mac-width/results.json'],check=True)
p=pathlib.Path('results/energy-per-mac-width/results.json')
r=json.loads(p.read_bytes())
print(json.dumps({'verdict':r['verdict'],'failures':r['failures'],'points':len(r['points']),'captures':len(r['captures']),'prediction_p1':r['prediction_p1']},indent=2),flush=True)
pathlib.Path('/work/run-metadata.json').write_text(json.dumps({'started_utc':start,'elapsed_seconds':time.perf_counter()-t},indent=2)+'\n')
if r['verdict']!='pass':raise SystemExit('E-040 failed its registered verdict rule; result retained')
PY
python -m awen_models.width_scaling --registration e040 --out /work/e040-repeat.json
cmp results/energy-per-mac-width/results.json /work/e040-repeat.json
sha256sum results/energy-per-mac-width/results.json
python -m pip freeze > /work/pip-freeze.txt
python - <<'PY' > /work/environment.txt
import platform,os,torch,numpy,transformers,yaml
print('python',platform.python_version(),'torch',torch.__version__,'numpy',numpy.__version__,'transformers',transformers.__version__,'pyyaml',yaml.__version__)
print(platform.platform())
print('available_cpus',os.cpu_count(),'torch_threads',torch.get_num_threads(),'CUDA_VISIBLE_DEVICES',os.environ['CUDA_VISIBLE_DEVICES'])
PY
cat /work/environment.txt
cd /work/awen
python scripts/phase1_devices.py --devices cpu,auto,photonic-sim --out /work/phase1-devices.json
python scripts/phase1_devices.py --devices cpu,photonic-sim --ideal --out /work/phase1-devices-ideal.json
