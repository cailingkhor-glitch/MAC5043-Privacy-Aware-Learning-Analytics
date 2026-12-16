
"""
MAC5043 Final Case Study
Phase 8: Comparative analysis.

Combines original training results and controlled
retraining membership inference results.

Original and retraining performance are kept separate.

Generated files contain aggregate research statistics
and are not formally differentially private releases.
"""

import csv
import json
import math
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"

METRICS = [
    "accuracy",
    "roc_auc",
    "precision",
    "recall",
    "f1",
]

CONFIGURATIONS = [
    "Random Forest",
    "Matched Neural Network",
    "DP-SGD (epsilon=1)",
    "DP-SGD (epsilon=3)",
    "DP-SGD (epsilon=5)",
    "DP-SGD (epsilon=10)",
    "FedAvg",
]

SEEDS = [42, 43, 44, 45, 46]


def load_json(filename):

    path = RESULTS / filename

    if not path.is_file():
        raise FileNotFoundError(path)

    data = json.loads(
        path.read_text(encoding="utf-8-sig")
    )

    print(f"{filename}: LOADED")

    return data


def normalise_statistics(values):

    mean_value = values["mean"]

    if "std_dev" in values:
        std_value = values["std_dev"]

    elif "std" in values:
        std_value = values["std"]

    else:
        raise KeyError(
            "Standard deviation field not found."
        )

    assert math.isfinite(mean_value)
    assert math.isfinite(std_value)
    assert std_value >= 0

    return {
        "mean": mean_value,
        "std_dev": std_value,
    }


def normalise_performance(data):

    output = {}

    for split in ["validation", "test"]:

        output[split] = {}

        for metric in METRICS:

            values = normalise_statistics(
                data[split][metric]
            )

            assert 0 <= values["mean"] <= 1

            output[split][metric] = values

    output["training_seconds"] = (
        normalise_statistics(
            data["training_seconds"]
        )
    )

    assert output["training_seconds"]["mean"] >= 0

    return output


def verify_experiments(data, expected_ids):

    run_ids = data.get(
        "run_ids",
        data.get("experiments")
    )

    assert run_ids == expected_ids, (
        f"Unexpected experiment IDs: {run_ids}"
    )

    assert data["number_of_runs"] == 5


def verify_seeds(data):

    seeds = data.get(
        "model_seeds",
        data.get("random_seeds")
    )

    assert seeds == SEEDS
    assert data["split_seed"] == 42


def make_original_group(
    name,
    data,
    run_ids,
    target_epsilon=None,
    delta=None,
):

    verify_experiments(
        data,
        run_ids
    )

    group = {
        "configuration": name,
        "run_ids": run_ids,
        "number_of_runs": 5,
        "target_epsilon": target_epsilon,
        "achieved_epsilon": None,
        "noise_multiplier": None,
        "delta": delta,
        "original_training": (
            normalise_performance(data)
        ),
    }

    if target_epsilon is not None:

        assert data["target_epsilon"] == (
            target_epsilon
        )

        group["achieved_epsilon"] = (
            normalise_statistics(
                data["achieved_epsilon"]
            )
        )

        group["noise_multiplier"] = (
            normalise_statistics(
                data["noise_multiplier"]
            )
        )

        assert (
            0
            < group["achieved_epsilon"]["mean"]
            <= target_epsilon
        )

    return group


def attach_mia_results(group, mia):

    assert group["configuration"] == mia["name"]

    assert group["run_ids"] == mia["run_ids"]

    assert mia["number_of_runs"] == 5

    assert mia["model_seeds"] == SEEDS

    assert group["target_epsilon"] == (
        mia["target_epsilon"]
    )

    group["controlled_retraining"] = (
        normalise_performance(mia)
    )

    membership = {}

    for metric in [
        "member_mean_loss",
        "non_member_mean_loss",
        "loss_gap",
        "attack_roc_auc",
    ]:

        membership[metric] = (
            normalise_statistics(
                mia["membership_inference"][metric]
            )
        )

    assert (
        0
        <= membership["attack_roc_auc"]["mean"]
        <= 1
    )

    expected_gap = (
        membership["non_member_mean_loss"]["mean"]
        - membership["member_mean_loss"]["mean"]
    )

    assert math.isclose(
        membership["loss_gap"]["mean"],
        expected_gap,
        rel_tol=1e-7,
        abs_tol=1e-9,
    )

    group["membership_inference"] = membership

    group["mia_calculation_seconds"] = (
        normalise_statistics(
            mia["mia_calculation_seconds"]
        )
    )

    group["mia_statistics_formal_dp"] = False

    group["mia_retraining_achieved_epsilon"] = None

    if group["target_epsilon"] is not None:

        assert mia["privacy_budget_passed"] is True

        assert mia["delta"] == group["delta"]

        achieved = normalise_statistics(
            mia["achieved_epsilon"]
        )

        assert (
            0
            < achieved["mean"]
            <= group["target_epsilon"]
        )

        group[
            "mia_retraining_achieved_epsilon"
        ] = achieved

    else:

        assert mia["formal_dp_guarantee"] is False

    return group


