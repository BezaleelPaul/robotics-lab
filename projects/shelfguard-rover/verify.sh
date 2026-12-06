#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT"

echo "=== 0. Pre-CAD Component Fit & Clearance Gate ==="
python3 cad/check_fit.py

echo "=== 1. C++ Kinematics & PID Tests ==="
g++ -std=c++17 -O2 firmware/test/test_kinematics.cpp -o /tmp/test_kinematics
/tmp/test_kinematics
rm -f /tmp/test_kinematics

echo "=== 2. Python Simulation & API Tests ==="
python3 -m unittest discover -s tests -v

echo "=== 3. KiCad 10 DRC Gate ==="
for f in electronics/*.kicad_pcb; do
  ~/.local/bin/kicad-cli pcb drc --format json "$f" -o /tmp/drc.json >/dev/null 2>&1
  python3 -c "
import json, sys
d = json.load(open('/tmp/drc.json'))
real = [v for v in d.get('violations', []) if v['type'] != 'lib_footprint_issues']
unc = d.get('unconnected_items', [])
print(f'$f: real_violations={len(real)}, unconnected={len(unc)}')
sys.exit(1 if (real or unc) else 0)
"
done

echo "=== 4. Archify Architecture Check ==="
~/.local/bin/archify check .archify/architecture.html >/dev/null
echo "Archify check: PASS"
echo "ALL GATES PASSED!"
