"""Aggregate-only GitHub Actions adapter for the released Linux snapshot engine."""
import hashlib
import json
import os
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory
import urllib.request

WHEEL = "https://files.pythonhosted.org/packages/de/79/f5edfb3f7bd521d51aab09eac58b4f32eb5aefec5676cacc3dc62c3fd171/web_growth_guard-0.7.1-py3-none-any.whl"
DIGEST = "80e35e91f5384c3608a4af547522d39d057e7d58403dc2824963c5a19ed32043"
STATUS = {"CLEAR": 0, "REVIEW": 3, "BLOCK": 2, "ERROR": 1}


def install_engine(directory, data):
    if hashlib.sha256(data).hexdigest() != DIGEST:
        raise ValueError("Unexpected wheel")
    wheel = Path(directory) / "engine.whl"
    wheel.write_bytes(data)
    sys.path.insert(0, str(wheel))


def checked_path(workspace, relative):
    if not relative or len(relative) > 512:
        raise ValueError("Bad path length")
    current = workspace
    for part in relative.split("/"):
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_. -]{0,127}", part) or part.endswith(" "):
            raise ValueError("Bad path component")
        current = current / part
        if current.is_symlink():
            raise ValueError("Symlink")
    return current.resolve(strict=True)


def inputs(env):
    workspace = Path(env["GITHUB_WORKSPACE"]).resolve(strict=True)
    root = checked_path(workspace, env["WGG_SNAPSHOT"])
    baseline = checked_path(workspace, env["WGG_BASELINE"])
    if not root.is_dir() or baseline.is_relative_to(root):
        raise ValueError("Expected separate inputs")
    if not baseline.is_file() or baseline.stat().st_nlink != 1:
        raise ValueError("Bad baseline")
    with baseline.open("rb") as f:
        data = f.read(4194305)
    if len(data) > 4194304:
        raise ValueError("Oversized baseline")
    return root, json.loads(data)


def evaluate(root, baseline):
    from web_growth_guard.core import audit, compare

    result = compare(baseline, audit(root))
    codes = sorted({x["code"] for x in result["added"] + result["current_errors"]})
    if not all(re.fullmatch(r"[A-Z0-9_]{1,80}", code) for code in codes):
        raise ValueError("Unexpected finding")
    return dict(decision=result["decision"], added=len(result["added"]),
                errors=len(result["current_errors"]), codes=",".join(codes))


def report(values, env):
    decision = values["decision"]
    with open(env["GITHUB_OUTPUT"], "a", encoding="utf-8") as stream:
        for key, value in values.items():
            stream.write(f"{key}={value}\n")
    message = f"Web Growth Guard — {decision}"
    if decision != "ERROR":
        message += f"\n\nNew findings: {values['added']} · Current errors: {values['errors']}"
        if values["codes"]:
            message += "\n\nChecks: " + " ".join(f"\x60{x}\x60" for x in values["codes"].split(","))
    else:
        message += "\n\n" + values["reason"]
    print(message, flush=True)
    with open(env["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as summary:
        summary.write("## " + message + "\n")
    return STATUS[decision]


def main():
    reason = "Use a standard Linux runner with Python 3.11 or newer."
    try:
        if sys.platform != "linux" or sys.version_info < (3, 11):
            raise RuntimeError()
        reason = "Check workspace paths, file types and reviewed baseline JSON."
        root, baseline = inputs(os.environ)
        reason = "Could not load the pinned wheel. Check PyPI access and SHA-256."
        with TemporaryDirectory() as directory:
            with urllib.request.urlopen(WHEEL, timeout=20) as response:
                install_engine(directory, response.read(1048576))
            reason = "Check the manifest, files and baseline scope with the 0.7.1 CLI."
            result = evaluate(root, baseline)
    except Exception:
        # CLI errors can contain untrusted page data or paths. Keep those out of CI logs.
        result = dict(decision="ERROR", reason=reason)
    return report(result, os.environ)


if __name__ == "__main__":
    sys.exit(main())
