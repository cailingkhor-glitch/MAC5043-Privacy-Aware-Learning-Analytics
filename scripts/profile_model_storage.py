"""
MAC5043 supplementary model storage measurement.

Measures representative model payload storage and
in-memory serialised model size across seven configurations.

Original training scripts and experimental results
are preserved.

No trained model weights are written to disk.
"""

import argparse
import getpass
import hashlib
import io
import json
import os
import pickle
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


def record_storage(model, run_id, family):

    if family == "random_forest":

        classifier = model.named_steps["classifier"]

        trees = classifier.estimators_

        tree_nodes = sum(
            tree.tree_.node_count
            for tree in trees
        )

        payload_bytes = 0

        for tree in trees:

            state = tree.tree_.__getstate__()

            payload_bytes += state["nodes"].nbytes

            payload_bytes += state["values"].nbytes

        # Serialise the fitted pipeline in memory.
        # Includes the fitted preprocessing pipeline.
        # The serialised model is never saved to disk.

        model_bytes = len(
            pickle.dumps(
                model,
                protocol=pickle.HIGHEST_PROTOCOL
            )
        )

        payload_type = "Tree node and value arrays"

        serialization_format = (
            "Python pickle fitted pipeline"
        )

        parameter_count = None

        tree_count = len(trees)

    else:

        import torch

        # Remove the Opacus wrapper for storage
        # measurement of the underlying model.

        base_model = model

        if family == "dp_sgd":

            if hasattr(model, "_module"):

                base_model = model._module

        parameter_count = sum(
            parameter.numel()
            for parameter in base_model.parameters()
        )

        payload_bytes = sum(
            parameter.numel()
            * parameter.element_size()
            for parameter in base_model.parameters()
        )

        assert parameter_count == 10881

        assert payload_bytes == 43524

        # Serialise only the model state dictionary
        # into an in-memory byte buffer.

        with io.BytesIO() as buffer:

            torch.save(
                base_model.state_dict(),
                buffer
            )

            model_bytes = buffer.getbuffer().nbytes

        payload_type = "Model parameter tensors"

        serialization_format = (
            "PyTorch model state_dict"
        )

        tree_count = None
        tree_nodes = None

    assert payload_bytes > 0

    assert model_bytes > 0

    overhead_bytes = (
        model_bytes - payload_bytes
    )

    report = {
        "run_id": run_id,
        "model_family": family,
        "payload_type": payload_type,
        "parameter_count": parameter_count,
        "tree_count": tree_count,
        "tree_nodes": tree_nodes,
        "payload_storage_bytes": int(
            payload_bytes
        ),
        "serialized_model_bytes": int(
            model_bytes
        ),
        "serialized_model_kib": (
            model_bytes / 1024
        ),
        "serialized_model_mib": (
            model_bytes / (1024 ** 2)
        ),
        "additional_serialized_bytes": int(
            overhead_bytes
        ),
        "serialization_format": (
            serialization_format
        ),
        "optimizer_state_included": False,
        "model_weights_saved_to_disk": False,
        "measurement_type": (
            "Supplementary representative retraining"
        ),
    }

    output = (
        ROOT / "results"
        / f"profile_storage_{run_id}.json"
    )

    with output.open(
        "x",
        encoding="utf-8"
    ) as file:

        json.dump(
            report,
            file,
            indent=2
        )

    print("\nMODEL STORAGE MEASUREMENT")
    print("-" * 60)

    print("Run ID:", run_id)
    print("Model family:", family)

    print(
        "Payload storage:",
        payload_bytes,
        "bytes"
    )

    print(
        "Serialised model size:",
        model_bytes,
        "bytes"
    )

    print(
        "Serialised model size:",
        f"{model_bytes / 1024:.4f}",
        "KiB"
    )

    print(
        "Additional serialised bytes:",
        overhead_bytes
    )

    print("Model weights saved to disk: NO")
    print("Storage measurement: PASSED")


