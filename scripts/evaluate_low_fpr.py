"""
MAC5043 supplementary membership inference evaluation.

Evaluates TPR at 1% and 0.1% FPR using the
existing experimental configurations.

Original source files, configurations and
experimental results are preserved.

Supplementary experiments run in an isolated
private workspace.
"""

import argparse
import getpass
import hashlib
import json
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
    "E02": "random_forest",
    "E03": "random_forest",
    "E04": "neural_network",
    "E05": "neural_network",
    "E06": "neural_network",
    "E07": "dp_sgd",
    "E08": "dp_sgd",
    "E09": "dp_sgd",
    "E10": "dp_sgd",
    "E11": "dp_sgd",
    "E12": "dp_sgd",
    "E13": "dp_sgd",
    "E14": "dp_sgd",
    "E15": "dp_sgd",
    "E16": "dp_sgd",
    "E17": "dp_sgd",
    "E18": "dp_sgd",
    "E19": "fedavg",
    "E20": "fedavg",
    "E21": "fedavg",
    "E22": "random_forest",
    "E23": "random_forest",
    "E24": "neural_network",
    "E25": "neural_network",
    "E26": "dp_sgd",
    "E27": "dp_sgd",
    "E28": "dp_sgd",
    "E29": "dp_sgd",
    "E30": "dp_sgd",
    "E31": "dp_sgd",
    "E32": "dp_sgd",
    "E33": "dp_sgd",
    "E34": "fedavg",
    "E35": "fedavg",
}


def file_sha256(path):

    with path.open("rb") as file:

        return hashlib.file_digest(
            file,
            "sha256"
        ).hexdigest()


def snapshot_original_files():

    snapshot = {}

    for directory in ("src", "configs", "results"):

        for path in (ROOT / directory).rglob("*"):

            if not path.is_file():
                continue

            if "__pycache__" in path.parts:
                continue

            if path.suffix == ".pyc":
                continue

            snapshot[
                str(path.relative_to(ROOT))
            ] = file_sha256(path)

    return snapshot


def verify_result(path, run_id):

    result = json.loads(
        path.read_text(encoding="utf-8")
    )

    assert result["run_id"] == run_id

    assert result["database"] == DATABASE

    mia = result["membership_inference"]

    assert mia["member_records"] == 3597

    assert mia["non_member_records"] == 3597

    assert mia["total_attack_records"] == 7194

    assert mia["attack_seed"] == 42

    auc = float(
        mia["attack_roc_auc"]
    )

    tpr_1pct = float(
        mia["tpr_at_fpr_1pct"]
    )

    tpr_0_1pct = float(
        mia["tpr_at_fpr_0_1pct"]
    )

    assert 0 <= auc <= 1

    assert 0 <= tpr_1pct <= 1

    assert 0 <= tpr_0_1pct <= tpr_1pct

    if JOBS[run_id] == "dp_sgd":

        assert result["privacy_budget_passed"] is True

        assert (
            result["achieved_epsilon"]
            <= result["target_epsilon"] + 1e-8
        )

    print(
        f"{run_id}: "
        f"AUC={auc:.6f}, "
        f"TPR@1%={tpr_1pct:.6f}, "
        f"TPR@0.1%={tpr_0_1pct:.6f}"
    )

    print("Result verification: PASSED")


def main():

    parser = argparse.ArgumentParser(
        description=(
            "Isolated supplementary low-FPR "
            "membership inference evaluation"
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

    run_ids = args.run_id

    if len(set(run_ids)) != len(run_ids):

        raise ValueError(
            "Duplicate experiment IDs are not allowed."
        )

    supplementary_module = (
        ROOT / "src"
        / "membership_inference_low_fpr.py"
    )

    assert supplementary_module.is_file()

    print("=" * 60)
    print("MAC5043 SUPPLEMENTARY LOW-FPR EVALUATION")
    print("=" * 60)

    print("Database:", DATABASE)
    print("Database name validation: PASSED")
    print("Planned runs:", len(run_ids))

    for run_id in run_ids:

        config = (
            ROOT / "configs"
            / f"{run_id}.json"
        )

        script = (
            ROOT / "src"
            / f"evaluate_mia_{JOBS[run_id]}.py"
        )

        assert config.is_file()
        assert script.is_file()

        config_data = json.loads(
            config.read_text(
                encoding="utf-8-sig"
            )
        )

        assert config_data["run_id"] == run_id

        print(run_id, JOBS[run_id])

    compile(
        supplementary_module.read_text(
            encoding="utf-8-sig"
        ),
        str(supplementary_module),
        "exec"
    )

    if args.dry_run:

        print(
            "DRY RUN PASSED:",
            len(run_ids),
            "configurations"
        )

        return

    original_snapshot = snapshot_original_files()

    private_root = (
        Path.home()
        / "MAC5043_Private_Evidence"
    )

    private_root.mkdir(exist_ok=True)

    workspace = Path(
        tempfile.mkdtemp(
            prefix="mia_low_fpr_",
            dir=private_root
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

    # Replace the shared module only inside
    # the isolated private workspace.

    shutil.copy2(
        supplementary_module,
        workspace / "src"
        / "membership_inference.py"
    )

    assert file_sha256(
        workspace / "src"
        / "membership_inference.py"
    ) == file_sha256(
        supplementary_module
    )

    print("Private supplementary module: VERIFIED")

    env = os.environ.copy()

    env.update({
        "OULAD_DB": DATABASE,
        "PGSSLMODE": "require",
        "PGGSSENCMODE": "disable",
        "PGPASSWORD": (
            os.environ.get("PGPASSWORD")
            or getpass.getpass("PostgreSQL password: ")
        )
    })

    print("PostgreSQL SSL mode:", env["PGSSLMODE"])

    print(
        "PostgreSQL GSS encryption mode:",
        env["PGGSSENCMODE"]
    )

    completed = 0

    try:

        for run_id in run_ids:

            family = JOBS[run_id]

            script = (
                workspace / "src"
                / f"evaluate_mia_{family}.py"
            )

            result_path = (
                workspace / "results"
                / f"{run_id}_mia_{family}.json"
            )

            assert not result_path.exists()

            print("\n" + "=" * 60)

            print(
                f"[{completed + 1}/{len(run_ids)}] "
                f"{run_id} - {family}"
            )

            subprocess.run(
                [
                    sys.executable,
                    "-u",
                    str(script),
                    "--run-id",
                    run_id
                ],
                cwd=workspace,
                env=env,
                check=True,
            )

            assert result_path.is_file()

            verify_result(
                result_path,
                run_id
            )

            completed += 1

    finally:

        env.pop("PGPASSWORD", None)

        assert (
            snapshot_original_files()
            == original_snapshot
        ), "Original repository files changed."

        print("Original repository files: UNCHANGED")

    assert completed == len(run_ids)

    print("\n" + "=" * 60)

    print(
        "SUPPLEMENTARY EVALUATION COMPLETED:",
        f"{completed}/{len(run_ids)}"
    )

    print("Private workspace:", workspace)
    print("Original results preserved: YES")
    print("=" * 60)


if __name__ == "__main__":
    main()