def calculate_comparisons(groups):

    reference = next(
        group
        for group in groups
        if group["configuration"]
        == "Matched Neural Network"
    )

    baseline_auc = reference[
        "original_training"
    ]["test"]["roc_auc"]["mean"]

    baseline_f1 = reference[
        "original_training"
    ]["test"]["f1"]["mean"]

    baseline_time = reference[
        "original_training"
    ]["training_seconds"]["mean"]

    baseline_mia = reference[
        "membership_inference"
    ]["attack_roc_auc"]["mean"]

    for group in groups:

        original = group["original_training"]

        retraining = group["controlled_retraining"]

        attack_auc = group[
            "membership_inference"
        ]["attack_roc_auc"]["mean"]

        original_auc = original[
            "test"
        ]["roc_auc"]["mean"]

        original_f1 = original[
            "test"
        ]["f1"]["mean"]

        original_time = original[
            "training_seconds"
        ]["mean"]

        group["comparison"] = {
            "auc_retention_percent_vs_nn": (
                original_auc
                / baseline_auc
                * 100
            ),
            "f1_retention_percent_vs_nn": (
                original_f1
                / baseline_f1
                * 100
            ),
            "training_time_ratio_vs_nn": (
                original_time
                / baseline_time
            ),
            "attack_auc_difference_vs_nn": (
                attack_auc - baseline_mia
            ),
            "attack_auc_distance_from_chance": (
                abs(attack_auc - 0.5)
            ),
        }

        differences = {}

        for metric in METRICS:

            differences[metric] = (
                retraining["test"][metric]["mean"]
                - original["test"][metric]["mean"]
            )

        group[
            "retraining_minus_original_test"
        ] = differences


def build_csv_row(group):

    row = {
        "configuration": group["configuration"],
        "experiments": ",".join(
            group["run_ids"]
        ),
        "number_of_runs": 5,
        "target_epsilon": group["target_epsilon"],
        "achieved_epsilon": None,
        "retraining_achieved_epsilon": None,
        "delta": group["delta"],
        "noise_multiplier": None,
        "mia_statistics_formal_dp": False,
    }

    if group["target_epsilon"] is not None:

        row["achieved_epsilon"] = group[
            "achieved_epsilon"
        ]["mean"]

        row["retraining_achieved_epsilon"] = group[
            "mia_retraining_achieved_epsilon"
        ]["mean"]

        row["noise_multiplier"] = group[
            "noise_multiplier"
        ]["mean"]

    for source, prefix in [
        ("original_training", "original"),
        ("controlled_retraining", "retraining"),
    ]:

        for split in ["validation", "test"]:

            for metric in METRICS:

                values = group[
                    source
                ][split][metric]

                row[
                    f"{prefix}_{split}_{metric}_mean"
                ] = values["mean"]

                row[
                    f"{prefix}_{split}_{metric}_sd"
                ] = values["std_dev"]

        timing = group[
            source
        ]["training_seconds"]

        row[
            f"{prefix}_training_seconds_mean"
        ] = timing["mean"]

        row[
            f"{prefix}_training_seconds_sd"
        ] = timing["std_dev"]

    for metric, values in group[
        "membership_inference"
    ].items():

        row[
            f"mia_{metric}_mean"
        ] = values["mean"]

        row[
            f"mia_{metric}_sd"
        ] = values["std_dev"]

    row["mia_calculation_seconds_mean"] = group[
        "mia_calculation_seconds"
    ]["mean"]

    row["mia_calculation_seconds_sd"] = group[
        "mia_calculation_seconds"
    ]["std_dev"]

    row.update(group["comparison"])

    return row


