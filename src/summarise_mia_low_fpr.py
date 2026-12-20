"""
MAC5043 supplementary low-FPR analysis.

Summarises 35 supplementary membership inference
evaluations across seven model configurations.

Original experimental results are preserved.
Only aggregate metrics are exported.
"""

import argparse
import csv
import json
import os
import re
from pathlib import Path
from statistics import mean, stdev

import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt


ROOT = Path(__file__).resolve().parent.parent

DATABASE = os.getenv("OULAD_DB", "mac5043_final_reproduction")


def validate_database():
    if not re.fullmatch(r"mac5043_final_reproduction(?:_[a-z0-9_]+)?", DATABASE):
        raise ValueError("Unsafe database name. An isolated reproduction database is required.")
    if len(DATABASE) > 63:
        raise ValueError("Database name exceeds PostgreSQL identifier limit.")


GROUPS = {
    "Random Forest": [
        "E01", "E02", "E03", "E22", "E23"
    ],
    "Matched Neural Network": [
        "E04", "E05", "E06", "E24", "E25"
    ],
    "DP-SGD (epsilon=1)": [
        "E07", "E08", "E09", "E26", "E27"
    ],
    "DP-SGD (epsilon=3)": [
        "E10", "E11", "E12", "E28", "E29"
    ],
    "DP-SGD (epsilon=5)": [
        "E13", "E14", "E15", "E30", "E31"
    ],
    "DP-SGD (epsilon=10)": [
        "E16", "E17", "E18", "E32", "E33"
    ],
    "FedAvg": [
        "E19", "E20", "E21", "E34", "E35"
    ],
}

METRICS = [
    "attack_roc_auc",
    "tpr_at_fpr_1pct",
    "tpr_at_fpr_0_1pct",
]


def describe(values):

    assert len(values) == 5

    return {
        "mean": mean(values),
        "std": stdev(values),
        "min": min(values),
        "max": max(values),
    }


