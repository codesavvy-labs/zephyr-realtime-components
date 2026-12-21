#!/usr/bin/env python3
"""Run the existing native_sim checks in fresh, isolated application trees."""
import argparse
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / "tools"
APPS = ("producer-consumer", "reader-writer")


def check_environment():
    from importlib.metadata import version

    if sys.version_info[:2] != (3, 12) or sys.prefix == sys.base_prefix:
        raise ValueError("activate the Python 3.12 virtual environment")
    for tool in ("python", "west", "gcc", "g++", "c++", "cmake", "ninja", "dtc", "git"):
        executable = shutil.which(tool)
        if not executable:
            raise ValueError(f"missing tool: {tool}")
        if tool in ("python", "west") and Path(executable).parent != Path(sys.prefix) / "bin":
            raise ValueError(f"{tool} must come from the active venv")
    if os.getenv("ZEPHYR_TOOLCHAIN_VARIANT") != "host":
        raise ValueError("set ZEPHYR_TOOLCHAIN_VARIANT=host")
    base = Path(os.environ.get("ZEPHYR_BASE", ""))
    if not base.is_absolute() or not (base / "west.yml").is_file():
        raise ValueError("set ZEPHYR_BASE to the absolute Zephyr checkout path")
    for pin in (TOOLS / "constraints.txt").read_text().splitlines():
        package, expected = pin.split("==")
        if version(package) != expected:
            raise ValueError(f"expected {pin}")
    from west.manifest import Manifest

    subprocess.run(["python", "-m", "pip", "--isolated", "check", "--no-cache-dir"],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)

    manifest = Manifest.from_topdir(str(base.parent))
    for project in manifest.projects:
        if not manifest.is_active(project):
            continue
        expected = project.revision
        if project.name == "manifest":
            if Path(project.abspath).resolve() != base.resolve():
                raise ValueError("wrong west manifest root")
            expected = (TOOLS / "zephyr-revision").read_text().strip()
        if not project.is_cloned() or project.sha("HEAD") != expected:
            raise ValueError(f"missing or incorrect revision: {project.name}")


def stage(app, dest):
    # Copy current tracked contents (including local edits), never old build trees.
    source = ROOT / "apps" / app
    files = subprocess.check_output(["git", "ls-files", "-z"], cwd=source)
    for name in files.decode().split("\0")[:-1]:
        target = dest / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source / name, target)


def sanitize(line, work):
    line = re.sub(r"\x1b\[[0-9;]*m", "", line)
    if re.search(r"(?i)token|password|secret|authorization|private.key|://|credential", line):
        return "[redacted]\n"
    for path in (work, os.environ["ZEPHYR_BASE"], sys.prefix, ROOT, Path.home()):
        line = line.replace(str(path), "<local>")
    return re.sub(r"/(?:home|tmp|Users|mnt)/[^\s]+", "<local>", line)


def verify(app, logs):
    commands = [["./tests/run_tests.sh"]] if app == APPS[0] else [
        ["west", "build", "-b", "native_sim/native/64", "-d", "build", "."],
        ["./build/zephyr/zephyr.exe"],
        ["python", "-m", "unittest", "discover", "-s", "tests", "-v"],
    ]
    with tempfile.TemporaryDirectory(prefix="zephyr-check-") as work:
        dest = Path(work) / app
        stage(app, dest)
        with (logs / f"{app}.log").open("w", buffering=1) as output:
            for cmd in commands:
                print(app, *cmd, flush=True)
                print("$", *cmd, file=output, flush=True)
                start = time.monotonic()
                with subprocess.Popen(cmd, cwd=dest, stdout=subprocess.PIPE,
                                      stderr=subprocess.STDOUT, text=True, errors="replace") as proc:
                    for line in proc.stdout:
                        output.write(sanitize(line, work))
                    code = proc.wait()
                result = f"{app} exit={code} elapsed={time.monotonic()-start:.3f}s"
                print(result, flush=True)
                print(result, file=output, flush=True)
                if code:
                    return code
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("app", choices=(*APPS, "both"), nargs="?", default="both")
    args = parser.parse_args()
    parent = ROOT / "verification-logs"
    parent.mkdir(exist_ok=True)
    logs = Path(tempfile.mkdtemp(dir=parent, prefix="run-"))
    print("Evidence:", logs.relative_to(ROOT), flush=True)
    os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
    with (logs / "summary.log").open("w") as summary:
        try:
            check_environment()
            status = 0
            for app in APPS if args.app == "both" else [args.app]:
                code = verify(app, logs)
                status = status or code
                message = f"{app}: {'FAIL' if code else 'PASS'} (exit {code})"
                print(message, flush=True)
                print(message, file=summary, flush=True)
            return status
        except (OSError, ValueError, ImportError, subprocess.SubprocessError) as exc:
            message = str(exc) if isinstance(exc, ValueError) else type(exc).__name__
            print("Infrastructure failure:", message, file=sys.stderr)
            print("Infrastructure failure:", message, file=summary)
            return 1


if __name__ == "__main__":
    sys.exit(main())
