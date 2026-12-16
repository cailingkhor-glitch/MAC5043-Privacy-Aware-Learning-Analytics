
"""
MAC5043 Final Case Study
Phase 7: Membership inference experiment verification
and statistical summary.

Verifies all 35 MIA experiments and generates
aggregate statistics for seven model configurations.

Original training and MIA results are preserved.

MIA statistics are empirical privacy measurements,
not formally differentially private releases.
"""

import json
import math
from pathlib import Path
from statistics import mean, stdev


ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"


GROUPS = [
    {
        "name": "Random Forest",
        "model": "Random Forest (non-private)",
        "suffix": "random_forest",
        "run_ids": ["E01", "E02", "E03", "E22", "E23"],
        "target_epsilon": None,
    },
    {
        "name": "Matched Neural Network",
        "model": "Matched Neural Network",
        "suffix": "neural_network",
        "run_ids": ["E04", "E05", "E06", "E24", "E25"],
        "target_epsilon": None,
    },
    {
        "name": "DP-SGD (epsilon=1)",
        "model": "DP-SGD",
        "suffix": "dp_sgd",
        "run_ids": ["E07", "E08", "E09", "E26", "E27"],
        "target_epsilon": 1,
    },
    {
        "name": "DP-SGD (epsilon=3)",
        "model": "DP-SGD",
        "suffix": "dp_sgd",
        "run_ids": ["E10", "E11", "E12", "E28", "E29"],
        "target_epsilon": 3,
    },
    {
        "name": "DP-SGD (epsilon=5)",
        "model": "DP-SGD",
        "suffix": "dp_sgd",
        "run_ids": ["E13", "E14", "E15", "E30", "E31"],
        "target_epsilon": 5,
    },
    {
        "name": "DP-SGD (epsilon=10)",
        "model": "DP-SGD",
        "suffix": "dp_sgd",
        "run_ids": ["E16", "E17", "E18", "E32", "E33"],
        "target_epsilon": 10,
    },
    {
        "name": "FedAvg",
        "model": "FedAvg",
        "suffix": "fedavg",
        "run_ids": ["E19", "E20", "E21", "E34", "E35"],
        "target_epsilon": None,
    },
]


PREDICTIVE_METRICS = [
    "accuracy",
    "roc_auc",
    "precision",
    "recall",
    "f1",
]


MIA_METRICS = [
    "member_mean_loss",
    "non_member_mean_loss",
    "loss_gap",
    "attack_roc_auc",
]


def statistics(values):

    assert len(values) == 5

    assert all(
        math.isfinite(value)
        for value in values
    )

    return {
        "mean": mean(values),
        "std_dev": stdev(values),
    }


def close(actual, expected):

    return math.isclose(
        actual,
        expected,
        rel_tol=1e-7,
        abs_tol=1e-9
    )


def verify_predictive_metrics(metrics):

    for metric in PREDICTIVE_METRICS:

        value = metrics[metric]

        assert math.isfinite(value)
        assert 0 <= value <= 1

    matrix = metrics["confusion_matrix"]

    assert len(matrix) == 2

    assert all(
        len(row) == 2
        for row in matrix
    )

    assert all(
        isinstance(value, int) and value >= 0
        for row in matrix
        for value in row
    )

    tn, fp = matrix[0]
    fn, tp = matrix[1]

    total = tn + fp + fn + tp

    assert total == 3597

    accuracy = (tn + tp) / total

    precision = (
        tp / (tp + fp)
        if tp + fp > 0
        else 0.0
    )

    recall = (
        tp / (tp + fn)
        if tp + fn > 0
        else 0.0
    )

    f1 = (
        2 * tp / (2 * tp + fp + fn)
        if 2 * tp + fp + fn > 0
        else 0.0
    )

    assert close(
        metrics["accuracy"], accuracy
    )

    assert close(
        metrics["precision"], precision
    )

    assert close(
        metrics["recall"], recall
    )

    assert close(
        metrics["f1"], f1
    )


