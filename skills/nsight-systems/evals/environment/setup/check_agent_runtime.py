#!/usr/bin/env python3
"""Offline native-agent and prepared-Nsys check; no inference or installation."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


def main():
    if len(sys.argv) != 1 or os.getuid() != 1000 or os.getgid() != 1000:
        raise SystemExit("candidate_check_requires_uid_gid_1000")
    root = Path("/opt/skillevaluator/runtimes")
    expected = {"codex": "0.124.0"}
    for agent, version in expected.items():
        metadata = json.loads((root / agent / "share/package/package.json").read_text())
        actual = metadata.get("version")
        if not isinstance(actual, str) or not (actual == version or actual.startswith(version + "-")):
            raise SystemExit("candidate_runtime_metadata_mismatch")
    for tool in ("codex", "rg"):
        if shutil.which(tool) != "/usr/local/bin/" + tool:
            raise SystemExit("candidate_runtime_path_mismatch")
    with tempfile.TemporaryDirectory(prefix="nsight-native-agent-home-") as home:
        environment = {
            "HOME": home,
            "PATH": os.environ["PATH"],
            "NSYS_PATH": "/opt/nvidia/nsight-systems-cli/2026.6.1/target-linux-x64",
            "NSYSPYTHONEXE": "/opt/nsys-python/bin/python",
            "PYTHONDONTWRITEBYTECODE": "1",
        }
        for tool, exact in (("codex", "codex-cli 0.124.0"), ("rg", None)):
            result = subprocess.run(
                ["/usr/local/bin/" + tool, "--version"], env=environment,
                stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                text=True, timeout=30,
            )
            if result.returncode or (exact is not None and result.stdout.strip() != exact):
                raise SystemExit("candidate_runtime_version_check_failed")
        result = subprocess.run(
            [sys.executable, "/opt/nsys-eval-setup/check_runtime.py"], env=environment,
            stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            timeout=300,
        )
        if result.returncode:
            raise SystemExit("candidate_prepared_nsight_check_failed")
    print(json.dumps({"uid": 1000, "gid": 1000, "fresh_home": True,
                      "codex": "0.124.0", "rg_executable": True, "prepared_nsight": True}))


if __name__ == "__main__":
    try:
        main()
    except Exception:
        raise SystemExit("candidate_native_runtime_check_failed") from None
