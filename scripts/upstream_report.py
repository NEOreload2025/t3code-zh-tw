"""Compare the latest upstream stable release; never certify compatibility."""
import hashlib
import json
import os
from pathlib import Path
import re
import sys
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from . import prepare, releases, zh_tw

API = "https://api.github.com/repos/pingdotgg/t3code"
RAW = "https://raw.githubusercontent.com/pingdotgg/t3code"
BRIDGE = (
    "packages/contracts/src/ipc.ts",
    "apps/desktop/src/preload.ts",
    "apps/desktop/src/app/DesktopCustomFrontend.ts",
)
LIMIT = 8_000_000


def get(url, *, missing_ok=False, api=False):
    headers = {"User-Agent": "t3code-zh-tw-compatibility-check"}
    if api:
        headers["Accept"] = "application/vnd.github+json"
        token = os.environ.get("GITHUB_TOKEN")
        if token:
            headers["Authorization"] = "Bearer " + token
    try:
        with urlopen(Request(url, headers=headers), timeout=30) as response:
            data = response.read(LIMIT + 1)
    except HTTPError as error:
        if missing_ok and error.code == 404:
            return None
        raise
    if len(data) > LIMIT:
        raise ValueError("Upstream response exceeded size limit")
    return data


def raw(commit, path, *, missing_ok=False):
    return get(f"{RAW}/{commit}/{path}", missing_ok=missing_ok)


def compare_catalogs(old, new):
    added, removed, changed = zh_tw.differences(old, new)
    return {
        "added": {key: new[key] for key in sorted(added)},
        "removed": {key: old[key] for key in sorted(removed)},
        "changed": {key: {"before": old[key], "after": new[key]} for key in sorted(changed)},
    }


def run(out):
    release = json.loads(get(API + "/releases/latest", api=True))
    tag = release.get("tag_name")
    if release.get("draft") is not False or release.get("prerelease") is not False:
        raise ValueError("Latest release is not stable")
    if not isinstance(tag, str) or not re.fullmatch(r"v[0-9]+\.[0-9]+\.[0-9]+", tag):
        raise ValueError("Unexpected upstream tag")
    commit_data = json.loads(get(API + "/commits/" + tag, api=True))
    commit = commit_data.get("sha")
    if not isinstance(commit, str) or not re.fullmatch(r"[0-9a-f]{40}", commit):
        raise ValueError("Unexpected upstream commit")
    base_commit = releases.RELEASES[releases.BASE]["commit"]
    if tag == releases.BASE and commit != base_commit:
        raise ValueError("The validated tag no longer points to its pinned commit")
    old_catalog = zh_tw.catalog(releases.read_source(releases.BASE, releases.EN, True))
    new_bytes = raw(commit, releases.EN, missing_ok=True)
    if new_bytes is None:
        raise ValueError("Upstream English catalog is missing; manual investigation required")
    new_catalog = zh_tw.catalog(new_bytes.decode("utf-8"))
    differences = compare_catalogs(old_catalog, new_catalog)
    paths = tuple(dict.fromkeys((releases.EN,) + releases.INTEGRATION + BRIDGE))
    changes = []
    for path in paths:
        if path in (releases.EN,) + releases.INTEGRATION:
            baseline = releases.read_source(releases.BASE, path, True).encode("utf-8")
        else:
            baseline = raw(base_commit, path)
        candidate = new_bytes if path == releases.EN else raw(commit, path, missing_ok=True)
        status = "missing" if candidate is None else "unchanged" if baseline == candidate else "changed"
        changes.append((path, status))
    out.mkdir(parents=True, exist_ok=True)
    (out / "catalog-diff.json").write_text(
        json.dumps(differences, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    lines = [
        "# Upstream stable compatibility report", "",
        f"- Validated baseline: {releases.BASE} @ `{base_commit}`",
        f"- Latest stable: {tag} @ `{commit}`",
        "- Status: " + ("same pinned release" if tag == releases.BASE else "new release; review required"),
        "- This report is a change detector, not a compatibility certification.",
        f"- Catalog: {len(differences['added'])} added, {len(differences['removed'])} removed, "
        f"{len(differences['changed'])} changed.",
        f"- [Compare source commits](https://github.com/pingdotgg/t3code/compare/{base_commit}...{commit})",
        "", "| Integration file | Status |", "| --- | --- |",
    ]
    lines.extend(f"| `{path}` | {status} |" for path, status in changes)
    lines.extend(["", "Review catalog-diff.json, upstream changes, build, browser, and desktop bridge "
                  "before changing the validated compatibility statement.", ""])
    report = "\n".join(lines)
    (out / "compatibility-report.md").write_text(report, encoding="utf-8")
    print(report)
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as stream:
            stream.write(report)


if __name__ == "__main__":
    try:
        run(Path(sys.argv[1] if len(sys.argv) == 2 else ".work/upstream-report"))
    except (OSError, ValueError, KeyError, UnicodeError) as error:
        print(f"Upstream check failed: {error}", file=sys.stderr)
        raise SystemExit(2)