def verify_result(result, group, run_id, seed):

    # General experiment verification.

    assert result["run_id"] == run_id
    assert result["source_experiment"] == run_id

    assert result["model"] == group["model"]

    assert result["evaluation_phase"] == "Phase 7"

    assert result["evaluation_type"] == (
        "Controlled retraining"
    )

    assert result["random_seed"] == seed
    assert result["split_seed"] == 42

    assert result["observation_window"] == (
        "Day 0-60"
    )

    assert result["records"] == 23977
    assert result["training_records"] == 16783
    assert result["validation_records"] == 3597
    assert result["testing_records"] == 3597

    assert result["records"] == (
        result["training_records"]
        + result["validation_records"]
        + result["testing_records"]
    )

    for timing in [
        "training_seconds",
        "mia_calculation_seconds",
    ]:

        assert math.isfinite(result[timing])
        assert result[timing] >= 0

    # Predictive metric verification.

    verify_predictive_metrics(
        result["validation"]
    )

    verify_predictive_metrics(
        result["test"]
    )

    # Membership inference verification.

    mia = result["membership_inference"]

    assert mia["attack_method"] == "Loss-based MIA"

    assert mia["attack_seed"] == 42

    assert mia["member_records"] == 3597
    assert mia["non_member_records"] == 3597
    assert mia["total_attack_records"] == 7194

    assert mia["total_attack_records"] == (
        mia["member_records"]
        + mia["non_member_records"]
    )

    assert mia["chance_reference"] == 0.5

    for metric in MIA_METRICS:

        assert math.isfinite(
            mia[metric]
        )

    assert mia["member_mean_loss"] >= 0
    assert mia["non_member_mean_loss"] >= 0

    assert 0 <= mia["attack_roc_auc"] <= 1

    expected_gap = (
        mia["non_member_mean_loss"]
        - mia["member_mean_loss"]
    )

    assert close(
        mia["loss_gap"],
        expected_gap
    )

    # Shared neural architecture verification.

    if group["suffix"] != "random_forest":

        assert result["input_dimensions"] == 136

        assert result["architecture"] == [
            136, 64, 32, 1
        ]

        assert result["trainable_parameters"] == 10881

        assert result["optimizer"] == "Adam"
        assert result["learning_rate"] == 0.001
        assert result["batch_size"] == 256
        assert result["classification_threshold"] == 0.5
        assert result["device"] == "cpu"

    # Random Forest verification.

    if group["suffix"] == "random_forest":

        assert result["n_estimators"] == 200
        assert result["class_weight"] == "balanced"

        assert result["privacy"] == "Non-private"

        assert result["formal_dp_guarantee"] is False

        assert len(result["features"]) == 16

        assert "id_student" not in result["features"]
        assert "final_result" not in result["features"]
        assert "at_risk" not in result["features"]

    # Matched Neural Network verification.

    elif group["suffix"] == "neural_network":

        assert result["epochs"] == 30
        assert result["privacy"] == "Non-private"

        assert result["formal_dp_guarantee"] is False

        history = result["training_history"]

        assert len(history) == 30

        for epoch, item in enumerate(
            history, start=1
        ):

            assert item["epoch"] == epoch

            assert math.isfinite(
                item["training_loss"]
            )

            assert item["training_loss"] >= 0

    # DP-SGD privacy accounting verification.

    elif group["suffix"] == "dp_sgd":

        target = group["target_epsilon"]

        assert result["privacy"] == (
            "Differential Privacy"
        )

        assert result["target_epsilon"] == target

        achieved = result["achieved_epsilon"]

        assert math.isfinite(achieved)

        assert 0 < achieved <= target

        assert result["privacy_budget_passed"] is True

        assert result["delta"] == 1e-6
        assert result["privacy_unit"] == "Student"

        assert result["privacy_scope"] == (
            "Fixed training partition only"
        )

        assert result["privacy_accountant"] == "RDP"

        assert result["poisson_sampling"] is True

        assert result["secure_mode"] is False

        assert result["mia_statistics_formal_dp"] is False

        assert result["max_grad_norm"] == 1.0

        assert math.isfinite(
            result["noise_multiplier"]
        )

        assert result["noise_multiplier"] > 0

        assert result["epochs"] == 30

        history = result["training_history"]

        assert len(history) == 30

        previous_epsilon = 0.0

        for epoch, item in enumerate(
            history, start=1
        ):

            assert item["epoch"] == epoch

            epsilon = item["epsilon"]

            assert math.isfinite(epsilon)

            assert previous_epsilon <= epsilon <= target

            previous_epsilon = epsilon

        assert close(
            previous_epsilon,
            achieved
        )

    # Federated Learning verification.

    elif group["suffix"] == "fedavg":

        assert result["privacy"] == "No formal DP"

        assert result["formal_dp_guarantee"] is False

        assert result["mia_statistics_formal_dp"] is False

        assert result["deployment"] == "Local simulation"

        assert result["attack_target"] == (
            "Final global FedAvg model"
        )

        assert result["aggregation"] == (
            "Sample-weighted FedAvg"
        )

        assert result["partition_seed"] == 42
        assert result["clients"] == 5
        assert result["rounds"] == 10
        assert result["local_epochs"] == 3

        assert result["client_participation"] == 1.0

        assert result["optimizer_reset_each_round"] is True

        clients = result["client_distribution"]

        assert len(clients) == 5

        assert [
            client["records"]
            for client in clients
        ] == [
            3357, 3357, 3357, 3356, 3356
        ]

        assert sum(
            client["records"]
            for client in clients
        ) == 16783

        for client_id, client in enumerate(
            clients, start=1
        ):

            assert client["client_id"] == client_id

            assert client["records"] == (
                client["at_risk"]
                + client["not_at_risk"]
            )

            assert close(
                client["at_risk_rate"],
                client["at_risk"]
                / client["records"]
            )

        history = result["training_history"]

        assert len(history) == 10

        for round_id, item in enumerate(
            history, start=1
        ):

            assert item["round"] == round_id

            assert item["participating_clients"] == 5

            assert item["training_records"] == 16783

            loss = item[
                "weighted_local_training_loss"
            ]

            assert math.isfinite(loss)
            assert loss >= 0

    print(f"{run_id}: verification PASSED")


