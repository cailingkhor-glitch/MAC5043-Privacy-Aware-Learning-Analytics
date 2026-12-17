"""
MAC5043 Final Case Study
Statistical summary of matched non-private
neural network experiments E04-E06, E24-E25.
"""

import os
import json
import math
from pathlib import Path
from statistics import mean, stdev

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"

RUN_IDS = ["E04", "E05", "E06", "E24", "E25"]
SEEDS = [42, 43, 44, 45, 46]

METRICS = [
    "accuracy",
    "roc_auc",
    "precision",
    "recall",
    "f1",
]

runs = []

# Load and verify all five experiments
for run_id, seed in zip(RUN_IDS, SEEDS):

    path = RESULTS / f"{run_id}_neural_network.json"

    with open(path, "r", encoding="utf-8") as file:
        result = json.load(file)

    assert result["run_id"] == run_id
    assert result["random_seed"] == seed
    assert result["split_seed"] == 42

    assert result["model"] == "Matched Neural Network"
    assert result["privacy"] == "Non-private"
    assert result["database"] == os.getenv("OULAD_DB", "mac5043_oulad_case_study")
    assert result["observation_window"] == "Day 0-60"

    assert result["records"] == 23977
    assert result["training_records"] == 16783
    assert result["validation_records"] == 3597
    assert result["testing_records"] == 3597

    assert result["input_dimensions"] == 136
    assert result["architecture"] == [136, 64, 32, 1]
    assert result["trainable_parameters"] == 10881

    assert result["epochs"] == 30
    assert result["batch_size"] == 256
    assert result["learning_rate"] == 0.001
    assert result["optimizer"] == "Adam"
    assert result["loss_function"] == "BCEWithLogitsLoss"
    assert result["classification_threshold"] == 0.5
    assert result["preprocessing"] == "Fixed hashing and scaling"
    assert result["device"] == "cpu"

    history = result["training_history"]

    assert len(history) == 30
    assert [item["epoch"] for item in history] == list(
        range(1, 31)
    )

    assert all(
        math.isfinite(item["training_loss"])
        for item in history
    )

    assert math.isfinite(result["training_seconds"])
    assert result["training_seconds"] > 0

    for split in ["validation", "test"]:

        for metric in METRICS:

            value = result[split][metric]

            assert math.isfinite(value)
            assert 0 <= value <= 1

        matrix = result[split]["confusion_matrix"]

        assert len(matrix) == 2
        assert all(len(row) == 2 for row in matrix)
        assert all(
            value >= 0
            for row in matrix
            for value in row
        )
        assert sum(map(sum, matrix)) == 3597

    runs.append(result)

    print(f"{run_id}: verification passed")


# Calculate mean and sample standard deviation
def summarise(values):

    return {
        "mean": mean(values),
        "std_dev": stdev(values)
    }


summary = {
    "model": "Matched Neural Network",
    "privacy": "Non-private",
    "experiments": RUN_IDS,
    "model_seeds": SEEDS,
    "split_seed": 42,
    "number_of_runs": len(runs),
    "observation_window": "Day 0-60",
    "records": 23977,
    "training_records": 16783,
    "validation_records": 3597,
    "testing_records": 3597,
    "input_dimensions": 136,
    "architecture": [136, 64, 32, 1],
    "trainable_parameters": 10881,
    "epochs": 30,
    "batch_size": 256,
    "learning_rate": 0.001,
    "optimizer": "Adam",
    "validation": {},
    "test": {}
}


for split in ["validation", "test"]:

    for metric in METRICS:

        values = [
            run[split][metric]
            for run in runs
        ]

        summary[split][metric] = summarise(values)


summary["training_seconds"] = summarise([
    run["training_seconds"]
    for run in runs
])


# Display statistical summary
print("\n" + "=" * 60)
print("MAC5043 MATCHED NEURAL NETWORK EXPERIMENT SUMMARY")
print("=" * 60)

print("Experiments: E04, E05, E06, E24, E25")
print("Model seeds: 42, 43, 44, 45, 46")
print("Fixed split seed: 42")
print("Number of runs: 5")

print("Architecture: 136 -> 64 -> 32 -> 1")
print("Trainable parameters: 10,881")
print("Privacy: Non-private")


for split in ["validation", "test"]:

    print(f"\n{split.upper()} RESULTS")
    print("-" * 60)

    print(
        f"{'Metric':<18}"
        f"{'Mean':>14}"
        f"{'Std Dev':>15}"
    )

    for metric in METRICS:

        stats = summary[split][metric]

        print(
            f"{metric:<18}"
            f"{stats['mean']:>14.6f}"
            f"{stats['std_dev']:>15.6f}"
        )


print("\nTRAINING TIME")
print("-" * 60)

print(
    f"Mean: "
    f"{summary['training_seconds']['mean']:.6f} seconds"
)

print(
    f"Std Dev: "
    f"{summary['training_seconds']['std_dev']:.6f} seconds"
)


# Save statistical summary
output = RESULTS / "neural_network_summary_5_runs.json"

with open(output, "w", encoding="utf-8") as file:

    json.dump(summary, file, indent=2)


print("\n" + "=" * 60)
print("All five experiments verified successfully.")
print("Matched neural network summary completed.")
print(f"Results saved to: {output}")
print("=" * 60)