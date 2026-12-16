
"""
MAC5043 Final Case Study
Phase 6: FedAvg experiment verification
and statistical summary.
"""

import json
import math
from pathlib import Path
from statistics import mean, stdev


ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"

RUN_IDS = ["E19", "E20", "E21", "E34", "E35"]
SEEDS = [42, 43, 44, 45, 46]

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


def verify_result(result, run_id, seed):

    assert result["run_id"] == run_id
    assert result["model"] == "FedAvg"

    assert result["privacy"] == "No formal DP"
    assert result["formal_dp_guarantee"] is False
    assert result["deployment"] == "Local simulation"
    assert result["aggregation"] == "Sample-weighted FedAvg"

    assert result["random_seed"] == seed
    assert result["split_seed"] == 42
    assert result["partition_seed"] == 42

    assert result["records"] == 23977
    assert result["training_records"] == 16783
    assert result["validation_records"] == 3597
    assert result["testing_records"] == 3597

    assert result["input_dimensions"] == 136
    assert result["architecture"] == [136, 64, 32, 1]
    assert result["trainable_parameters"] == 10881

    assert result["clients"] == 5
    assert result["rounds"] == 10
    assert result["local_epochs"] == 3
    assert result["client_participation"] == 1.0

    assert result["optimizer"] == "Adam"
    assert result["optimizer_reset_each_round"] is True
    assert result["batch_size"] == 256
    assert result["learning_rate"] == 0.001
    assert result["classification_threshold"] == 0.5
    assert result["device"] == "cpu"

    assert result["training_seconds"] > 0
    assert math.isfinite(result["training_seconds"])

    distribution = result["client_distribution"]

    assert len(distribution) == 5

    expected_sizes = [
        3357, 3357, 3357, 3356, 3356
    ]

    assert [
        client["records"]
        for client in distribution
    ] == expected_sizes

    assert sum(
        client["records"]
        for client in distribution
    ) == 16783

    assert sum(
        client["at_risk"]
        for client in distribution
    ) == 6806

    assert sum(
        client["not_at_risk"]
        for client in distribution
    ) == 9977

    for client_id, client in enumerate(
        distribution, start=1
    ):

        assert client["client_id"] == client_id

        assert (
            client["at_risk"]
            + client["not_at_risk"]
        ) == client["records"]

        assert math.isclose(
            client["at_risk_rate"],
            client["at_risk"] / client["records"]
        )

    history = result["training_history"]

    assert len(history) == 10

    for round_id, entry in enumerate(
        history, start=1
    ):

        assert entry["round"] == round_id
        assert entry["participating_clients"] == 5
        assert entry["training_records"] == 16783

        loss = entry["weighted_local_training_loss"]

        assert math.isfinite(loss)
        assert loss >= 0

    for split in ["validation", "test"]:

        for metric in METRICS:

            value = result[split][metric]

            assert math.isfinite(value)
            assert 0 <= value <= 1

        matrix = result[split]["confusion_matrix"]

        assert len(matrix) == 2
        assert all(len(row) == 2 for row in matrix)

        assert sum(
            sum(row) for row in matrix
        ) == 3597

        tn, fp = matrix[0]
        fn, tp = matrix[1]

        assert all(
            isinstance(value, int) and value >= 0
            for value in [tn, fp, fn, tp]
        )

        assert tn + fp == 2138
        assert fn + tp == 1459

        accuracy = (tn + tp) / 3597

        precision = (
            tp / (tp + fp)
            if tp + fp else 0.0
        )

        recall = (
            tp / (tp + fn)
            if tp + fn else 0.0
        )

        f1 = (
            2 * precision * recall / (precision + recall)
            if precision + recall else 0.0
        )

        expected_metrics = {
            "accuracy": accuracy,
            "precision": precision,
            "recall": recall,
            "f1": f1,
        }

        for metric, expected in expected_metrics.items():

            assert math.isclose(
                result[split][metric],
                expected,
                rel_tol=1e-6,
                abs_tol=1e-6
            )

    print(f"{run_id}: verification PASSED")


