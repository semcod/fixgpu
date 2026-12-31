#!/usr/bin/env bash
# Measure through CoTutorial, seal the report hash and pack everything locally.
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"

files=(gpu-report.json receipt.json receipt-verify.json seal.json seal-receipt.json seal-verify.json)
for f in "${files[@]}" run-status.json return-*.zip; do
  [[ ! -e "$f" ]] || { echo "Use a fresh extracted copy"; exit 2; }
done
command -v cotutorial >/dev/null || { echo "CoTutorial absent; see README.md"; exit 2; }

# run PLAN RECEIPT VERIFICATION: sets rc (the run) and vr (its receipt)
run() {
  rc=0 vr=125
  cotutorial run "$1" --executor standard --allow-shell-probes --command-timeout 180 --receipt-out "$2" --json || rc=$?
  [[ ! -f "$2" ]] || { vr=0; cotutorial receipt verify "$2" --json > "$3" || vr=$?; }
}

run cotutorial.json receipt.json receipt-verify.json
measured=$rc measured_receipt=$vr
sealed=125 sealed_receipt=125 covered=125
if [[ $measured == 0 && -f gpu-report.json ]]; then
  python3 -B -m fixgpu.receipt seal gpu-report.json seal.json
  run seal.json seal-receipt.json seal-verify.json
  sealed=$rc sealed_receipt=$vr
  if [[ -f seal-receipt.json ]]; then
    covered=0
    python3 -B -m fixgpu.receipt check gpu-report.json seal-receipt.json || covered=$?
  fi
fi

python3 -B - "$measured" "$measured_receipt" "$sealed" "$sealed_receipt" "$covered" "${files[@]}" <<'PY'
import datetime
import hashlib
import json
import pathlib
import sys
import zipfile

names = ("cotutorial_exit", "receipt_verify_exit", "seal_exit", "seal_verify_exit", "seal_check_exit")
codes = dict(zip(names, map(int, sys.argv[1:6])))
stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%d-%H%M%SZ")
files = [name for name in sys.argv[6:] if pathlib.Path(name).is_file()]
status = {
    **codes,
    "finished_at_utc": stamp,
    "files_sha256": {n: hashlib.sha256(pathlib.Path(n).read_bytes()).hexdigest() for n in files},
    "production_gate": "HOLD",
}
pathlib.Path("run-status.json").write_text(json.dumps(status, indent=2))
out = f"return-fixgpu-{stamp}.zip"
with zipfile.ZipFile(out, "x", compression=zipfile.ZIP_DEFLATED) as archive:
    for name in [*files, "run-status.json"]:
        archive.write(name)
print(out)
PY

for code in "$measured" "$measured_receipt" "$sealed" "$sealed_receipt" "$covered"; do
  [[ $code == 0 ]] || exit "$code"
done
