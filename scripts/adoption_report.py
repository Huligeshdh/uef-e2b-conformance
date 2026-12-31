"""Collect UEF adoption metrics from public sources and print a Markdown table.

    python scripts/adoption_report.py
    python scripts/adoption_report.py --json metrics.json

Every number comes from a public API or is reported as "n/a" with the reason.
Nothing is estimated or typed in by hand.
"""
from __future__ import annotations

import argparse
import json
import urllib.error
import urllib.request

REPO = "Huligeshdh/uef-e2b-conformance"
PYPI = "uef-conformance"
NPM = "@uef/sdk"
UA = {"User-Agent": "uef-adoption-report/1.0"}


def _get(url: str, timeout: int = 20):
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8")), None
    except urllib.error.HTTPError as exc:
        return None, f"HTTP {exc.code}"
    except Exception as exc:  # noqa: BLE001 - report the reason, do not guess
        return None, str(exc)[:120]


def github() -> dict:
    data, err = _get(f"https://api.github.com/repos/{REPO}")
    if data is None:
        return {"stars": None, "forks": None, "open_issues": None, "error": err}
    contribs, cerr = _get(f"https://api.github.com/repos/{REPO}/contributors?per_page=100")
    external = None
    if isinstance(contribs, list):
        external = sum(1 for c in contribs if c.get("login", "").lower() != "huligeshdh")
    return {
        "stars": data.get("stargazers_count"),
        "forks": data.get("forks_count"),
        "open_issues": data.get("open_issues_count"),
        "external_contributors": external,
        "error": cerr,
    }


def pypi() -> dict:
    data, err = _get(f"https://pypistats.org/api/packages/{PYPI}/recent")
    if data is None:
        return {"downloads_week": None, "error": err}
    return {"downloads_week": data.get("data", {}).get("last_week"), "error": None}


def npm() -> dict:
    data, err = _get(f"https://api.npmjs.org/downloads/point/last-week/{NPM}")
    if data is None:
        return {"downloads_week": None, "error": err}
    return {"downloads_week": data.get("downloads"), "error": None}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", dest="json_path", default=None)
    args = parser.parse_args()

    metrics = {"github": github(), "pypi": pypi(), "npm": npm()}
    g, p, n = metrics["github"], metrics["pypi"], metrics["npm"]

    def show(value, err):
        return str(value) if value is not None else f"n/a ({err or 'not available'})"

    print("| Metric | Value |")
    print("| --- | --- |")
    print(f"| GitHub stars | {show(g.get('stars'), g.get('error'))} |")
    print(f"| GitHub forks | {show(g.get('forks'), g.get('error'))} |")
    print(f"| Open issues + PRs | {show(g.get('open_issues'), g.get('error'))} |")
    print(f"| External contributors | {show(g.get('external_contributors'), g.get('error'))} |")
    print(f"| PyPI {PYPI} downloads (7d) | {show(p.get('downloads_week'), p.get('error'))} |")
    print(f"| npm {NPM} downloads (7d) | {show(n.get('downloads_week'), n.get('error'))} |")

    if args.json_path:
        with open(args.json_path, "w", encoding="utf-8") as fh:
            json.dump(metrics, fh, indent=2)
        print(f"\nwritten: {args.json_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