def print_original_results(groups):

    print("\n" + "=" * 96)

    print("ORIGINAL TRAINING PERFORMANCE")

    print("=" * 96)

    print(
        f"{'Configuration':<26}"
        f"{'Accuracy':>12}"
        f"{'ROC-AUC':>12}"
        f"{'Precision':>12}"
        f"{'Recall':>12}"
        f"{'F1':>12}"
    )

    for group in groups:

        test = group[
            "original_training"
        ]["test"]

        print(
            f"{group['configuration']:<26}"
            f"{test['accuracy']['mean']:>12.6f}"
            f"{test['roc_auc']['mean']:>12.6f}"
            f"{test['precision']['mean']:>12.6f}"
            f"{test['recall']['mean']:>12.6f}"
            f"{test['f1']['mean']:>12.6f}"
        )


def print_privacy_utility(groups):

    print("\n" + "=" * 96)

    print("PRIVACY-UTILITY COMPARISON")

    print("Source: Phase 7 controlled retraining")

    print("=" * 96)

    print(
        f"{'Configuration':<26}"
        f"{'Accuracy':>12}"
        f"{'Pred. AUC':>12}"
        f"{'F1':>12}"
        f"{'MIA AUC':>12}"
        f"{'MIA SD':>12}"
    )

    for group in groups:

        test = group[
            "controlled_retraining"
        ]["test"]

        attack = group[
            "membership_inference"
        ]["attack_roc_auc"]

        print(
            f"{group['configuration']:<26}"
            f"{test['accuracy']['mean']:>12.6f}"
            f"{test['roc_auc']['mean']:>12.6f}"
            f"{test['f1']['mean']:>12.6f}"
            f"{attack['mean']:>12.6f}"
            f"{attack['std_dev']:>12.6f}"
        )


def print_computational_results(groups):

    print("\n" + "=" * 85)

    print("COMPUTATIONAL PERFORMANCE")

    print("Source: Original training experiments")

    print("=" * 85)

    print(
        f"{'Configuration':<26}"
        f"{'Mean (s)':>15}"
        f"{'SD (s)':>15}"
        f"{'Ratio vs NN':>18}"
    )

    for group in groups:

        timing = group[
            "original_training"
        ]["training_seconds"]

        ratio = group[
            "comparison"
        ]["training_time_ratio_vs_nn"]

        print(
            f"{group['configuration']:<26}"
            f"{timing['mean']:>15.6f}"
            f"{timing['std_dev']:>15.6f}"
            f"{ratio:>18.4f}"
        )


def print_retention_results(groups):

    print("\n" + "=" * 85)

    print("PREDICTIVE UTILITY RETENTION")

    print("Reference: Matched Neural Network")

    print("=" * 85)

    print(
        f"{'Configuration':<26}"
        f"{'AUC retention (%)':>24}"
        f"{'F1 retention (%)':>24}"
    )

    for group in groups:

        comparison = group["comparison"]

        auc = comparison[
            "auc_retention_percent_vs_nn"
        ]

        f1 = comparison[
            "f1_retention_percent_vs_nn"
        ]

        print(
            f"{group['configuration']:<26}"
            f"{auc:>24.4f}"
            f"{f1:>24.4f}"
        )


