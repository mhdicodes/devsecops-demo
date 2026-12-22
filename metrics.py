"""DevSecOps metrics dashboard.

Reads the GitHub API and writes:
  - metrics.json     (raw numbers)
  - dashboard.html   (simple dashboard, open it in a browser)
  - a Markdown summary printed on stdout (added to the run summary in CI)

Metrics: pipeline duration, success rate, MTTR (time to fix a failed pipeline),
open code-scanning alerts by severity.
Usage: GITHUB_TOKEN=... python scripts/metrics.py OWNER/REPO
"""
import json
import os
import statistics
import sys
import urllib.error
import urllib.request
from datetime import UTC, datetime

API = "https://api.github.com"


def parse(ts):
    return datetime.strptime(ts, "%Y-%m-%dT%H:%M:%SZ")


def api_get(path, token):
    req = urllib.request.Request(
        API + path,
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
        },
    )
    with urllib.request.urlopen(req, timeout=30) as r:  # nosec B310 (fixed https URL)
        return json.load(r)


def summarize(runs, issues, alerts):
    """Pure function: turns API data into metrics (easy to test)."""
    done = [r for r in runs if r.get("conclusion") in ("success", "failure")]
    durations = [
        (parse(r["updated_at"]) - parse(r["run_started_at"])).total_seconds()
        for r in done
        if r.get("run_started_at")
    ]
    ok = sum(1 for r in done if r["conclusion"] == "success")
    fix_hours = [
        (parse(i["closed_at"]) - parse(i["created_at"])).total_seconds() / 3600
        for i in issues
        if i.get("closed_at") and "pull_request" not in i
    ]
    severities = {"critical": 0, "high": 0, "medium": 0, "low": 0, "other": 0}
    for a in alerts:
        level = (a.get("rule", {}).get("security_severity_level") or "other").lower()
        severities[level if level in severities else "other"] += 1
    return {
        "pipeline_runs": len(done),
        "success_rate_percent": round(100 * ok / len(done), 1) if done else None,
        "median_duration_seconds": round(statistics.median(durations)) if durations else None,
        "failed_pipelines_fixed": len(fix_hours),
        "mttr_hours": round(statistics.mean(fix_hours), 2) if fix_hours else None,
        "open_code_alerts": severities,
    }


def card(title, value, color):
    return (
        f'<div class="c" style="border-top:6px solid {color}">'
        f'<div class="v">{value}</div><div class="t">{title}</div></div>'
    )


def render_html(m, repo, when):
    dur = m["median_duration_seconds"]
    dur_txt = f"{dur // 60} min {dur % 60} s" if dur is not None else "n/a"
    rate = m["success_rate_percent"]
    mttr = m["mttr_hours"]
    alerts = m["open_code_alerts"]
    cards = "".join(
        [
            card("Pipeline runs", m["pipeline_runs"], "#1A3AB8"),
            card("Success rate", f"{rate} %" if rate is not None else "n/a", "#0B8A5E"),
            card("Median pipeline duration", dur_txt, "#1A3AB8"),
            card("MTTR (failed pipeline to fix)", f"{mttr} h" if mttr is not None else "n/a", "#F5B800"),
            card("Open alerts: critical + high", alerts["critical"] + alerts["high"], "#C8283A"),
            card("Open alerts: medium + low", alerts["medium"] + alerts["low"], "#F5B800"),
        ]
    )
    return f"""<!doctype html><html lang="en"><meta charset="utf-8">
<title>DevSecOps dashboard</title>
<style>body{{font-family:Segoe UI,Arial,sans-serif;background:#f6f7fb;color:#1A1D2E;margin:32px}}
h1{{margin:0 0 4px}}.s{{color:#6B7392;margin-bottom:24px}}
.g{{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}}
.c{{background:#fff;border-radius:12px;padding:20px;box-shadow:0 1px 4px #0001}}
.v{{font-size:32px;font-weight:700}}.t{{color:#6B7392;margin-top:6px}}</style>
<h1>DevSecOps dashboard</h1><div class="s">{repo} - updated {when} UTC</div>
<div class="g">{cards}</div></html>"""


def render_markdown(m):
    a = m["open_code_alerts"]
    return "\n".join(
        [
            "## DevSecOps metrics",
            "| Metric | Value |",
            "|---|---|",
            f"| Pipeline runs | {m['pipeline_runs']} |",
            f"| Success rate | {m['success_rate_percent']} % |",
            f"| Median duration | {m['median_duration_seconds']} s |",
            f"| Failed pipelines fixed | {m['failed_pipelines_fixed']} |",
            f"| MTTR | {m['mttr_hours']} h |",
            f"| Open code alerts (crit/high/med/low) | {a['critical']}/{a['high']}/{a['medium']}/{a['low']} |",
        ]
    )


def main(repo):
    token = os.environ["GITHUB_TOKEN"]
    runs = api_get(f"/repos/{repo}/actions/workflows/ci.yml/runs?per_page=100&branch=main", token)
    issues = api_get(f"/repos/{repo}/issues?labels=pipeline-failure&state=closed&per_page=100", token)
    try:
        alerts = api_get(f"/repos/{repo}/code-scanning/alerts?state=open&per_page=100", token)
    except urllib.error.URLError as exc:  # the dashboard must still work without this API
        print("code scanning alerts not available:", exc, file=sys.stderr)
        alerts = []
    m = summarize(runs.get("workflow_runs", []), issues, alerts)
    with open("metrics.json", "w") as f:
        json.dump(m, f, indent=2)
    with open("dashboard.html", "w") as f:
        f.write(render_html(m, repo, datetime.now(UTC).strftime("%Y-%m-%d %H:%M")))
    print(render_markdown(m))


if __name__ == "__main__":
    main(sys.argv[1])