def instrument_script(source, run_id, family):

    lines = source.splitlines(keepends=True)

    matches = [
        index
        for index, line in enumerate(lines)
        if line.strip().startswith(
            "validation_metrics = evaluate("
        )
    ]

    assert len(matches) == 1, (
        f"Expected one instrumentation point "
        f"for {run_id}, found {len(matches)}"
    )

    index = matches[0]

    anchor = lines[index]

    indentation = anchor[
        :len(anchor) - len(anchor.lstrip())
    ]

    if family == "fedavg":

        model_variable = "global_model"

    else:

        model_variable = "model"

    injection = (
        f"{indentation}"
        f"from _storage_probe import record_storage\n"
        f"{indentation}"
        f"record_storage("
        f"{model_variable}, "
        f"'{run_id}', "
        f"'{family}')\n\n"
    )

    lines.insert(index, injection)

    modified = "".join(lines)

    compile(
        modified,
        f"<storage-probe-{run_id}>",
        "exec"
    )

    return modified


def main():

    parser = argparse.ArgumentParser(
        description=(
            "Isolated representative model "
            "storage measurement"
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

    assert len(run_ids) == len(set(run_ids))

    print("=" * 60)
    print("MAC5043 MODEL STORAGE PROFILING")
    print("=" * 60)

    print("Database:", DATABASE)
    print("Database name validation: PASSED")
    print("Planned runs:", len(run_ids))

    prepared = {}

    for run_id in run_ids:

        family = JOBS[run_id]

        source_path = (
            ROOT / "src"
            / f"train_{family}.py"
        )

        config_path = (
            ROOT / "configs"
            / f"{run_id}.json"
        )

        assert source_path.is_file()
        assert config_path.is_file()

        config = json.loads(
            config_path.read_text(
                encoding="utf-8-sig"
            )
        )

        assert config["run_id"] == run_id

        source = source_path.read_text(
            encoding="utf-8-sig"
        )

        prepared[run_id] = instrument_script(
            source,
            run_id,
            family
        )

        print(
            run_id,
            family,
            "- instrumentation verified"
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
            prefix="model_storage_",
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

    # Copy this script into the private source
    # directory as an importable measurement helper.

    shutil.copy2(
        Path(__file__).resolve(),
        workspace / "src"
        / "_storage_probe.py"
    )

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

    completed = 0

    try:

        for run_id in run_ids:

            family = JOBS[run_id]

            private_script = (
                workspace / "src"
                / f"train_{family}.py"
            )

            # Modify only the private copy.

            private_script.write_text(
                prepared[run_id],
                encoding="utf-8"
            )

            print("\n" + "=" * 60)

            print(
                f"[{completed + 1}/{len(run_ids)}] "
                f"{run_id} - {family}"
            )

            subprocess.run(
                [
                    sys.executable,
                    "-u",
                    str(private_script),
                    "--run-id",
                    run_id,
                ],
                cwd=workspace,
                env=env,
                check=True
            )

            profile_path = (
                workspace / "results"
                / f"profile_storage_{run_id}.json"
            )

            result_path = (
                workspace / "results"
                / f"{run_id}_{family}.json"
            )

            assert profile_path.is_file()

            assert result_path.is_file()

            profile = json.loads(
                profile_path.read_text(
                    encoding="utf-8"
                )
            )

            result = json.loads(
                result_path.read_text(
                    encoding="utf-8"
                )
            )

            assert profile["run_id"] == run_id

            assert (
                profile["model_family"] == family
            )

            assert (
                result["database"] == DATABASE
            )

            assert (
                profile["model_weights_saved_to_disk"]
                is False
            )

            assert (
                profile["serialized_model_bytes"] > 0
            )

            if family == "dp_sgd":

                assert result[
                    "privacy_budget_passed"
                ] is True

                assert (
                    result["achieved_epsilon"]
                    <= result["target_epsilon"] + 1e-8
                )

            completed += 1

            print("Storage result verification: PASSED")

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
        "STORAGE PROFILING COMPLETED:",
        f"{completed}/{len(run_ids)}"
    )

    print("Private workspace:", workspace)
    print("Original results preserved: YES")
    print("=" * 60)


if __name__ == "__main__":
    main()
