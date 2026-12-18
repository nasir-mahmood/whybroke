"""Score whybroke on a folder of real cases: <case>/input.log + <case>/expected.json."""
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from whybroke.cli import diagnose  # noqa: E402

root = Path(sys.argv[1] if len(sys.argv) > 1 else "bench/cases")
cases = sorted(p for p in root.iterdir() if (p / "input.log").exists()) if root.exists() else []
ok = 0
for c in cases:
    exp = json.loads((c / "expected.json").read_text())
    t = time.time()
    area, d = diagnose((c / "input.log").read_text(), offline="--offline" in sys.argv)
    top = json.dumps(d.get("causes", [])[:1]).lower()
    hit = all(k.lower() in top for k in exp.get("cause_keywords", []))
    ok += hit
    print(f"{'PASS' if hit else 'FAIL'}  {c.name:30} area={area:12} {time.time() - t:5.1f}s")
print(f"\n{ok}/{len(cases)} correct" if cases else "No cases found. See bench/README.md")
