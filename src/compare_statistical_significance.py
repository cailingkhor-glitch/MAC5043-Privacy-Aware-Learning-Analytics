
"""
MAC5043 Final Case Study
Phase 22: Direct paired statistical comparisons.

Compares DP-SGD (epsilon=1) against three baselines.
Uses five matched model seeds and existing results.
Original experimental results are preserved.
"""

import csv
import json
import math

from pathlib import Path
from statistics import mean, stdev

from scipy.stats import wilcoxon, PermutationMethod


ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
TABLES = RESULTS / "tables_35_runs"

SEEDS = [42, 43, 44, 45, 46]
ALPHA = 0.05

GROUPS = {
    "Random Forest": {
        "suffix": "random_forest",
        "ids": ["E01", "E02", "E03", "E22", "E23"],
    },
    "Matched Neural Network": {
        "suffix": "neural_network",
        "ids": ["E04", "E05", "E06", "E24", "E25"],
    },
    "FedAvg": {
        "suffix": "fedavg",
        "ids": ["E19", "E20", "E21", "E34", "E35"],
    },
    "DP-SGD (epsilon=1)": {
        "suffix": "dp_sgd",
        "ids": ["E07", "E08", "E09", "E26", "E27"],
    },
}

METRICS = [
    "test_roc_auc",
    "attack_roc_auc",
    "training_seconds",
]


def load_json(path):

    return json.loads(
        path.read_text(encoding="utf-8-sig")
    )


def load_group(name, group):

    values = {
        metric: []
        for metric in METRICS
    }

    for run_id, seed in zip(
        group["ids"], SEEDS
    ):

        suffix = group["suffix"]

        original = load_json(
            RESULTS / f"{run_id}_{suffix}.json"
        )

        mia = load_json(
            RESULTS / f"{run_id}_mia_{suffix}.json"
        )

        for result in [original, mia]:

            assert result["run_id"] == run_id
            assert result["random_seed"] == seed
            assert result["split_seed"] == 42

            assert result["training_records"] == 16783
            assert result["validation_records"] == 3597
            assert result["testing_records"] == 3597

        assert mia["source_experiment"] == run_id

        attack = mia["membership_inference"]

        assert attack["attack_seed"] == 42
        assert attack["attack_method"] == "Loss-based MIA"
        assert attack["member_records"] == 3597
        assert attack["non_member_records"] == 3597

        if suffix == "dp_sgd":

            assert original["target_epsilon"] == 1.0
            assert mia["target_epsilon"] == 1.0

            assert original["privacy_budget_passed"]
            assert mia["privacy_budget_passed"]

        values["test_roc_auc"].append(
            original["test"]["roc_auc"]
        )

        values["attack_roc_auc"].append(
            attack["attack_roc_auc"]
        )

        values["training_seconds"].append(
            original["training_seconds"]
        )

        print(
            f"{name} | {run_id} | "
            f"Seed {seed}: PASSED"
        )

    for metric, observations in values.items():

        assert len(observations) == 5

        assert all(
            math.isfinite(value)
            for value in observations
        )

        if metric == "training_seconds":

            assert all(
                value > 0
                for value in observations
            )

        else:

            assert all(
                0 <= value <= 1
                for value in observations
            )

    return values


def paired_test(dp_values, baseline_values):

    differences = [
        round(dp - baseline, 12)
        for dp, baseline in zip(
            dp_values, baseline_values
        )
    ]

    if all(value == 0 for value in differences):

        statistic = 0.0
        p_value = 1.0

    else:

        result = wilcoxon(
            differences,
            alternative="two-sided",
            zero_method="wilcox",
            method=PermutationMethod(
                n_resamples=1024
            ),
        )

        statistic = float(result.statistic)
        p_value = float(result.pvalue)

    return {
        "dp_mean": mean(dp_values),
        "dp_std_dev": stdev(dp_values),
        "baseline_mean": mean(baseline_values),
        "baseline_std_dev": stdev(baseline_values),
        "mean_difference": mean(differences),
        "difference_std_dev": stdev(differences),
        "paired_differences": differences,
        "wilcoxon_statistic": statistic,
        "p_value": p_value,
        "number_of_pairs": len(differences),
        "nonzero_pairs": sum(
            value != 0 for value in differences
        ),
    }


def holm_adjust(p_values):

    count = len(p_values)

    order = sorted(
        range(count),
        key=lambda i: p_values[i]
    )

    adjusted = [0.0] * count
    previous = 0.0

    for rank, index in enumerate(order):

        value = min(
            1.0,
            (count - rank) * p_values[index]
        )

        previous = max(previous, value)
        adjusted[index] = previous

    return adjusted