def main():

    parser = argparse.ArgumentParser(
        description="Supplementary low-FPR analysis"
    )

    parser.add_argument(
        "--results-dir",
        type=Path,
        required=False
    )

    parser.add_argument("--output-dir", type=Path, default=ROOT / "results")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    validate_database()
    output_dir = args.output_dir.resolve()
    print("Database:", DATABASE)
    print("Database name validation: PASSED")
    print("Output directory:", output_dir)
    if args.dry_run:
        print("DRY RUN PASSED: configuration only")
        return
    if args.results_dir is None:
        parser.error("--results-dir is required unless --dry-run is used")
    if DATABASE != "mac5043_final_reproduction" and output_dir.is_relative_to(ROOT):
        raise ValueError("Use an output directory outside the repository for a new reproduction database.")

    source = args.results_dir.resolve()

    assert source.is_dir()

    assert not source.is_relative_to(ROOT), (
        "Use the isolated supplementary results directory."
    )

    files = sorted(
        source.glob("E*_mia_*.json")
    )

    assert len(files) == 35

    records = {}

    for path in files:

        result = json.loads(
            path.read_text(encoding="utf-8")
        )

        run_id = result["run_id"]

        assert run_id not in records

        assert result["database"] == DATABASE

        assert result["split_seed"] == 42

        mia = result["membership_inference"]

        assert mia["member_records"] == 3597
        assert mia["non_member_records"] == 3597
        assert mia["total_attack_records"] == 7194
        assert mia["attack_seed"] == 42

        assert all(
            0 <= mia[key] <= 1
            for key in METRICS
        )

        assert (
            mia["tpr_at_fpr_0_1pct"]
            <= mia["tpr_at_fpr_1pct"]
        )

        row = {
            "run_id": run_id,
            "seed": result["random_seed"],
            "attack_roc_auc": mia["attack_roc_auc"],
            "tpr_at_fpr_1pct": mia[
                "tpr_at_fpr_1pct"
            ],
            "tpr_at_fpr_0_1pct": mia[
                "tpr_at_fpr_0_1pct"
            ],
        }

        if "_dp_sgd.json" in path.name:

            assert result["privacy_budget_passed"] is True

            assert result["delta"] == 1e-6

            assert (
                result["achieved_epsilon"]
                <= result["target_epsilon"] + 1e-8
            )

            row["target_epsilon"] = result[
                "target_epsilon"
            ]

            row["achieved_epsilon"] = result[
                "achieved_epsilon"
            ]

        records[run_id] = row

    expected_ids = {
        run_id
        for ids in GROUPS.values()
        for run_id in ids
    }

    assert set(records) == expected_ids

    summary = {}

    print("=" * 60)
    print("SUPPLEMENTARY LOW-FPR ANALYSIS")
    print("=" * 60)

    for group, run_ids in GROUPS.items():

        rows = [
            records[run_id]
            for run_id in run_ids
        ]

        assert sorted(
            row["seed"] for row in rows
        ) == [42, 43, 44, 45, 46]

        if group.startswith("DP-SGD"):

            epsilon = float(
                group.split("epsilon=")[1]
                .rstrip(")")
            )

            assert all(
                row["target_epsilon"] == epsilon
                for row in rows
            )

        summary[group] = {
            "runs": 5,
            "run_ids": run_ids,
            "seeds": [42, 43, 44, 45, 46],
        }

        for metric in METRICS:

            summary[group][metric] = describe([
                row[metric]
                for row in rows
            ])

        print("\nConfiguration:", group)

        for metric in METRICS:

            item = summary[group][metric]

            print(
                f"{metric}: "
                f"{item['mean']:.6f} "
                f"+/- {item['std']:.6f}"
            )

    json_path = (
        output_dir
        / "mia_low_fpr_summary.json"
    )

    csv_path = (
        output_dir
        / "tables_35_runs"
        / "12_membership_inference_low_fpr.csv"
    )

    md_path = (
        output_dir
        / "tables_35_runs"
        / "12_membership_inference_low_fpr.md"
    )

    figure_path = (
        output_dir
        / "figures_35_runs"
        / "09_membership_inference_low_fpr.png"
    )

    for path in (
        json_path,
        csv_path,
        md_path,
        figure_path
    ):

        assert not path.exists(), (
            f"Refusing to overwrite: {path}"
        )

        path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

    output = {
        "evaluation_type": (
            "Supplementary controlled retraining"
        ),
        "completed_runs": 35,
        "configurations": 7,
        "seeds_per_configuration": 5,
        "member_records_per_run": 3597,
        "non_member_records_per_run": 3597,
        "attack_method": "Loss-based MIA",
        "low_fpr_limits": [0.01, 0.001],
        "summary_statistics": (
            "Mean and sample standard deviation"
        ),
        "original_experiments_replaced": False,
        "mia_statistics_formal_dp": False,
        "groups": summary,
        "runs": [
            records[key]
            for key in sorted(records)
        ],
        "limitations": [
            "Supplementary controlled retraining.",
            "DP-SGD results may vary because of privacy noise.",
            "Low-FPR values are empirical operating points.",
            "No independently calibrated attack threshold.",
            "The 0.1% FPR limit permits only three false positives.",
            "Near-chance attacks do not establish formal privacy.",
            "Per-run DP accounting is not cumulative privacy accounting.",
        ],
    }

    with json_path.open(
        "x",
        encoding="utf-8"
    ) as file:

        json.dump(
            output,
            file,
            indent=2
        )

    with csv_path.open(
        "x",
        encoding="utf-8",
        newline=""
    ) as file:

        columns = [
            "configuration",
            "runs",
            "attack_roc_auc_mean",
            "attack_roc_auc_std",
            "tpr_at_fpr_1pct_mean",
            "tpr_at_fpr_1pct_std",
            "tpr_at_fpr_0_1pct_mean",
            "tpr_at_fpr_0_1pct_std",
        ]

        writer = csv.DictWriter(
            file,
            fieldnames=columns
        )

        writer.writeheader()

        for name, item in summary.items():

            row = {
                "configuration": name,
                "runs": item["runs"],
            }

            for metric in METRICS:

                row[f"{metric}_mean"] = (
                    item[metric]["mean"]
                )

                row[f"{metric}_std"] = (
                    item[metric]["std"]
                )

            writer.writerow(row)

    def formatted(item, scale=1):

        return (
            f"{item['mean'] * scale:.6f}"
            f" +/- "
            f"{item['std'] * scale:.6f}"
        )

    lines = [
        "# Supplementary Membership Inference at Low FPR",
        "",
        "| Configuration | Runs | Attack ROC-AUC | "
        "TPR at 1% FPR (%) | TPR at 0.1% FPR (%) |",
        "|---|---:|---:|---:|---:|",
    ]

    for name, item in summary.items():

        lines.append(
            f"| {name} | 5 | "
            f"{formatted(item['attack_roc_auc'])} | "
            f"{formatted(item['tpr_at_fpr_1pct'], 100)} | "
            f"{formatted(item['tpr_at_fpr_0_1pct'], 100)} |"
        )

    lines.extend([
        "",
        "Values are mean +/- sample standard deviation.",
        "",
        "Results are supplementary controlled retraining "
        "and do not replace the original MIA experiments.",
        "",
        "Low-FPR values are empirical and do not "
        "establish formal privacy guarantees.",
    ])

    with md_path.open(
        "x",
        encoding="utf-8"
    ) as file:

        file.write("\n".join(lines) + "\n")

    labels = [
        "RF",
        "NN",
        "DP e=1",
        "DP e=3",
        "DP e=5",
        "DP e=10",
        "FedAvg",
    ]

    colors = [
        "#64748b",
        "#94a3b8",
        "#2563eb",
        "#2563eb",
        "#2563eb",
        "#2563eb",
        "#059669",
    ]

    fig, axes = plt.subplots(
        1,
        2,
        figsize=(13, 5.5)
    )

    plot_settings = [
        (
            "tpr_at_fpr_1pct",
            "True-positive rate at 1% FPR",
            1.0
        ),
        (
            "tpr_at_fpr_0_1pct",
            "True-positive rate at 0.1% FPR",
            0.1
        ),
    ]

    for ax, settings in zip(
        axes,
        plot_settings
    ):

        metric, title, reference = settings

        values = [
            item[metric]["mean"] * 100
            for item in summary.values()
        ]

        deviations = [
            item[metric]["std"] * 100
            for item in summary.values()
        ]

        ax.bar(
            labels,
            values,
            yerr=deviations,
            capsize=4,
            color=colors
        )

        ax.axhline(
            reference,
            color="#475569",
            linestyle="--",
            linewidth=1,
            label="Nominal random ROC diagonal"
        )

        ax.set_title(title)
        ax.set_ylabel("True-positive rate (%)")
        ax.tick_params(axis="x", rotation=30)
        ax.set_ylim(bottom=0)
        ax.grid(axis="y", alpha=0.2)
        ax.set_axisbelow(True)
        ax.legend(fontsize=8)

    fig.suptitle(
        "Supplementary Membership Inference Evaluation"
        "\nMean +/- SD across five seeds"
    )

    fig.tight_layout()

    with figure_path.open("xb") as figure_file:
        fig.savefig(figure_file, format="png", dpi=300, bbox_inches="tight")

    plt.close(fig)

    print("\n" + "=" * 60)
    print("Result files verified: 35/35")
    print("Configuration groups verified: 7/7")
    print("Seed consistency: PASSED")

    for path in (
        json_path,
        csv_path,
        md_path,
        figure_path
    ):

        print(
            "Created:",
            path.relative_to(output_dir)
        )

    print("FINAL SUPPLEMENTARY ANALYSIS: PASSED")
    print("=" * 60)


if __name__ == "__main__":
    main()