def main():

    print("=" * 70)
    print("MAC5043 FINAL CASE STUDY")
    print("PHASE 8: COMPARATIVE ANALYSIS")
    print("=" * 70)

    rf = load_json(
        "random_forest_summary_5_runs.json"
    )

    nn = load_json(
        "neural_network_summary_5_runs.json"
    )

    dp = load_json(
        "dp_sgd_summary_20_runs.json"
    )

    fed = load_json(
        "fedavg_summary_5_runs.json"
    )

    mia = load_json(
        "mia_summary_35_runs.json"
    )

    for summary in [rf, nn, dp, fed]:

        verify_seeds(summary)

    assert dp["number_of_runs"] == 20

    assert dp["delta"] == 1e-6

    assert mia["number_of_runs"] == 35

    assert mia["number_of_configurations"] == 7

    assert mia["runs_per_configuration"] == 5

    assert mia["model_seeds"] == SEEDS

    assert mia["split_seed"] == 42

    assert mia["attack_seed"] == 42

    assert mia["chance_reference"] == 0.5

    assert mia["mia_statistics_formal_dp"] is False

    assert mia["evaluation_type"] == (
        "Controlled retraining"
    )

    assert mia["member_records_per_run"] == 3597

    assert mia["non_member_records_per_run"] == 3597

    assert mia["total_attack_records_per_run"] == 7194

    assert fed["formal_dp_guarantee"] is False

    assert fed["secure_aggregation"] is False

    groups = [
        make_original_group(
            "Random Forest",
            rf,
            ["E01", "E02", "E03", "E22", "E23"],
        ),
        make_original_group(
            "Matched Neural Network",
            nn,
            ["E04", "E05", "E06", "E24", "E25"],
        ),
    ]

    dp_ids = {
        1: ["E07", "E08", "E09", "E26", "E27"],
        3: ["E10", "E11", "E12", "E28", "E29"],
        5: ["E13", "E14", "E15", "E30", "E31"],
        10: ["E16", "E17", "E18", "E32", "E33"],
    }

    dp_groups = {
        group["target_epsilon"]: group
        for group in dp["groups"]
    }

    assert set(dp_groups) == {1, 3, 5, 10}

    for epsilon in [1, 3, 5, 10]:

        groups.append(
            make_original_group(
                f"DP-SGD (epsilon={epsilon})",
                dp_groups[epsilon],
                dp_ids[epsilon],
                target_epsilon=epsilon,
                delta=dp["delta"],
            )
        )

    groups.append(
        make_original_group(
            "FedAvg",
            fed,
            ["E19", "E20", "E21", "E34", "E35"],
        )
    )

    assert len(groups) == 7

    mia_groups = {
        group["name"]: group
        for group in mia["groups"]
    }

    assert len(mia["groups"]) == 7

    assert set(mia_groups) == set(
        CONFIGURATIONS
    )

    for group in groups:

        attach_mia_results(
            group,
            mia_groups[
                group["configuration"]
            ],
        )

        print(
            f"{group['configuration']}: "
            "comparison verification PASSED"
        )

    calculate_comparisons(groups)

    experiment_ids = [
        run_id
        for group in groups
        for run_id in group["run_ids"]
    ]

    assert sorted(experiment_ids) == [
        f"E{i:02d}"
        for i in range(1, 36)
    ]

    print("\n" + "=" * 70)

    print("CROSS-SUMMARY VERIFICATION")

    print("=" * 70)

    print("Five input summaries: PASSED")
    print("Seven configurations: PASSED")
    print("Thirty-five experiment IDs: PASSED")
    print("Model seed consistency: PASSED")
    print("Dataset split seed consistency: PASSED")
    print("Standard deviation normalisation: PASSED")
    print("MIA configuration consistency: PASSED")
    print("DP privacy budget checks: PASSED")
    print("Original and retraining separation: PASSED")

    print_original_results(groups)

    print_privacy_utility(groups)

    print_computational_results(groups)

    print_retention_results(groups)

    summary = {
        "phase": "Phase 8",
        "dataset": "OULAD",
        "observation_window": "Day 0-60",
        "number_of_configurations": 7,
        "original_training_runs": 35,
        "controlled_retraining_runs": 35,
        "model_seeds": SEEDS,
        "split_seed": 42,
        "attack_seed": 42,
        "chance_reference": 0.5,
        "statistics": (
            "Mean and sample standard deviation"
        ),
        "utility_reference": (
            "Matched Neural Network"
        ),
        "primary_utility_source": (
            "Original training experiments"
        ),
        "privacy_utility_source": (
            "Phase 7 controlled retraining"
        ),
        "mia_statistics_formal_dp": False,
        "groups": groups,
        "fedavg_round_history": fed["round_history"],
        "limitations": [
            "Five model seeds provide descriptive "
            "rather than inferential statistics.",
            "DP accounting applies to individual "
            "training runs under stated assumptions.",
            "MIA statistics are not formally DP.",
            "FedAvg provides no formal DP guarantee.",
            "Near-chance MIA does not establish "
            "immunity against alternative attacks.",
            "Runtime measurements are specific "
            "to the local experimental environment.",
            "Public release remains conditional "
            "on disclosure and governance review.",
        ],
    }

    json_output = (
        RESULTS / "comparative_summary_35_runs.json"
    )

    json_output.write_text(
        json.dumps(
            summary,
            indent=2,
            allow_nan=False,
        ) + "\n",
        encoding="utf-8",
    )

    csv_rows = [
        build_csv_row(group)
        for group in groups
    ]

    csv_output = (
        RESULTS / "comparative_results_35_runs.csv"
    )

    with csv_output.open(
        "w",
        newline="",
        encoding="utf-8",
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=list(
                csv_rows[0].keys()
            ),
        )

        writer.writeheader()
        writer.writerows(csv_rows)

    print("\n" + "=" * 70)

    print("All seven configurations compared successfully.")

    print("Original training and retraining results separated.")

    print("Original input summaries preserved.")

    print("Comparative analysis completed.")

    print("JSON output:", json_output)

    print("CSV output:", csv_output)

    print("Public release remains conditional.")

    print("=" * 70)


if __name__ == "__main__":
    main()
