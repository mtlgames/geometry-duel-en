"""The one-command check (the pre-commit hook runs it): the dump's hash, the text lint, then every test.

    python -X utf8 tools/check.py

The steps don't depend on each other and run at the same time; each prints its output when it ends. test_phase7.py
builds a disc of its own and takes most of the time, so it is a step by itself. Exit 1 if any step fails.
"""
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PYTEST = ["-m", "pytest", "-q", "-rs", "-p", "no:cacheprovider"]
SLOW = "tests/test_phase7.py"
STEPS = [["tools/check_rom.py"], ["tools/batches.py", "lint"], [*PYTEST, SLOW],
         [*PYTEST, "tests", f"--ignore={SLOW}"]]


def run(step):
    return subprocess.run([sys.executable, "-X", "utf8", *step], cwd=ROOT, stdin=subprocess.DEVNULL,
                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf8", errors="replace")


def main():
    failed = []
    with ThreadPoolExecutor(len(STEPS)) as pool:
        jobs = {pool.submit(run, step): " ".join(step) for step in STEPS}
        for job in as_completed(jobs):
            p = job.result()
            print("==", jobs[job], flush=True)
            print(p.stdout.rstrip(), flush=True)
            if p.returncode:
                failed.append(jobs[job])
    print("check: " + (f"FAILED ({'; '.join(sorted(failed))})" if failed else "ok"))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
