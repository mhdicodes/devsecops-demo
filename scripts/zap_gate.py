"""Quality gate for the ZAP report.

Fails (exit 1) if ZAP found a Medium or High alert that is not in .zap-ignore.
Usage: python scripts/zap_gate.py zap-report.json
"""
import json
import sys
from pathlib import Path

RISK = {"0": "Info", "1": "Low", "2": "Medium", "3": "High"}


def load_ignored(path=".zap-ignore"):
    p = Path(path)
    if not p.exists():
        return set()
    ids = set()
    for line in p.read_text().splitlines():
        line = line.split("#")[0].strip()
        if line:
            ids.add(line)
    return ids


def main(report_path):
    report = json.loads(Path(report_path).read_text())
    ignored = load_ignored()
    counts = {"High": 0, "Medium": 0, "Low": 0, "Info": 0}
    blocking = []
    for site in report.get("site", []):
        for alert in site.get("alerts", []):
            level = RISK.get(str(alert.get("riskcode")), "Info")
            counts[level] += 1
            if level in ("High", "Medium") and str(alert.get("pluginid")) not in ignored:
                blocking.append((level, alert.get("name"), alert.get("pluginid")))
    print("ZAP alerts:", counts)
    if blocking:
        for level, name, pid in blocking:
            print(f"BLOCKING {level}: {name} (plugin {pid})")
        return 1
    print("Quality gate OK: no Medium or High alert.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