def build_group_summary(group, runs):

    summary = {
        "name": group["name"],
        "model": group["model"],
        "run_ids": group["run_ids"],
        "number_of_runs": len(runs),
        "model_seeds": [42, 43, 44, 45, 46],
        "target_epsilon": group["target_epsilon"],
        "membership_inference": {},
        "validation": {},
        "test": {},
        "training_seconds": statistics(
            [
                result["training_seconds"]
                for result in runs
            ]
        ),
        "mia_calculation_seconds": statistics(
            [
                result["mia_calculation_seconds"]
                for result in runs
            ]
        ),
    }

    for metric in MIA_METRICS:

        summary["membership_inference"][metric] = (
            statistics(
                [
                    result["membership_inference"][metric]
                    for result in runs
                ]
            )
        )

    for split in ["validation", "test"]:

        for metric in PREDICTIVE_METRICS:

            summary[split][metric] = statistics(
                [
                    result[split][metric]
                    for result in runs
                ]
            )

    if group["target_epsilon"] is not None:

        summary["achieved_epsilon"] = statistics(
            [
                result["achieved_epsilon"]
                for result in runs
            ]
        )

        summary["noise_multiplier"] = statistics(
            [
                result["noise_multiplier"]
                for result in runs
            ]
        )

        summary["privacy_budget_passed"] = all(
            result["privacy_budget_passed"]
            for result in runs
        )

        summary["delta"] = 1e-6

        summary["privacy_scope"] = (
            "Fixed training partition only"
        )

    else:

        summary["achieved_epsilon"] = None

        summary["formal_dp_guarantee"] = False

    return summary


def print_metric_table(metrics):

    print("-" * 65)

    print(
        f"{'Metric':<30}"
        f"{'Mean':>16}"
        f"{'Std Dev':>16}"
    )

    for metric, values in metrics.items():

        print(
            f"{metric:<30}"
            f"{values['mean']:>16.6f}"
            f"{values['std_dev']:>16.6f}"
        )


def print_group_summary(group):

    print("\n" + "=" * 65)

    print(group["name"].upper())

    print("=" * 65)

    print(
        "Experiments:",
        ", ".join(group["run_ids"])
    )

    if group["target_epsilon"] is not None:

        print(
            "Target epsilon:",
            group["target_epsilon"]
        )

        print(
            "Mean achieved epsilon:",
            f"{group['achieved_epsilon']['mean']:.6f}"
        )

        print(
            "Mean noise multiplier:",
            f"{group['noise_multiplier']['mean']:.6f}"
        )

        print("Privacy budget verification: PASSED")

    else:

        print("Formal differential privacy: Not provided")

    print("\nMEMBERSHIP INFERENCE RESULTS")

    print_metric_table(
        group["membership_inference"]
    )

    print("\nVALIDATION RESULTS")

    print_metric_table(
        group["validation"]
    )

    print("\nTEST RESULTS")

    print_metric_table(
        group["test"]
    )

    print("\nCOMPUTATIONAL PERFORMANCE")

    print_metric_table({
        "training_seconds":
            group["training_seconds"],
        "mia_calculation_seconds":
            group["mia_calculation_seconds"],
    })


