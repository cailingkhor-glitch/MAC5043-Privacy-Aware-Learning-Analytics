"""
MAC5043 supplementary computational efficiency
and scalability profiling.

Supports configurable isolated reproduction databases.

Original experimental configurations and
profiling methodology are preserved.

Records database provenance, training duration,
pipeline duration and Windows peak working set.
"""

import argparse
import getpass
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile

from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent

DATABASE = os.getenv(
    "OULAD_DB",
    "mac5043_final_reproduction"
)


def validate_database():

    if not re.fullmatch(
        r"mac5043_final_reproduction(?:_[a-z0-9_]+)?",
        DATABASE
    ):
        raise ValueError(
            "Unsafe database name. "
            "An isolated reproduction database is required."
        )

    if len(DATABASE) > 63:
        raise ValueError(
            "Database name exceeds PostgreSQL identifier limit."
        )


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
import os
import runpy
import psutil
import json
import time

from pathlib import Path

rid, family = sys.argv[1:]

database = os.environ["OULAD_DB"]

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

assert result["database"] == database

report = dict(
    run_id=rid,
    model_family=suffix,
    database=result["database"],
    training_seconds=result["training_seconds"],
    process_peak_mib=peak,
    pipeline_seconds=elapsed,
    memory_measurement="Windows process peak working set",
    memory_unit="MiB",
)

if rid.startswith("SC"):
    report.update(
        clients=result["clients"],
        test=result["test"],
    )

Path("results", "profile_" + rid + ".json").write_text(
    json.dumps(report, indent=2, allow_nan=False),
    encoding="utf-8",
)

print("PROFILE:", report)
"""


def verify_profile(profile_path, run_id):

    if not profile_path.is_file():

        raise FileNotFoundError(
            f"Missing profiling result: {profile_path.name}"
        )

    report = json.loads(
        profile_path.read_text(
            encoding="utf-8"
        )
    )

    expected_family = (
        "fedavg"
        if JOBS[run_id] == "fedavg_scalability"
        else JOBS[run_id]
    )

    assert report["run_id"] == run_id

    assert report["model_family"] == expected_family

    assert report["database"] == DATABASE

    assert (
        report["memory_measurement"]
        == "Windows process peak working set"
    )

    assert report["memory_unit"] == "MiB"

    training_seconds = float(
        report["training_seconds"]
    )

    process_peak_mib = float(
        report["process_peak_mib"]
    )

    pipeline_seconds = float(
        report["pipeline_seconds"]
    )

    assert math.isfinite(training_seconds)

    assert math.isfinite(process_peak_mib)

    assert math.isfinite(pipeline_seconds)

    assert training_seconds > 0

    assert process_peak_mib > 0

    assert pipeline_seconds > 0

    if run_id.startswith("SC"):

        assert "clients" in report

        assert "test" in report

    print(
        f"{run_id}: "
        f"Training={training_seconds:.4f}s, "
        f"Peak memory={process_peak_mib:.4f} MiB, "
        f"Pipeline={pipeline_seconds:.4f}s"
    )

    print("Database provenance: PASSED")

    print("Profiling result verification: PASSED")


def main():

    parser = argparse.ArgumentParser(
        description=(
            "Isolated computational efficiency "
            "and scalability profiling"
        )
    )

    parser.add_argument(
        "--run-id",
        nargs="+",
        choices=list(JOBS),
        default=list(JOBS)
    )

    parser.add_argument(
        "--dry-run",
        action="store_true"
    )

    args = parser.parse_args()

    validate_database()

    if len(set(args.run_id)) != len(args.run_id):

        raise ValueError(
            "Duplicate experiment IDs are not allowed."
        )

    print("=" * 60)
    print("MAC5043 COMPUTATIONAL EFFICIENCY AND SCALABILITY")
    print("=" * 60)

    print("Database:", DATABASE)

    print("Database name validation: PASSED")

    print("Planned runs:", len(args.run_id))

    for rid in args.run_id:

        config_path = (
            ROOT / "configs" / (rid + ".json")
        )

        script_path = (
            ROOT / "src" / ("train_" + JOBS[rid] + ".py")
        )

        assert config_path.is_file()

        assert script_path.is_file()

        config = json.loads(
            config_path.read_text(
                encoding="utf-8-sig"
            )
        )

        assert config["run_id"] == rid

        print(rid, JOBS[rid])

    compile(
        CHILD,
        "profiling_worker",
        "exec"
    )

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

    private = (
        Path.home()
        / "MAC5043_Private_Evidence"
    )

    if not private.is_dir():

        raise RuntimeError(
            "Existing private evidence directory required."
        )

    workspace = Path(
        tempfile.mkdtemp(
            prefix="profiling_",
            dir=private,
        )
    )

    print("Private workspace:", workspace)

    shutil.copytree(
        ROOT / "src",
        workspace / "src",
        ignore=shutil.ignore_patterns(
            "__pycache__",
            "*.pyc"
        )
    )

    shutil.copytree(
        ROOT / "configs",
        workspace / "configs"
    )

    (workspace / "results").mkdir()

    env = os.environ.copy()

    env.update(
        OULAD_DB=DATABASE,
        PGSSLMODE="require",
        PGGSSENCMODE="disable",
        PGPASSWORD=(
            os.environ.get("PGPASSWORD")
            or getpass.getpass("PostgreSQL password: ")
        ),
    )

    print(
        "PostgreSQL SSL mode:",
        env["PGSSLMODE"]
    )

    print(
        "PostgreSQL GSS encryption mode:",
        env["PGGSSENCMODE"]
    )

    completed = 0

    try:

        for rid in args.run_id:

            print("\n" + "=" * 60)

            print(
                f"[{completed + 1}/{len(args.run_id)}] "
                f"{rid} - {JOBS[rid]}"
            )

            profile_path = (
                workspace / "results"
                / f"profile_{rid}.json"
            )

            assert not profile_path.exists()

            subprocess.run(
                [
                    sys.executable,
                    "-c",
                    CHILD,
                    rid,
                    JOBS[rid]
                ],
                cwd=workspace,
                env=env,
                check=True,
            )

            verify_profile(
                profile_path,
                rid
            )

            completed += 1

    finally:

        env.pop("PGPASSWORD", None)

    assert completed == len(args.run_id)

    expected_profiles = {
        f"profile_{rid}.json"
        for rid in args.run_id
    }

    actual_profiles = {
        path.name
        for path in (
            workspace / "results"
        ).glob("profile_*.json")
    }

    assert actual_profiles == expected_profiles

    print("\n" + "=" * 60)

    print(
        "PROFILING COMPLETED:",
        completed
    )

    print(
        "Verified profiling results:",
        f"{completed}/{len(args.run_id)}"
    )

    print("Database:", DATABASE)

    print("Database provenance: PASSED")

    print("Profiling result count: PASSED")

    print("Private workspace:", workspace)

    print("Results directory:", workspace / "results")

    print("=" * 60)


if __name__ == "__main__":
    main()