
"""
MAC5043 Final Case Study
Phase 8: Final comparative research tables.

Generates seven report-ready tables from verified
comparative experimental results.

Original training and controlled retraining
statistics are kept separate.

All generated tables contain aggregate statistics.
Public release remains conditional.
"""

import csv
import json
import math
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
TABLES = RESULTS / "tables_35_runs"

INPUT = RESULTS / "comparative_summary_35_runs.json"

TABLES.mkdir(parents=True, exist_ok=True)

GENERATED = []

EXPECTED_NAMES = [
    "Random Forest",
    "Matched Neural Network",
    "DP-SGD (epsilon=1)",
    "DP-SGD (epsilon=3)",
    "DP-SGD (epsilon=5)",
    "DP-SGD (epsilon=10)",
    "FedAvg",
]

METRICS = [
    ("accuracy", "Accuracy"),
    ("roc_auc", "ROC-AUC"),
    ("precision", "Precision"),
    ("recall", "Recall"),
    ("f1", "F1-score"),
]


def load_results():

    if not INPUT.is_file():
        raise FileNotFoundError(INPUT)

    data = json.loads(
        INPUT.read_text(encoding="utf-8-sig")
    )

    assert data["number_of_configurations"] == 7
    assert data["original_training_runs"] == 35
    assert data["controlled_retraining_runs"] == 35
    assert data["model_seeds"] == [42, 43, 44, 45, 46]
    assert data["split_seed"] == 42
    assert data["attack_seed"] == 42
    assert data["mia_statistics_formal_dp"] is False

    groups = data["groups"]

    assert len(groups) == 7

    assert [
        group["configuration"]
        for group in groups
    ] == EXPECTED_NAMES

    for group in groups:

        assert group["number_of_runs"] == 5

        for source in [
            "original_training",
            "controlled_retraining",
        ]:

            for split in ["validation", "test"]:

                for metric, _ in METRICS:

                    values = group[source][split][metric]

                    assert math.isfinite(values["mean"])
                    assert math.isfinite(values["std_dev"])
                    assert 0 <= values["mean"] <= 1
                    assert values["std_dev"] >= 0

        attack = group[
            "membership_inference"
        ]["attack_roc_auc"]

        assert 0 <= attack["mean"] <= 1
        assert attack["std_dev"] >= 0

        print(
            f"{group['configuration']}: "
            "table data verification PASSED"
        )

    return data


def mean_sd(values, digits=4):

    mean_value = values["mean"]
    sd_value = values["std_dev"]

    assert math.isfinite(mean_value)
    assert math.isfinite(sd_value)
    assert sd_value >= 0

    return (
        f"{mean_value:.{digits}f} "
        f"± {sd_value:.{digits}f}"
    )


def save_table(filename, title, rows, note):

    assert len(rows) > 0

    headers = list(rows[0].keys())

    assert all(
        list(row.keys()) == headers
        for row in rows
    )

    csv_path = TABLES / f"{filename}.csv"
    md_path = TABLES / f"{filename}.md"

    with csv_path.open(
        "w",
        newline="",
        encoding="utf-8-sig",
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=headers,
        )

        writer.writeheader()
        writer.writerows(rows)

    lines = [
        f"# {title}",
        "",
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join(
            ["---"] * len(headers)
        ) + " |",
    ]

    for row in rows:

        values = [
            str(row[header])
            for header in headers
        ]

        lines.append(
            "| " + " | ".join(values) + " |"
        )

    lines.extend([
        "",
        f"**Note:** {note}",
        "",
    ])

    md_path.write_text(
        "\n".join(lines),
        encoding="utf-8",
    )

    assert csv_path.is_file()
    assert md_path.is_file()

    assert csv_path.stat().st_size > 0
    assert md_path.stat().st_size > 0

    with csv_path.open(
        encoding="utf-8-sig",
        newline="",
    ) as file:

        exported_rows = list(
            csv.DictReader(file)
        )

    assert len(exported_rows) == len(rows)

    GENERATED.extend([csv_path, md_path])

    print(f"Generated: {csv_path.name}")
    print(f"Generated: {md_path.name}")
    print(f"Data rows: {len(rows)}")
    print()


# ------------------------------------------------------------
# Table 01: Experimental configuration
# ------------------------------------------------------------

def table_experimental_configuration(groups):

    rows = []

    for group in groups:

        name = group["configuration"]
        epsilon = group["target_epsilon"]

        if epsilon is not None:

            mechanism = "DP-SGD"
            accounting = "RDP accounting"
            budget = str(epsilon)

        elif name == "FedAvg":

            mechanism = "Federated learning"
            accounting = "No formal DP"
            budget = "N/A"

        else:

            mechanism = "Centralised non-private"
            accounting = "No formal DP"
            budget = "N/A"

        rows.append({
            "Configuration": name,
            "Experiments": ", ".join(
                group["run_ids"]
            ),
            "Runs": group["number_of_runs"],
            "Model seeds": "42, 43, 44, 45, 46",
            "Split seed": 42,
            "Privacy mechanism": mechanism,
            "Privacy accounting": accounting,
            "Target epsilon": budget,
        })

    save_table(
        "01_experimental_configuration",
        "Table 1. Experimental Configuration",
        rows,
        "OULAD Day 0-60 dataset. "
        "23,977 student records, including 16,783 "
        "training, 3,597 validation and 3,597 test records. "
        "All configurations use five model seeds.",
    )


