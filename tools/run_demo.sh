#!/usr/bin/env bash
# tools/run_demo.sh — run a local demo: simulate attacks -> show alerts
set -e
cd "$(dirname "$0")/.."
# activate venv if present
if [ -f ids-env/bin/activate ]; then
  # shellcheck disable=SC1091
  source ids-env/bin/activate
fi

echo "Running simulated attacks (port-scan + brute) — this writes alerts to DB..."
python3 - <<'PY'
import sys, time
sys.path.insert(0, "src")
from detection import Detector
det = Detector()
# temporary thresholds tuned for demo
det.PORT_SCAN_THRESHOLD = 5
det.BRUTE_FORCE_THRESHOLD = 10

print("-> Simulating port-scan (5 ports)...")
for p in range(1,6):
    det.process_packet({'src':'10.11.99.1','dport':p,'dst':'10.11.99.2','ts':time.time()})
    time.sleep(0.02)

print("-> Simulating brute-force attempts (12 attempts)...")
for _ in range(12):
    det.process_packet({'src':'10.11.99.2','dst':'10.11.99.2','ts':time.time()})
    time.sleep(0.02)
PY

echo
echo "Demo done. Showing alerts:"
tools/show_alerts.py
