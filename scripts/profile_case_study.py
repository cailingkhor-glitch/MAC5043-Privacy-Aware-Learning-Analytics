
import argparse
import getpass
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

JOBS = {
    "E01": "random_forest",
    "E04": "neural_network",
    "E07": "dp_sgd",
    "E10": "dp_sgd",
    "E13": "dp_sgd",
    "E16": "dp_sgd",
    "E19": "fedavg",
    "SC01": "fedavg_scalability",
    "SC02": "fedavg_scalability",
    "SC03": "fedavg_scalability",
}

CHILD = """
import sys
import runpy
import psutil
import json
import time
from pathlib import Path

rid, family = sys.argv[1:]

script = Path.cwd() / "src" / ("train_" + family + ".py")

sys.path.insert(0, str(script.parent))
sys.argv = [str(script), "--run-id", rid]

start = time.perf_counter()

runpy.run_path(str(script), run_name="__main__")

elapsed = time.perf_counter() - start

peak = psutil.Process().memory_info().peak_wset / (1024 ** 2)

suffix = "fedavg" if family == "fedavg_scalability" else family

result = json.loads(
    Path("results", rid + "_" + suffix + ".json")
    .read_text(encoding="utf-8")
)

assert result["database"] == "mac5043_final_reproduction"

report = dict(
    run_id=rid,
    model_family=suffix,
    training_seconds=result["training_seconds"],
    process_peak_mib=peak,
    pipeline_seconds=elapsed,
)

if rid.startswith("SC"):
    report.update(
        clients=result["clients"],
        test=result["test"],
    )

Path("results", "profile_" + rid + ".json").write_text(
    json.dumps(report, indent=2),
    encoding="utf-8",
)

print("PROFILE:", report)
"""


def main():
    parser = argparse.ArgumentParser(
        description="Isolated computational efficiency and scalability profiling"
    )

    parser.add_argument(
        "--run-id",
        nargs="+",
        choices=list(JOBS),
        default=list(JOBS),
    )

    parser.add_argument(
        "--dry-run",
        action="store_true",
    )

    args = parser.parse_args()

    for rid in args.run_id:
        assert (ROOT / "configs" / (rid + ".json")).is_file()
        assert (
            ROOT / "src" / ("train_" + JOBS[rid] + ".py")
        ).is_file()

        print(rid, JOBS[rid])

    compile(CHILD, "profiling_worker", "exec")

    if args.dry_run:
        print(
            "DRY RUN PASSED:",
            len(args.run_id),
            "configurations",
        )
        return

    if os.name != "nt":
        raise RuntimeError(
            "Windows peak working set measurement required"
        )

    private = Path.home() / "MAC5043_Private_Evidence"
    private.mkdir(exist_ok=True)

    workspace = Path(
        tempfile.mkdtemp(
            prefix="profiling_",
            dir=private,
        )
    )

    shutil.copytree(ROOT / "src", workspace / "src")
    shutil.copytree(ROOT / "configs", workspace / "configs")

    (workspace / "results").mkdir()

    env = os.environ.copy()

    env.update(
        OULAD_DB="mac5043_final_reproduction",
        PGSSLMODE="require",
        PGPASSWORD=getpass.getpass("PostgreSQL password: "),
    )

    for rid in args.run_id:
        subprocess.run(
            [sys.executable, "-c", CHILD, rid, JOBS[rid]],
            cwd=workspace,
            env=env,
            check=True,
        )

    print("PROFILING COMPLETED:", len(args.run_id))
    print("Private workspace:", workspace)


if __name__ == "__main__":
    main()