# ------------------------------------------------------------
# Table 02: Original predictive performance
# ------------------------------------------------------------

def table_predictive_performance(groups):

    rows = []

    for group in groups:

        test = group[
            "original_training"
        ]["test"]

        row = {
            "Configuration": group["configuration"]
        }

        for metric, label in METRICS:

            row[label] = mean_sd(
                test[metric]
            )

        rows.append(row)

    save_table(
        "02_predictive_performance",
        "Table 2. Original Predictive Performance",
        rows,
        "Original training test results. "
        "Values are mean ± sample standard deviation "
        "across five model seeds.",
    )


# ------------------------------------------------------------
# Table 03: Membership inference evaluation
# ------------------------------------------------------------

def table_membership_inference(groups):

    rows = []

    for group in groups:

        mia = group["membership_inference"]

        rows.append({
            "Configuration": group["configuration"],
            "Member mean loss": mean_sd(
                mia["member_mean_loss"]
            ),
            "Non-member mean loss": mean_sd(
                mia["non_member_mean_loss"]
            ),
            "Loss gap": mean_sd(
                mia["loss_gap"]
            ),
            "Attack ROC-AUC": mean_sd(
                mia["attack_roc_auc"],
                digits=6,
            ),
            "Formal DP accounting": (
                "DP-SGD only"
                if group["target_epsilon"] is not None
                else "Not provided"
            ),
        })

    save_table(
        "03_membership_inference",
        "Table 3. Membership Inference Evaluation",
        rows,
        "Phase 7 controlled retraining. "
        "Each evaluation uses 3,597 members and "
        "3,597 non-members. Chance-level attack "
        "ROC-AUC is 0.5. Near-chance results do not "
        "establish formal privacy. MIA statistics "
        "are not themselves formally DP.",
    )


# ------------------------------------------------------------
# Table 04: Differential privacy accounting
# ------------------------------------------------------------

def table_privacy_accounting(groups):

    rows = []

    for group in groups:

        target = group["target_epsilon"]

        if target is None:
            continue

        achieved = group[
            "achieved_epsilon"
        ]["mean"]

        retraining = group[
            "mia_retraining_achieved_epsilon"
        ]["mean"]

        assert 0 < achieved <= target
        assert 0 < retraining <= target

        rows.append({
            "Target epsilon": target,
            "Original achieved epsilon": (
                f"{achieved:.6f}"
            ),
            "Retraining achieved epsilon": (
                f"{retraining:.6f}"
            ),
            "Delta": (
                f"{group['delta']:.0e}"
            ),
            "Noise multiplier": (
                f"{group['noise_multiplier']['mean']:.6f}"
            ),
            "Accountant": "RDP",
            "Privacy unit": "Student",
            "Budget comparison": "PASSED",
        })

    assert len(rows) == 4

    save_table(
        "04_privacy_accounting",
        "Table 4. Differential Privacy Accounting",
        rows,
        "Reported mean achieved epsilon values "
        "are compared against their targets. "
        "Individual-run verification was performed "
        "during earlier experimental phases. "
        "Accounting applies per training mechanism "
        "under the stated fixed-partition assumptions, "
        "not cumulatively across all releases.",
    )


# ------------------------------------------------------------
# Table 05: Computational performance
# ------------------------------------------------------------

def table_computational_performance(groups):

    rows = []

    for group in groups:

        original = group["original_training"]
        retraining = group["controlled_retraining"]
        comparison = group["comparison"]

        rows.append({
            "Configuration": group["configuration"],
            "Original training (s)": mean_sd(
                original["training_seconds"]
            ),
            "Retraining (s)": mean_sd(
                retraining["training_seconds"]
            ),
            "MIA calculation (s)": mean_sd(
                group["mia_calculation_seconds"],
                digits=6,
            ),
            "Original runtime ratio vs NN": (
                f"{comparison['training_time_ratio_vs_nn']:.4f}"
            ),
        })

    save_table(
        "05_computational_performance",
        "Table 5. Computational Performance",
        rows,
        "Mean ± sample standard deviation, n = 5. "
        "Original training and retraining are "
        "reported separately. Runtime ratios use "
        "original training measurements. FedAvg "
        "is a local simulation and does not include "
        "real distributed network costs.",
    )


# ------------------------------------------------------------
# Table 06: Predictive utility retention
# ------------------------------------------------------------

