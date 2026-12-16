
"""
MAC5043 Final Case Study
Phase 22: Statistical hypothesis analysis

Assignment 1, Sections 3.5 and 5.6.
Uses existing experimental results without retraining.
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

NN_IDS = ["E04", "E05", "E06", "E24", "E25"]
DP_IDS = ["E07", "E08", "E09", "E26", "E27"]


def load_result(run_id, suffix, seed):

    path = RESULTS / f"{run_id}_{suffix}.json"

    result = json.loads(
        path.read_text(encoding="utf-8-sig")
    )

    assert result["run_id"] == run_id
    assert result["random_seed"] == seed
    assert result["split_seed"] == 42

    return result


def describe(values):

    assert len(values) == 5
    assert all(math.isfinite(v) for v in values)

    return {
        "mean": mean(values),
        "std_dev": stdev(values),
        "values": values,
    }


def signed_rank(differences):

    differences = [
        round(float(value), 12)
        for value in differences
    ]

    if all(value == 0 for value in differences):
        return {
            "statistic": 0.0,
            "p_value": 1.0,
        }

    result = wilcoxon(
        differences,
        alternative="two-sided",
        zero_method="wilcox",
        method=PermutationMethod(
            n_resamples=1024
        ),
    )

    return {
        "statistic": float(result.statistic),
        "p_value": float(result.pvalue),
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

    print("=" * 70)
    print("MAC5043 FINAL CASE STUDY")
    print("Phase 22: Statistical Hypothesis Analysis")
    print("=" * 70)

    nn_auc = []
    dp_auc = []

    nn_time = []
    dp_time = []

    attack_auc = []

    for nn_id, dp_id, seed in zip(
        NN_IDS, DP_IDS, SEEDS
    ):

        nn = load_result(
            nn_id,
            "neural_network",
            seed
        )

        dp = load_result(
            dp_id,
            "dp_sgd",
            seed
        )

        mia = load_result(
            dp_id,
            "mia_dp_sgd",
            seed
        )

        assert dp["target_epsilon"] == 1.0
        assert mia["target_epsilon"] == 1.0

        assert dp["privacy_budget_passed"]
        assert mia["privacy_budget_passed"]

        for key in [
            "training_records",
            "validation_records",
            "testing_records",
        ]:
            assert nn[key] == dp[key] == mia[key]

        nn_auc.append(nn["test"]["roc_auc"])
        dp_auc.append(dp["test"]["roc_auc"])

        nn_time.append(nn["training_seconds"])
        dp_time.append(dp["training_seconds"])

        attack_auc.append(
            mia["membership_inference"]["attack_roc_auc"]
        )

        print(
            f"Seed {seed}: "
            f"{nn_id} / {dp_id} - PASSED"
        )

    retention = (
        mean(dp_auc) / mean(nn_auc)
    ) * 100

    overhead = (
        mean(dp_time) / mean(nn_time) - 1
    ) * 100

    privacy_mean = mean(attack_auc)

    utility_differences = [
        dp - 0.95 * nn
        for dp, nn in zip(dp_auc, nn_auc)
    ]

    privacy_differences = [
        value - 0.55
        for value in attack_auc
    ]

    efficiency_differences = [
        dp - 1.30 * nn
        for dp, nn in zip(dp_time, nn_time)
    ]

    hypotheses = [
        {
            "research_question": "RQ2",
            "dimension": "Predictive utility",
            "metric": "ROC-AUC retention (%)",
            "threshold": 95.0,
            "observed": retention,
            "threshold_met": retention >= 95,
            "differences": describe(
                utility_differences
            ),
            "test": signed_rank(
                utility_differences
            ),
        },
        {
            "research_question": "RQ3",
            "dimension": "Privacy protection",
            "metric": "MIA attack ROC-AUC",
            "threshold": 0.55,
            "observed": privacy_mean,
            "threshold_met": privacy_mean <= 0.55,
            "differences": describe(
                privacy_differences
            ),
            "test": signed_rank(
                privacy_differences
            ),
        },
        {
            "research_question": "RQ4",
            "dimension": "Computational efficiency",
            "metric": "Training overhead (%)",
            "threshold": 30.0,
            "observed": overhead,
            "threshold_met": overhead <= 30,
            "differences": describe(
                efficiency_differences
            ),
            "test": signed_rank(
                efficiency_differences
            ),
        },
    ]

    adjusted = holm_adjust([
        h["test"]["p_value"]
        for h in hypotheses
    ])

    for hypothesis, p_value in zip(
        hypotheses, adjusted
    ):

        hypothesis["test"]["holm_p_value"] = p_value

        hypothesis["statistically_significant"] = (
            p_value < ALPHA
        )

        hypothesis["descriptive_outcome"] = (
            "Threshold met"
            if hypothesis["threshold_met"]
            else "Threshold not met"
        )

        hypothesis["inferential_outcome"] = (
            "Significant difference from threshold"
            if p_value < ALPHA
            else "Insufficient evidence to reject equality"
        )

    summary = {
        "phase": "Phase 22",
        "number_of_runs_per_configuration": 5,
        "model_seeds": SEEDS,
        "split_seed": 42,
        "target_epsilon": 1.0,
        "significance_level": ALPHA,
        "statistical_test": (
            "Two-sided Wilcoxon signed-rank "
            "with exhaustive sign permutations"
        ),
        "multiple_comparison_correction": "Holm",
        "analysis_status": "Exploratory",
        "model_retraining": False,
        "neural_network_roc_auc": describe(nn_auc),
        "dp_sgd_roc_auc": describe(dp_auc),
        "neural_network_training_seconds": describe(nn_time),
        "dp_sgd_training_seconds": describe(dp_time),
        "dp_sgd_attack_auc": describe(attack_auc),
        "hypotheses": hypotheses,
        "limitations": [
            "Five runs provide limited statistical power.",
            "Minimum two-sided exact p-value is 0.0625.",
            "All runs share the same dataset partition.",
            "Tests assume independent symmetric differences.",
            "Threshold attainment is descriptive.",
            "Non-significance does not establish equivalence.",
            "Tests against thresholds differ from direct model comparisons.",
            "Membership inference does not establish formal privacy.",
            "Peak memory consumption is not evaluated here.",
        ],
    }

    TABLES.mkdir(parents=True, exist_ok=True)

    json_path = (
        RESULTS / "hypothesis_analysis_35_runs.json"
    )

    json_path.write_text(
        json.dumps(summary, indent=2) + "\n",
        encoding="utf-8",
    )

    headers = [
        "Research question",
        "Dimension",
        "Threshold",
        "Observed",
        "Wilcoxon statistic",
        "Raw p-value",
        "Holm-adjusted p-value",
        "Descriptive outcome",
    ]

    rows = []

    for h in hypotheses:

        rows.append([
            h["research_question"],
            h["dimension"],
            h["threshold"],
            round(h["observed"], 6),
            h["test"]["statistic"],
            h["test"]["p_value"],
            h["test"]["holm_p_value"],
            h["descriptive_outcome"],
        ])

    csv_path = TABLES / "08_hypothesis_outcomes.csv"

    with csv_path.open(
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.writer(file)
        writer.writerow(headers)
        writer.writerows(rows)

    md_path = TABLES / "08_hypothesis_outcomes.md"

    lines = [
        "# Research Hypothesis Outcomes",
        "",
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join(
            ["---"] * len(headers)
        ) + " |",
    ]

    for row in rows:
        lines.append(
            "| " + " | ".join(map(str, row)) + " |"
        )

    lines.extend([
        "",
        "Notes:",
        "",
        "- Five runs per configuration.",
        "- Two-sided Wilcoxon signed-rank tests.",
        "- Holm correction at alpha = 0.05.",
        "- Inferential tests are exploratory.",
        "- Threshold attainment is not statistical proof.",
        "- Non-significance does not establish equivalence.",
        "- Results are conditional on the fixed dataset split.",
    ])

    md_path.write_text(
        "\n".join(lines) + "\n",
        encoding="utf-8",
    )

    print("\n" + "=" * 70)
    print("HYPOTHESIS ANALYSIS RESULTS")
    print("=" * 70)

    for h in hypotheses:

        print(
            f"\n{h['research_question']}: "
            f"{h['dimension']}"
        )

        print(f"Threshold: {h['threshold']}")
        print(f"Observed: {h['observed']:.6f}")

        print(
            "Wilcoxon statistic:",
            h["test"]["statistic"]
        )

        print(
            "Raw p-value:",
            h["test"]["p_value"]
        )

        print(
            "Holm-adjusted p-value:",
            h["test"]["holm_p_value"]
        )

        print(
            "Descriptive outcome:",
            h["descriptive_outcome"]
        )

        print(
            "Inferential outcome:",
            h["inferential_outcome"]
        )

    print("\n" + "=" * 70)
    print("Statistical analysis completed.")
    print("Original experimental results preserved.")
    print("Model retraining: Not performed")
    print("Results saved to:")
    print(json_path)
    print(csv_path)
    print(md_path)
    print("=" * 70)


if __name__ == "__main__":
    main()
