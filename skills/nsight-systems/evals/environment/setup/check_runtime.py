"""Smoke-test the prepared Nsys image with fresh trial homes and no pip index.

At image build time no report is supplied. To verify offline report analysis:
python3 /opt/nsys-eval-setup/check_runtime.py --report /workspace/input/example.nsys-rep
"""

import argparse
import os
import shutil
import subprocess
import tempfile
from pathlib import Path


def check_runtime(report=None, recipe="cuda_api_sum"):
    binary = Path(os.environ["NSYS_PATH"]) / "nsys"
    interpreter = Path(os.environ["NSYSPYTHONEXE"])
    if not binary.is_file() or not interpreter.is_file():
        raise RuntimeError("The image must contain Nsys and its prepared Python environment")
    for _ in range(2):
        with tempfile.TemporaryDirectory(prefix="nsys-image-check-") as directory:
            work = Path(directory)
            home = work / "home"
            home.mkdir()
            env = dict(os.environ, HOME=str(home), PIP_NO_INDEX="1",
                       XDG_CACHE_HOME=str(home / ".cache"),
                       XDG_CONFIG_HOME=str(home / ".config"),
                       XDG_DATA_HOME=str(home / ".local/share"))
            probe = work / "probe.csv"
            probe.write_text("value\n1\n", encoding="utf-8")
            commands = [
                ["--version"], ["--help"], ["docs", "--help"], ["docs", "cuda"],
                ["survey", "--help"], ["recipe", recipe, "--help"],
                ["query", str(probe), "--sql", "SELECT COUNT(*) AS rows FROM probe"],
            ]
            if report is not None:
                # Nsys may create Parquet exports next to its input. Keep those
                # outputs in scratch space, leaving the mounted fixture intact.
                trial_report = work / report.name
                shutil.copy2(report, trial_report)
                commands += [
                    ["survey", str(trial_report)],
                    ["query", str(trial_report), "--sql", "SELECT COUNT(*) AS strings FROM StringIds"],
                    ["recipe", recipe, "--input", str(trial_report),
                     "--format", "csv", "--output", str(work / "recipe-output")],
                ]
            for arguments in commands:
                print("Checking:", arguments[:2], flush=True)
                subprocess.run([str(binary), *arguments], env=env, cwd=work,
                               check=True, timeout=180, stdout=subprocess.DEVNULL)
            if (home / ".nsightsystems/venv").exists():
                raise RuntimeError("Nsys created a trial-local dependency environment")
    print("Prepared Nsys works with fresh trial homes and PIP_NO_INDEX=1", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", type=lambda value: Path(value).resolve())
    parser.add_argument("--recipe", default="cuda_api_sum")
    arguments = parser.parse_args()
    check_runtime(arguments.report, arguments.recipe)