def main():

    print("=" * 75)
    print("MAC5043 FINAL CASE STUDY")
    print("Phase 22: Direct Paired Statistical Comparisons")
    print("=" * 75)

    data = {}

    for name, group in GROUPS.items():

        data[name] = load_group(name, group)

    dp_name = "DP-SGD (epsilon=1)"

    comparisons = []

    for baseline in [
        "Random Forest",
        "Matched Neural Network",
        "FedAvg",
    ]:

        for metric in METRICS:

            result = paired_test(
                data[dp_name][metric],
                data[baseline][metric],
            )

            result["proposed_model"] = dp_name
            result["baseline"] = baseline
            result["metric"] = metric

            comparisons.append(result)

    assert len(comparisons) == 9

    adjusted = holm_adjust([
        result["p_value"]
        for result in comparisons
    ])

    for result, p_value in zip(
        comparisons, adjusted
    ):

        result["holm_p_value"] = p_value

        result["statistically_significant"] = (
            p_value < ALPHA
        )

        result["interpretation"] = (
            "Statistically significant"
            if p_value < ALPHA
            else "Not statistically significant"
        )

    summary = {
        "phase": "Phase 22",
        "analysis": "Direct paired model comparisons",
        "analysis_status": "Exploratory",
        "proposed_model": dp_name,
        "model_seeds": SEEDS,
        "split_seed": 42,
        "attack_seed": 42,
        "number_of_pairs_per_comparison": 5,
        "number_of_comparisons": 9,
        "significance_level": ALPHA,
        "statistical_test": (
            "Two-sided Wilcoxon signed-rank "
            "with exhaustive sign permutations"
        ),
        "multiple_comparison_correction": "Holm",
        "model_retraining": False,
        "experiment_groups": GROUPS,
        "observations": data,
        "comparisons": comparisons,
        "limitations": [
            "Five paired runs provide limited statistical power.",
            "Minimum exact two-sided p-value with five "
            "nonzero pairs is 0.0625.",
            "All runs share the same dataset partition.",
            "Inference is conditional on the experimental design.",
            "Matching seeds does not guarantee independent "
            "or symmetric paired differences.",
            "DP-specific random seeds were not recorded.",
            "Non-significance does not establish equivalence.",
            "Membership inference is not a formal DP guarantee.",
            "Training times may be affected by system load.",
            "Random Forest differs in architecture and preprocessing.",
            "FedAvg is a local simulation without formal DP.",
        ],
    }

    TABLES.mkdir(
        parents=True,
        exist_ok=True
    )

    json_path = (
        RESULTS / "statistical_comparisons_35_runs.json"
    )

    json_path.write_text(
        json.dumps(summary, indent=2) + "\n",
        encoding="utf-8",
    )

    headers = [
        "Baseline",
        "Metric",
        "DP-SGD mean",
        "Baseline mean",
        "Mean difference",
        "Wilcoxon statistic",
        "Raw p-value",
        "Holm-adjusted p-value",
        "Interpretation",
    ]

    rows = []

    print("\n" + "=" * 75)
    print("DIRECT COMPARISON RESULTS")
    print("=" * 75)

    for result in comparisons:

        row = [
            result["baseline"],
            result["metric"],
            f"{result['dp_mean']:.6f}",
            f"{result['baseline_mean']:.6f}",
            f"{result['mean_difference']:.6f}",
            f"{result['wilcoxon_statistic']:.6f}",
            f"{result['p_value']:.6f}",
            f"{result['holm_p_value']:.6f}",
            result["interpretation"],
        ]

        rows.append(row)

        print(
            f"\nDP-SGD vs {result['baseline']}"
        )

        print("Metric:", result["metric"])
        print("DP-SGD mean:", row[2])
        print("Baseline mean:", row[3])
        print("Mean difference:", row[4])
        print("Wilcoxon statistic:", row[5])
        print("Raw p-value:", row[6])
        print("Holm-adjusted p-value:", row[7])
        print("Outcome:", row[8])

    csv_path = (
        TABLES / "09_statistical_comparisons.csv"
    )

    with csv_path.open(
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.writer(file)
        writer.writerow(headers)
        writer.writerows(rows)

    md_path = (
        TABLES / "09_statistical_comparisons.md"
    )

    lines = [
        "# Direct Paired Statistical Comparisons",
        "",
        "DP-SGD (epsilon = 1) versus three baselines.",
        "",
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join(
            ["---"] * len(headers)
        ) + " |",
    ]

    for row in rows:

        lines.append(
            "| " + " | ".join(row) + " |"
        )

    lines.extend([
        "",
        "Notes:",
        "",
        "- Five matched model seeds per comparison.",
        "- Nine exploratory two-sided Wilcoxon tests.",
        "- Holm correction across nine comparisons.",
        "- Mean difference = DP-SGD minus baseline.",
        "- Lower attack ROC-AUC near 0.5 indicates weaker "
        "membership discrimination under the selected attack.",
        "- Statistical power is limited by five paired runs.",
        "- Non-significance does not establish equivalence.",
        "- Results are conditional on the fixed dataset split.",
    ])

    md_path.write_text(
        "\n".join(lines) + "\n",
        encoding="utf-8",
    )

    significant = sum(
        result["statistically_significant"]
        for result in comparisons
    )

    print("\n" + "=" * 75)
    print("FINAL STATISTICAL VERIFICATION")
    print("=" * 75)

    print("Model configurations: 4")
    print("Original training files verified: 20")
    print("MIA result files verified: 20")
    print("Total input files verified: 40")
    print("Paired comparisons:", len(comparisons))
    print("Pairs per comparison: 5")
    print("Significant comparisons:", significant)
    print("Multiple comparison correction: Holm")
    print("Model retraining: Not performed")
    print("Original experimental results preserved.")

    print("\nResults saved to:")
    print(json_path)
    print(csv_path)
    print(md_path)

    print("=" * 75)
    print("Direct statistical comparisons completed.")
    print("=" * 75)


if __name__ == "__main__":
    main()
