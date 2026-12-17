# MAC5043 Final Case Study
# Random Forest experimental summary
# Experiments E01-E03, E22-E23

import os
import json
from pathlib import Path
from statistics import mean, stdev

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"

run_ids = ["E01", "E02", "E03", "E22", "E23"]
expected_seeds = [42, 43, 44, 45, 46]

runs = []

# Load and verify experimental results
for run_id, seed in zip(run_ids, expected_seeds):
    path = RESULTS / f"{run_id}_random_forest.json"

    with open(path, encoding="utf-8") as file:
        result = json.load(file)

    assert result["run_id"] == run_id
    assert result["random_seed"] == seed
    assert result["split_seed"] == 42
    assert result["records"] == 23977
    assert result["training_records"] == 16783
    assert result["validation_records"] == 3597
    assert result["testing_records"] == 3597
    assert result["n_estimators"] == 200
    assert result["class_weight"] == "balanced"
    assert result["database"] == os.getenv("OULAD_DB", "mac5043_oulad_case_study")
    assert result["privacy"] == "Non-private"

    runs.append(result)

    print(f"{run_id}: verification passed")

assert all(
    run["features"] == runs[0]["features"]
    for run in runs
)

metrics = [
    "accuracy",
    "roc_auc",
    "precision",
    "recall",
    "f1",
]

summary = {
    "model": "Random Forest (non-private)",
    "dataset": "OULAD",
    "observation_window": "Day 0-60",
    "number_of_runs": len(runs),
    "run_ids": run_ids,
    "random_seeds": expected_seeds,
    "split_seed": 42,
    "records": 23977,
    "training_records": 16783,
    "validation_records": 3597,
    "testing_records": 3597,
    "standard_deviation_type": "Sample",
    "validation": {},
    "test": {},
}

print("\n" + "=" * 60)
print("MAC5043 RANDOM FOREST EXPERIMENT SUMMARY")
print("=" * 60)

print("Experiments: E01, E02, E03, E22, E23")
print("Model seeds: 42, 43, 44, 45, 46")
print("Fixed split seed: 42")
print("Number of runs: 5")

# Calculate validation and test statistics
for split in ["validation", "test"]:

    print(f"\n{split.upper()} RESULTS")
    print("-" * 60)

    print(f"{'Metric':<15}{'Mean':>15}{'Std Dev':>15}")

    for metric in metrics:
        values = [
            run[split][metric]
            for run in runs
        ]

        average = mean(values)
        deviation = stdev(values)

        summary[split][metric] = {
            "values": values,
            "mean": average,
            "std": deviation,
        }

        print(
            f"{metric:<15}"
            f"{average:>15.6f}"
            f"{deviation:>15.6f}"
        )

# Calculate training time statistics
times = [
    run["training_seconds"]
    for run in runs
]

summary["training_seconds"] = {
    "values": times,
    "mean": mean(times),
    "std": stdev(times),
}

print("\nTRAINING TIME")
print("-" * 60)

print(f"Mean: {mean(times):.6f} seconds")
print(f"Std Dev: {stdev(times):.6f} seconds")

# Save aggregate results
output = RESULTS / "random_forest_summary_5_runs.json"

with open(output, "w", encoding="utf-8") as file:
    json.dump(summary, file, indent=2)

print("\n" + "=" * 60)
print("All five experiments verified successfully.")
print("Random Forest summary completed.")
print(f"Results saved to: {output}")
print("=" * 60)