def main():

    print("=" * 65)

    print("MAC5043 MIA EXPERIMENT VERIFICATION")

    print("=" * 65)

    expected_files = {
        f"{run_id}_mia_{group['suffix']}.json"
        for group in GROUPS
        for run_id in group["run_ids"]
    }

    actual_files = {
        path.name
        for path in RESULTS.glob("E*_mia_*.json")
    }

    assert len(expected_files) == 35

    assert actual_files == expected_files, (
        f"Missing files: {expected_files - actual_files}; "
        f"Unexpected files: {actual_files - expected_files}"
    )

    summary = {
        "evaluation_phase": "Phase 7",
        "evaluation_type": "Controlled retraining",
        "attack_method": "Loss-based MIA",
        "number_of_runs": 35,
        "number_of_configurations": 7,
        "runs_per_configuration": 5,
        "model_seeds": [42, 43, 44, 45, 46],
        "split_seed": 42,
        "attack_seed": 42,
        "member_records_per_run": 3597,
        "non_member_records_per_run": 3597,
        "total_attack_records_per_run": 7194,
        "chance_reference": 0.5,
        "statistics": "Mean and sample standard deviation",
        "mia_statistics_formal_dp": False,
        "groups": [],
    }

    verified_count = 0

    for group in GROUPS:

        runs = []

        for run_id, seed in zip(
            group["run_ids"],
            [42, 43, 44, 45, 46]
        ):

            path = RESULTS / (
                f"{run_id}_mia_{group['suffix']}.json"
            )

            result = json.loads(
                path.read_text(
                    encoding="utf-8-sig"
                )
            )

            verify_result(
                result,
                group,
                run_id,
                seed
            )

            runs.append(result)

            verified_count += 1

        if group["suffix"] == "fedavg":

            reference = runs[0][
                "client_distribution"
            ]

            assert all(
                result["client_distribution"] == reference
                for result in runs
            )

        group_summary = build_group_summary(
            group,
            runs
        )

        summary["groups"].append(
            group_summary
        )

    assert verified_count == 35

    print("\n" + "=" * 65)

    print("CROSS-EXPERIMENT VERIFICATION")

    print("=" * 65)

    print("Expected result files: PASSED")
    print("Experiment identifiers and seeds: PASSED")
    print("Dataset sizes: PASSED")
    print("Membership evaluation settings: PASSED")
    print("Confusion matrix consistency: PASSED")
    print("Loss gap consistency: PASSED")
    print("DP-SGD privacy budget checks: PASSED")
    print("FedAvg client distribution consistency: PASSED")
    print("FedAvg communication round checks: PASSED")

    print("\n" + "=" * 65)

    print("MAC5043 MIA STATISTICAL SUMMARY")

    print("=" * 65)

    print("Experiments: E01-E35")
    print("Total runs: 35")
    print("Model configurations: 7")
    print("Model seeds: 42, 43, 44, 45, 46")
    print("Fixed split seed: 42")
    print("Fixed attack seed: 42")
    print("Member records per run: 3,597")
    print("Non-member records per run: 3,597")
    print("Chance-level reference: 0.5")

    for group in summary["groups"]:

        print_group_summary(group)

    # Compact comparative table.

    print("\n" + "=" * 90)

    print("FINAL PRIVACY-UTILITY COMPARISON")

    print("=" * 90)

    print(
        f"{'Configuration':<26}"
        f"{'Accuracy':>12}"
        f"{'Pred. AUC':>12}"
        f"{'F1':>12}"
        f"{'MIA AUC':>12}"
        f"{'MIA SD':>12}"
    )

    for group in summary["groups"]:

        accuracy = group["test"]["accuracy"]["mean"]

        predictive_auc = group["test"]["roc_auc"]["mean"]

        f1 = group["test"]["f1"]["mean"]

        attack = group[
            "membership_inference"
        ]["attack_roc_auc"]

        print(
            f"{group['name']:<26}"
            f"{accuracy:>12.6f}"
            f"{predictive_auc:>12.6f}"
            f"{f1:>12.6f}"
            f"{attack['mean']:>12.6f}"
            f"{attack['std_dev']:>12.6f}"
        )

    output = RESULTS / "mia_summary_35_runs.json"

    output.write_text(
        json.dumps(
            summary,
            indent=2,
            allow_nan=False
        ) + "\n",
        encoding="utf-8"
    )

    print("\n" + "=" * 65)

    print("All 35 MIA experiments verified successfully.")

    print("Seven model configurations summarised.")

    print("MIA statistical summary completed.")

    print("Original experiment results preserved.")

    print("MIA statistics are not formally DP.")

    print("Results saved to:", output)

    print("=" * 65)


if __name__ == "__main__":
    main()
