#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
for f in gpu-report.json receipt.json receipt-verify.json run-status.json return-*.zip; do [[ ! -e "$f" ]] || { echo "Use a fresh extracted copy";exit 2; }; done
command -v cotutorial >/dev/null || { echo "CoTutorial absent; see README.md";exit 2; }
set +e
cotutorial run cotutorial.json --executor standard --allow-shell-probes --command-timeout 180 --receipt-out receipt.json --json
rc=$?
vr=125
if [[ -f receipt.json ]]; then cotutorial receipt verify receipt.json --json > receipt-verify.json;vr=$?;fi
set -e
python3 -B - "$rc" "$vr" <<'PY'
import datetime,hashlib,json,pathlib,sys,zipfile
stamp=datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%d-%H%M%SZ')
files=[n for n in ('gpu-report.json','receipt.json','receipt-verify.json') if pathlib.Path(n).is_file()]
pathlib.Path('run-status.json').write_text(json.dumps({'cotutorial_exit':int(sys.argv[1]),'receipt_verify_exit':int(sys.argv[2]),'finished_at_utc':stamp,'files_sha256':{n:hashlib.sha256(pathlib.Path(n).read_bytes()).hexdigest() for n in files},'production_gate':'HOLD'},indent=2))
out='return-fixgpu-'+stamp+'.zip'
with zipfile.ZipFile(out,'x',compression=zipfile.ZIP_DEFLATED) as z:
 for n in files+['run-status.json']:z.write(n)
print(out)
PY
exit "$rc"