def table_utility_retention(groups):

    rows = []

    for group in groups:

        comparison = group["comparison"]

        rows.append({
            "Configuration": group["configuration"],
            "ROC-AUC retention (%)": (
                f"{comparison['auc_retention_percent_vs_nn']:.2f}"
            ),
            "F1 retention (%)": (
                f"{comparison['f1_retention_percent_vs_nn']:.2f}"
            ),
        })

    save_table(
        "06_utility_retention",
        "Table 6. Predictive Utility Retention",
        rows,
        "Original mean test metrics divided by the "
        "corresponding matched Neural Network mean "
        "and multiplied by 100. Values above 100% "
        "indicate higher reference-relative utility. "
        "These ratios are descriptive statistics.",
    )


# ------------------------------------------------------------
# Table 07: Overall privacy-utility comparison
# ------------------------------------------------------------

def table_privacy_utility(groups):

    rows = []

    for group in groups:

        test = group[
            "controlled_retraining"
        ]["test"]

        mia = group["membership_inference"]

        achieved = group[
            "mia_retraining_achieved_epsilon"
        ]

        if achieved is not None:

            epsilon = (
                f"{achieved['mean']:.6f}"
            )

        else:

            epsilon = "N/A"

        rows.append({
            "Configuration": group["configuration"],
            "Test accuracy": mean_sd(
                test["accuracy"]
            ),
            "Predictive ROC-AUC": mean_sd(
                test["roc_auc"]
            ),
            "F1-score": mean_sd(
                test["f1"]
            ),
            "MIA attack ROC-AUC": mean_sd(
                mia["attack_roc_auc"],
                digits=6,
            ),
            "Achieved epsilon": epsilon,
        })

    save_table(
        "07_privacy_utility_comparison",
        "Table 7. Overall Privacy-Utility Comparison",
        rows,
        "Predictive utility and membership inference "
        "measurements are taken from the same "
        "Phase 7 controlled retraining experiments. "
        "Mean ± sample standard deviation, n = 5. "
        "Random Forest, Neural Network and FedAvg "
        "provide no formal DP guarantee. "
        "The aggregate evaluation statistics "
        "are not formally DP releases.",
    )


def generate_combined_document():

    markdown_files = sorted(
        path
        for path in GENERATED
        if path.suffix == ".md"
    )

    assert len(markdown_files) == 7

    sections = [
        "# MAC5043 Final Comparative Research Tables",
        "",
        "Dataset: Open University Learning Analytics "
        "Dataset (OULAD)",
        "",
        "Observation window: Day 0-60",
        "",
        "Original training experiments: 35",
        "",
        "Controlled retraining experiments: 35",
        "",
        "Model configurations: 7",
        "",
        "Statistics: Mean and sample standard deviation",
        "",
        "---",
        "",
    ]

    for path in markdown_files:

        sections.append(
            path.read_text(encoding="utf-8")
        )

        sections.append("\n---\n")

    sections.extend([
        "## Interpretation limitations",
        "",
        "- Five seeds provide descriptive evidence "
        "rather than statistical significance.",
        "- Original training and controlled retraining "
        "measurements must remain distinguishable.",
        "- Near-chance attack AUC is not proof "
        "of complete privacy.",
        "- FedAvg is a local simulation without "
        "formal differential privacy.",
        "- Privacy accounting is per training run "
        "under stated assumptions.",
        "- Aggregate MIA statistics are not formally DP.",
        "- Public release remains conditional on "
        "disclosure and governance review.",
        "",
    ])

    output = TABLES / "final_research_tables.md"

    output.write_text(
        "\n".join(sections),
        encoding="utf-8",
    )

    assert output.stat().st_size > 0

    GENERATED.append(output)

    print(f"Generated: {output.name}")


def main():

    print("=" * 70)
    print("MAC5043 FINAL CASE STUDY")
    print("PHASE 8: FINAL COMPARATIVE TABLES")
    print("=" * 70)

    print("Input:", INPUT)
    print("Output directory:", TABLES)
    print()

    data = load_results()
    groups = data["groups"]

    print()
    print("Generating research tables...")
    print("-" * 70)

    table_experimental_configuration(groups)
    table_predictive_performance(groups)
    table_membership_inference(groups)
    table_privacy_accounting(groups)
    table_computational_performance(groups)
    table_utility_retention(groups)
    table_privacy_utility(groups)

    generate_combined_document()

    csv_files = [
        path
        for path in GENERATED
        if path.suffix == ".csv"
    ]

    md_files = [
        path
        for path in GENERATED
        if path.suffix == ".md"
    ]

    assert len(csv_files) == 7
    assert len(md_files) == 8
    assert len(GENERATED) == 15

    print()
    print("=" * 70)
    print("TABLE GENERATION VERIFICATION")
    print("=" * 70)

    for path in GENERATED:

        assert path.is_file()
        assert path.stat().st_size > 0

        print(
            f"{path.name}: PASSED "
            f"({path.stat().st_size:,} bytes)"
        )

    print()
    print("Research tables generated: 7")
    print("CSV files: 7")
    print("Individual Markdown tables: 7")
    print("Combined Markdown document: 1")
    print("Total generated files: 15")
    print("Original experimental results preserved.")
    print("All research tables generated successfully.")
    print("Tables saved to:", TABLES)
    print("Public release remains conditional.")
    print("=" * 70)


if __name__ == "__main__":
    main()
