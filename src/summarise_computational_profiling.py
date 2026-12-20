"""
MAC5043 supplementary computational profiling summary.

Generate Tables 10 and 11 from existing profiling evidence.
No model training or database modification is performed.
"""

import argparse
import csv
import json
import math

from pathlib import Path


MEMORY_RUNS = {
    "E01": "random_forest",
    "E04": "neural_network",
    "E07": "dp_sgd",
    "E10": "dp_sgd",
    "E13": "dp_sgd",
    "E16": "dp_sgd",
    "E19": "fedavg",
}

SCALABILITY_RUNS = {
    "SC01": 2,
    "SC02": 5,
    "SC03": 10,
}

METRICS = [
    "accuracy",
    "roc_auc",
    "precision",
    "recall",
    "f1",
]

TIMING_FIELDS = [
    "training_seconds",
    "process_peak_mib",
    "pipeline_seconds",
]


def load_json(path):
    assert path.is_file(), f"Missing file: {path.name}"

    return json.loads(
        path.read_text(encoding="utf-8-sig")
    )


def validate_profile(profile, run_id, database):

    assert profile["run_id"] == run_id

    assert profile["database"] == database

    assert profile["memory_unit"] == "MiB"

    for field in TIMING_FIELDS:

        value = float(profile[field])

        assert math.isfinite(value)

        assert value > 0, (run_id, field)


def write_csv(path, rows, fields):

    with path.open(
        "x",
        encoding="utf-8",
        newline=""
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fields
        )

        writer.writeheader()
        writer.writerows(rows)


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--results-dir",
        required=True,
        type=Path
    )

    parser.add_argument(
        "--output-dir",
        required=True,
        type=Path
    )

    parser.add_argument(
        "--database",
        required=True
    )

    args = parser.parse_args()

    results = args.results_dir.resolve()

    output = args.output_dir.resolve()

    expected_ids = (
        set(MEMORY_RUNS)
        | set(SCALABILITY_RUNS)
    )

    actual_ids = {
        path.stem.removeprefix("profile_")
        for path in results.glob("profile_*.json")
    }

    assert actual_ids == expected_ids, (
        "Unexpected profiling coverage"
    )

    memory_rows = []
    scalability_rows = []

    for run_id, family in MEMORY_RUNS.items():

        profile = load_json(
            results / f"profile_{run_id}.json"
        )

        validate_profile(
            profile,
            run_id,
            args.database
        )

        assert profile["model_family"] == family

        memory_rows.append({
            "run_id": run_id,
            "model_family": family,
            **{
                field: profile[field]
                for field in TIMING_FIELDS
            },
        })

        print(f"{run_id}: Peak memory verification PASSED")

    for run_id, clients in SCALABILITY_RUNS.items():

        profile = load_json(
            results / f"profile_{run_id}.json"
        )

        result = load_json(
            results / f"{run_id}_fedavg.json"
        )

        validate_profile(
            profile,
            run_id,
            args.database
        )

        assert result["database"] == args.database

        assert result["run_id"] == run_id

        assert profile["model_family"] == "fedavg"

        assert profile["clients"] == clients

        assert result["clients"] == clients

        architecture = result["architecture"]

        assert architecture == [136, 64, 32, 1]

        rounds = int(result["rounds"])

        assert rounds == 10

        # Number of weights and biases in the
        # fully connected neural network.

        parameter_count = sum(
            inputs * outputs + outputs
            for inputs, outputs in zip(
                architecture[:-1],
                architecture[1:]
            )
        )

        assert parameter_count == 10881

        # Each float32 parameter uses four bytes.

        parameter_bytes = parameter_count * 4

        assert parameter_bytes == 43524

        # One full download and upload per client
        # per communication round.

        communication_mib = (
            parameter_bytes
            * clients
            * rounds
            * 2
            / (1024 ** 2)
        )

        test_metrics = {}

        for metric in METRICS:

            value = float(profile["test"][metric])

            assert math.isfinite(value)

            assert 0 <= value <= 1

            assert math.isclose(
                value,
                float(result["test"][metric]),
                rel_tol=0,
                abs_tol=1e-12
            )

            test_metrics[f"test_{metric}"] = value

        scalability_rows.append({
            "run_id": run_id,
            "clients": clients,
            **{
                field: profile[field]
                for field in TIMING_FIELDS
            },
            **test_metrics,
            "estimated_communication_mib":
                communication_mib,
        })

        print(
            f"{run_id}: Scalability verification PASSED"
        )

    assert len(memory_rows) == 7

    assert len(scalability_rows) == 3

    table_dir = output / "tables_35_runs"

    table_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    memory_path = (
        table_dir / "10_peak_memory_comparison.csv"
    )

    scalability_path = (
        table_dir / "11_fedavg_scalability.csv"
    )

    assert not memory_path.exists()

    assert not scalability_path.exists()

    write_csv(
        memory_path,
        memory_rows,
        [
            "run_id",
            "model_family",
            *TIMING_FIELDS,
        ]
    )

    write_csv(
        scalability_path,
        scalability_rows,
        [
            "run_id",
            "clients",
            *TIMING_FIELDS,
            *[
                f"test_{metric}"
                for metric in METRICS
            ],
            "estimated_communication_mib",
        ]
    )

    for path, expected_count in [
        (memory_path, 7),
        (scalability_path, 3),
    ]:

        with path.open(
            encoding="utf-8",
            newline=""
        ) as file:

            rows = list(csv.DictReader(file))

        assert len(rows) == expected_count

        print(f"Created: {path}")

    print("=" * 60)
    print("Peak memory configurations: 7/7 PASSED")
    print("Scalability configurations: 3/3 PASSED")
    print("Database provenance: PASSED")
    print("Research tables generated: 2/2")
    print("Original profiling files modified: NO")
    print("FINAL COMPUTATIONAL SUMMARY: PASSED")
    print("=" * 60)


if __name__ == "__main__":
    main()