def main():

    print("=" * 65)
    print("MAC5043 FEDAVG EXPERIMENT VERIFICATION")
    print("=" * 65)

    runs = []

    for run_id, seed in zip(RUN_IDS, SEEDS):

        path = RESULTS / f"{run_id}_fedavg.json"

        result = json.loads(
            path.read_text(encoding="utf-8-sig")
        )

        verify_result(result, run_id, seed)

        runs.append(result)

    reference_distribution = runs[0]["client_distribution"]

    assert all(
        result["client_distribution"] == reference_distribution
        for result in runs
    )

    print("\nCross-experiment verification")
    print("-" * 65)
    print("Consistent client distributions: PASSED")
    print("Consistent dataset sizes: PASSED")
    print("Consistent model architecture: PASSED")
    print("Consistent experimental settings: PASSED")
    print("Confusion matrix consistency: PASSED")
    print("Communication round checks: PASSED")

    summary = {
        "model": "FedAvg",
        "run_ids": RUN_IDS,
        "number_of_runs": len(runs),
        "model_seeds": SEEDS,
        "split_seed": 42,
        "partition_seed": 42,
        "architecture": [136, 64, 32, 1],
        "clients": 5,
        "rounds": 10,
        "local_epochs": 3,
        "client_participation": 1.0,
        "aggregation": "Sample-weighted FedAvg",
        "deployment": "Local simulation",
        "privacy": "No formal DP",
        "formal_dp_guarantee": False,
        "secure_aggregation": False,
        "partition_strategy": "Random balanced IID approximation",
        "client_distribution": reference_distribution,
        "training_seconds": statistics(
            [r["training_seconds"] for r in runs]
        ),
        "initial_training_loss": statistics([
            r["training_history"][0][
                "weighted_local_training_loss"
            ]
            for r in runs
        ]),
        "final_training_loss": statistics([
            r["training_history"][-1][
                "weighted_local_training_loss"
            ]
            for r in runs
        ]),
        "validation": {},
        "test": {},
        "round_history": [],
    }

    for split in ["validation", "test"]:

        for metric in METRICS:

            summary[split][metric] = statistics(
                [r[split][metric] for r in runs]
            )

    for round_index in range(10):

        losses = [
            r["training_history"][round_index][
                "weighted_local_training_loss"
            ]
            for r in runs
        ]

        summary["round_history"].append({
            "round": round_index + 1,
            "weighted_local_training_loss": statistics(
                losses
            ),
        })

    print("\n" + "=" * 65)
    print("MAC5043 FEDAVG STATISTICAL SUMMARY")
    print("=" * 65)

    print("Experiments: E19-E21, E34-E35")
    print("Total runs: 5")
    print("Model seeds: 42, 43, 44, 45, 46")
    print("Fixed split seed: 42")
    print("Fixed partition seed: 42")
    print("Clients: 5")
    print("Communication rounds: 10")
    print("Local epochs: 3")
    print("Client participation: 100%")
    print("Privacy: No formal DP")

    for split in ["validation", "test"]:

        print(f"\n{split.upper()} RESULTS")
        print("-" * 50)
        print(f"{'Metric':<18}{'Mean':>14}{'Std Dev':>14}")

        for metric in METRICS:

            values = summary[split][metric]

            print(
                f"{metric:<18}"
                f"{values['mean']:>14.6f}"
                f"{values['std_dev']:>14.6f}"
            )

    print("\nTRAINING TIME")

    print(
        f"Mean: "
        f"{summary['training_seconds']['mean']:.6f} seconds"
    )

    print(
        f"Std Dev: "
        f"{summary['training_seconds']['std_dev']:.6f} seconds"
    )

    print("\nTRAINING LOSS")

    print(
        f"Initial mean loss: "
        f"{summary['initial_training_loss']['mean']:.6f}"
    )

    print(
        f"Final mean loss: "
        f"{summary['final_training_loss']['mean']:.6f}"
    )

    print(
        f"Final loss Std Dev: "
        f"{summary['final_training_loss']['std_dev']:.6f}"
    )

    print("\nCOMMUNICATION ROUND SUMMARY")
    print("-" * 50)
    print(f"{'Round':<18}{'Mean Loss':>14}{'Std Dev':>14}")

    for entry in summary["round_history"]:

        values = entry["weighted_local_training_loss"]

        print(
            f"{entry['round']:<18}"
            f"{values['mean']:>14.6f}"
            f"{values['std_dev']:>14.6f}"
        )

    output = RESULTS / "fedavg_summary_5_runs.json"

    output.write_text(
        json.dumps(
            summary,
            indent=2,
            allow_nan=False
        ) + "\n",
        encoding="utf-8"
    )

    print("\n" + "=" * 65)
    print("All 5 experiments verified successfully.")
    print("FedAvg statistical summary completed.")
    print("Results saved to:", output)
    print("=" * 65)


if __name__ == "__main__":
    main()
