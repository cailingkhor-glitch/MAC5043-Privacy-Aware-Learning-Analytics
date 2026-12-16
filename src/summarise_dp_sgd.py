"""
MAC5043 Final Case Study
Phase 5: DP-SGD experiment verification and statistical summary.
"""

import json
import math
from pathlib import Path
from statistics import mean, stdev

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"

GROUPS = {
    1: ["E07", "E08", "E09", "E26", "E27"],
    3: ["E10", "E11", "E12", "E28", "E29"],
    5: ["E13", "E14", "E15", "E30", "E31"],
    10: ["E16", "E17", "E18", "E32", "E33"],
}

METRICS = [
    "accuracy",
    "roc_auc",
    "precision",
    "recall",
    "f1",
]


def statistics(values):
    return {
        "mean": mean(values),
        "std_dev": stdev(values),
    }


def verify_result(result, run_id, epsilon, seed):
    assert result["run_id"] == run_id
    assert result["model"] == "DP-SGD"
    assert result["target_epsilon"] == epsilon
    assert 0 < result["achieved_epsilon"] <= epsilon
    assert result["privacy_budget_passed"] is True
    assert result["delta"] == 1e-6
    assert result["privacy_unit"] == "Student"
    assert result["privacy_accountant"] == "RDP"
    assert result["random_seed"] == seed
    assert result["split_seed"] == 42
    assert result["records"] == 23977
    assert result["training_records"] == 16783
    assert result["validation_records"] == 3597
    assert result["testing_records"] == 3597
    assert result["input_dimensions"] == 136
    assert result["architecture"] == [136, 64, 32, 1]
    assert result["trainable_parameters"] == 10881
    assert result["epochs"] == 30
    assert result["batch_size"] == 256
    assert result["max_grad_norm"] == 1.0
    assert result["poisson_sampling"] is True

    for split in ["validation", "test"]:
        for metric in METRICS:
            value = result[split][metric]
            assert math.isfinite(value)
            assert 0 <= value <= 1

        matrix = result[split]["confusion_matrix"]
        assert sum(sum(row) for row in matrix) == 3597

    print(f"{run_id}: verification PASSED")


def main():
    summary = {
        "model": "DP-SGD",
        "number_of_runs": 20,
        "model_seeds": [42, 43, 44, 45, 46],
        "split_seed": 42,
        "delta": 1e-6,
        "privacy_unit": "Student",
        "privacy_scope": "Fixed training partition only",
        "architecture": [136, 64, 32, 1],
        "groups": [],
    }

    print("=" * 65)
    print("MAC5043 DP-SGD EXPERIMENT VERIFICATION")
    print("=" * 65)

    for epsilon, run_ids in GROUPS.items():
        runs = []

        for run_id, seed in zip(run_ids, [42, 43, 44, 45, 46]):
            path = RESULTS / f"{run_id}_dp_sgd.json"

            result = json.loads(
                path.read_text(encoding="utf-8-sig")
            )

            verify_result(result, run_id, epsilon, seed)
            runs.append(result)

        group = {
            "target_epsilon": epsilon,
            "run_ids": run_ids,
            "number_of_runs": len(runs),
            "achieved_epsilon": statistics(
                [r["achieved_epsilon"] for r in runs]
            ),
            "noise_multiplier": statistics(
                [r["noise_multiplier"] for r in runs]
            ),
            "training_seconds": statistics(
                [r["training_seconds"] for r in runs]
            ),
            "validation": {},
            "test": {},
        }

        for split in ["validation", "test"]:
            for metric in METRICS:
                group[split][metric] = statistics(
                    [r[split][metric] for r in runs]
                )

        summary["groups"].append(group)

    print("\n" + "=" * 65)
    print("MAC5043 DP-SGD STATISTICAL SUMMARY")
    print("=" * 65)
    print("Experiments: E07-E18, E26-E33")
    print("Total runs: 20")
    print("Model seeds: 42, 43, 44, 45, 46")
    print("Fixed split seed: 42")
    print("Privacy unit: Student")
    print("Delta: 1e-6")

    for group in summary["groups"]:
        print("\n" + "=" * 65)
        print(f"TARGET EPSILON: {group['target_epsilon']}")
        print("=" * 65)
        print("Experiments:", ", ".join(group["run_ids"]))
        print(
            "Achieved epsilon:",
            f"{group['achieved_epsilon']['mean']:.6f}"
        )
        print(
            "Noise multiplier:",
            f"{group['noise_multiplier']['mean']:.6f}"
        )
        print("Privacy budget verification: PASSED")

        for split in ["validation", "test"]:
            print(f"\n{split.upper()} RESULTS")
            print("-" * 50)
            print(f"{'Metric':<18}{'Mean':>14}{'Std Dev':>14}")

            for metric in METRICS:
                values = group[split][metric]

                print(
                    f"{metric:<18}"
                    f"{values['mean']:>14.6f}"
                    f"{values['std_dev']:>14.6f}"
                )

        print("\nTRAINING TIME")
        print(
            f"Mean: {group['training_seconds']['mean']:.6f} seconds"
        )
        print(
            f"Std Dev: {group['training_seconds']['std_dev']:.6f} seconds"
        )

    output = RESULTS / "dp_sgd_summary_20_runs.json"

    output.write_text(
        json.dumps(summary, indent=2) + "\n",
        encoding="utf-8"
    )

    print("\n" + "=" * 65)
    print("All 20 experiments verified successfully.")
    print("DP-SGD statistical summary completed.")
    print("Results saved to:", output)
    print("=" * 65)


if __name__ == "__main__":
    main()
