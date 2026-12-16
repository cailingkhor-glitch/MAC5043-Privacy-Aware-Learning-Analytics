
"""
MAC5043 Final Case Study
Phase 8: Research figure generation.

Generates eight research figures using verified
comparative experimental results.

Original training and controlled retraining
results are kept methodologically separate.

Error bars represent sample standard deviation
across five model seeds.

All figures are exported as 300 DPI PNG images.
"""

import json
import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np


ROOT = Path(__file__).resolve().parents[1]

RESULTS = ROOT / "results"
FIGURES = RESULTS / "figures_35_runs"

FIGURES.mkdir(parents=True, exist_ok=True)

INPUT = RESULTS / "comparative_summary_35_runs.json"


LABELS = [
    "Random\nForest",
    "Neural\nNetwork",
    "DP-SGD\nε = 1",
    "DP-SGD\nε = 3",
    "DP-SGD\nε = 5",
    "DP-SGD\nε = 10",
    "FedAvg",
]

SHORT_LABELS = [
    "RF",
    "NN",
    "DP ε=1",
    "DP ε=3",
    "DP ε=5",
    "DP ε=10",
    "FedAvg",
]

COLORS = [
    "#64748B",
    "#2563EB",
    "#0F766E",
    "#0D9488",
    "#14B8A6",
    "#2DD4BF",
    "#7C3AED",
]

EXPECTED_NAMES = [
    "Random Forest",
    "Matched Neural Network",
    "DP-SGD (epsilon=1)",
    "DP-SGD (epsilon=3)",
    "DP-SGD (epsilon=5)",
    "DP-SGD (epsilon=10)",
    "FedAvg",
]

GENERATED = []


plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 11,
    "axes.titlesize": 15,
    "axes.titleweight": "bold",
    "axes.labelsize": 11,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.axisbelow": True,
    "legend.fontsize": 10,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
})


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
    assert data["chance_reference"] == 0.5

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

            for metric in [
                "accuracy",
                "roc_auc",
                "precision",
                "recall",
                "f1",
            ]:

                values = group[source]["test"][metric]

                assert math.isfinite(values["mean"])
                assert math.isfinite(values["std_dev"])

                assert 0 <= values["mean"] <= 1
                assert values["std_dev"] >= 0

        attack = group[
            "membership_inference"
        ]["attack_roc_auc"]

        assert 0 <= attack["mean"] <= 1
        assert attack["std_dev"] >= 0

        if group["target_epsilon"] is not None:

            assert (
                0
                < group["achieved_epsilon"]["mean"]
                <= group["target_epsilon"]
            )

        print(
            f"{group['configuration']}: "
            "figure data verification PASSED"
        )

    return data


def create_figure(figsize=(11, 6)):

    fig, ax = plt.subplots(figsize=figsize)

    ax.grid(
        axis="y",
        linestyle="--",
        alpha=0.25
    )

    return fig, ax


def add_note(fig, note):

    fig.text(
        0.5,
        0.015,
        note,
        ha="center",
        fontsize=9,
        color="#475569",
        wrap=True,
    )


def save_figure(fig, filename, note):

    add_note(fig, note)

    fig.tight_layout(
        rect=[0, 0.06, 1, 1]
    )

    output = FIGURES / filename

    fig.savefig(
        output,
        dpi=300,
        bbox_inches="tight",
        facecolor="white",
    )

    plt.close(fig)

    assert output.is_file()
    assert output.stat().st_size > 0

    GENERATED.append(output)

    print(f"Generated: {filename}")


def metric_values(
    groups,
    metric,
    source="original_training",
):

    means = [
        group[source]["test"][metric]["mean"]
        for group in groups
    ]

    errors = [
        group[source]["test"][metric]["std_dev"]
        for group in groups
    ]

    return means, errors


# ------------------------------------------------------------
# Figure 01: Original predictive performance
# ------------------------------------------------------------

def figure_predictive_performance(groups):

    fig, ax = create_figure((13, 6.5))

    x = np.arange(len(groups))

    metrics = [
        ("accuracy", "Accuracy", "#2563EB"),
        ("roc_auc", "ROC-AUC", "#0D9488"),
        ("f1", "F1-score", "#7C3AED"),
        ("recall", "Recall", "#D97706"),
    ]

    width = 0.19

    for index, (metric, label, color) in enumerate(
        metrics
    ):

        means, errors = metric_values(
            groups, metric
        )

        offset = (
            index - (len(metrics) - 1) / 2
        ) * width

        ax.bar(
            x + offset,
            means,
            width,
            yerr=errors,
            capsize=3,
            label=label,
            color=color,
            alpha=0.9,
        )

    ax.set_title(
        "Predictive Performance Across Model Configurations"
    )

    ax.set_ylabel("Test metric score")

    ax.set_xticks(x, LABELS)

    ax.set_ylim(0, 1.02)

    ax.legend(
        loc="upper center",
        ncol=4,
    )

    save_figure(
        fig,
        "01_predictive_performance.png",
        "Original training experiments. "
        "Mean ± sample SD across five model seeds.",
    )


# ------------------------------------------------------------
# Figure 02: Membership inference attack ROC-AUC
# ------------------------------------------------------------

def figure_membership_inference(groups):

    fig, ax = create_figure((11, 6))

    x = np.arange(len(groups))

    means = [
        group["membership_inference"][
            "attack_roc_auc"
        ]["mean"]
        for group in groups
    ]

    errors = [
        group["membership_inference"][
            "attack_roc_auc"
        ]["std_dev"]
        for group in groups
    ]

    bars = ax.bar(
        x,
        means,
        yerr=errors,
        capsize=5,
        color=COLORS,
        width=0.65,
    )

    ax.axhline(
        0.5,
        linestyle="--",
        color="#DC2626",
        linewidth=1.5,
        label="Chance-level reference (0.5)",
    )

    ax.bar_label(
        bars,
        labels=[f"{value:.4f}" for value in means],
        padding=8,
        fontsize=10,
    )

    ax.set_title(
        "Empirical Membership Inference Risk"
    )

    ax.set_ylabel("Attack ROC-AUC")
    ax.set_xticks(x, LABELS)
    ax.set_ylim(0, 1.02)
    ax.legend(loc="upper right")

    save_figure(
        fig,
        "02_membership_inference.png",
        "Loss-based membership inference on controlled "
        "retraining runs. Mean ± sample SD, n = 5. "
        "Near-chance AUC does not establish formal privacy.",
    )


# ------------------------------------------------------------
# Figure 03: Epsilon versus predictive utility
# ------------------------------------------------------------

def figure_epsilon_vs_utility(groups):

    dp_groups = [
        group
        for group in groups
        if group["target_epsilon"] is not None
    ]

    epsilons = [
        group["target_epsilon"]
        for group in dp_groups
    ]

    assert epsilons == [1, 3, 5, 10]

    fig, ax = create_figure((10, 6))

    metrics = [
        ("accuracy", "Accuracy", "#2563EB", "o"),
        ("roc_auc", "ROC-AUC", "#0D9488", "s"),
        ("f1", "F1-score", "#7C3AED", "^"),
        ("recall", "Recall", "#D97706", "D"),
    ]

    for metric, label, color, marker in metrics:

        means, errors = metric_values(
            dp_groups,
            metric,
        )

        ax.errorbar(
            epsilons,
            means,
            yerr=errors,
            marker=marker,
            color=color,
            linewidth=2,
            markersize=7,
            capsize=4,
            label=label,
        )

    nn_auc = groups[1][
        "original_training"
    ]["test"]["roc_auc"]["mean"]

    ax.axhline(
        nn_auc,
        linestyle="--",
        color="#64748B",
        label="Neural Network reference ROC-AUC",
    )

    ax.set_title(
        "Differential Privacy Budget and Predictive Utility"
    )

    ax.set_xlabel("Target privacy budget (epsilon)")
    ax.set_ylabel("Test metric score")
    ax.set_xticks(epsilons)
    ax.set_ylim(0, 1)
    ax.legend(loc="lower right")

    save_figure(
        fig,
        "03_epsilon_vs_utility.png",
        "Original DP-SGD training results. "
        "Delta = 10^-6. Mean ± sample SD, n = 5. "
        "Lower epsilon indicates a tighter privacy budget.",
    )


# ------------------------------------------------------------
# Figure 04: Privacy-utility trade-off
# ------------------------------------------------------------

def figure_privacy_utility(groups):
    fig, ax = create_figure((12, 7.5))
    markers = ["o", "s", "^", "D", "v", "P", "X"]

    def plot_points(axis, start=0):
        for index in range(start, len(groups)):
            group = groups[index]
            attack = group["membership_inference"]["attack_roc_auc"]
            utility = group["controlled_retraining"]["test"]["roc_auc"]
            axis.errorbar(
                attack["mean"], utility["mean"],
                xerr=attack["std_dev"], yerr=utility["std_dev"],
                fmt=markers[index], markersize=7 if start else 8,
                capsize=3, color=COLORS[index],
                label=SHORT_LABELS[index],
            )

    plot_points(ax)
    ax.axvline(0.5, linestyle="--", color="#DC2626",
               alpha=0.8, label="Chance-level attack AUC")
    ax.set_title("Empirical Privacy–Utility Trade-off")
    ax.set_xlabel("Membership inference attack ROC-AUC")
    ax.set_ylabel("Predictive test ROC-AUC")
    ax.set_xlim(0.48, 0.91)
    ax.set_ylim(0.69, 0.79)

    # Preserve the full comparison while magnifying the near-chance region.
    inset = ax.inset_axes([0.24, 0.43, 0.45, 0.49])
    plot_points(inset, start=1)
    inset.axvline(0.5, linestyle="--", color="#DC2626", linewidth=1)
    inset.set_xlim(0.499, 0.527)
    inset.set_ylim(0.710, 0.753)
    inset.set_title("Zoom: Near-chance configurations", fontsize=10)
    inset.tick_params(labelsize=8)
    inset.grid(linestyle="--", alpha=0.2)
    inset.spines["top"].set_visible(True)
    inset.spines["right"].set_visible(True)
    ax.indicate_inset_zoom(inset, edgecolor="#64748B", alpha=0.6)
    ax.legend(loc="lower right", ncol=2, fontsize=9)

    save_figure(
        fig, "04_privacy_utility_tradeoff.png",
        "Both axes use Phase 7 controlled retraining results. "
        "Error bars represent sample SD, n = 5. "
        "Higher utility and attack AUC near chance are desirable.",
    )


# ------------------------------------------------------------
# Figure 05: Training time comparison
# ------------------------------------------------------------

def figure_training_time(groups):

    fig, ax = create_figure((11, 6))

    x = np.arange(len(groups))

    means = [
        group["original_training"][
            "training_seconds"
        ]["mean"]
        for group in groups
    ]

    errors = [
        group["original_training"][
            "training_seconds"
        ]["std_dev"]
        for group in groups
    ]

    bars = ax.bar(
        x,
        means,
        yerr=errors,
        capsize=5,
        color=COLORS,
        width=0.65,
    )

    ax.bar_label(
        bars,
        labels=[f"{value:.2f}s" for value in means],
        padding=9,
    )

    ax.set_title(
        "Computational Performance: Training Time"
    )

    ax.set_ylabel("Training time (seconds)")
    ax.set_xticks(x, LABELS)
    ax.set_ylim(
        0,
        max(
            mean + error
            for mean, error in zip(means, errors)
        ) * 1.2,
    )

    save_figure(
        fig,
        "05_training_time.png",
        "Original local training experiments. "
        "Mean ± sample SD, n = 5. "
        "FedAvg timings do not include real network costs.",
    )


# ------------------------------------------------------------
# Figure 06: FedAvg convergence
# ------------------------------------------------------------

def figure_fedavg_convergence(data):

    history = data["fedavg_round_history"]

    assert len(history) == 10

    rounds = []
    means = []
    errors = []

    for item in history:

        round_id = item["round"]

        # Support the existing round-summary structure.
        if "weighted_local_training_loss" in item:

            values = item[
                "weighted_local_training_loss"
            ]

        elif "weighted_local_loss" in item:

            values = item[
                "weighted_local_loss"
            ]

        elif "mean_loss" in item:

            values = {
                "mean": item["mean_loss"],
                "std_dev": item["std_dev"],
            }

        elif "loss" in item:

            values = item["loss"]

        elif "mean" in item:

            values = item

        else:

            raise KeyError(
                "FedAvg round loss field not found: "
                + str(list(item.keys()))
            )

        rounds.append(round_id)
        means.append(values["mean"])

        if "std_dev" in values:
            errors.append(values["std_dev"])
        else:
            errors.append(values["std"])

    assert rounds == list(range(1, 11))

    means = np.asarray(means)
    errors = np.asarray(errors)

    fig, ax = create_figure((10, 6))

    ax.plot(
        rounds,
        means,
        marker="o",
        linewidth=2.5,
        markersize=7,
        color="#7C3AED",
        label="Mean weighted local loss",
    )

    ax.fill_between(
        rounds,
        means - errors,
        means + errors,
        alpha=0.18,
        color="#7C3AED",
        label="± sample SD",
    )

    ax.set_title(
        "Federated Learning Training Convergence"
    )

    ax.set_xlabel("Communication round")
    ax.set_ylabel("Weighted local training loss")
    ax.set_xticks(rounds)

    ax.annotate(
        f"Initial: {means[0]:.4f}",
        (rounds[0], means[0]),
        xytext=(12, 10),
        textcoords="offset points",
    )

    ax.annotate(
        f"Final: {means[-1]:.4f}",
        (rounds[-1], means[-1]),
        xytext=(-85, 15),
        textcoords="offset points",
    )

    ax.legend()

    save_figure(
        fig,
        "06_fedavg_convergence.png",
        "Five simulated clients, ten communication rounds "
        "and three local epochs. "
        "Original FedAvg experiments, n = 5.",
    )


# ------------------------------------------------------------
# Figure 07: Target versus achieved privacy budget
# ------------------------------------------------------------

def figure_privacy_budget(groups):

    dp_groups = [
        group
        for group in groups
        if group["target_epsilon"] is not None
    ]

    targets = [
        group["target_epsilon"]
        for group in dp_groups
    ]

    achieved = [
        group["achieved_epsilon"]["mean"]
        for group in dp_groups
    ]

    errors = [
        group["achieved_epsilon"]["std_dev"]
        for group in dp_groups
    ]

    assert all(
        0 < actual <= target
        for actual, target in zip(
            achieved, targets
        )
    )

    fig, ax = create_figure((10, 6))

    x = np.arange(len(targets))
    width = 0.34

    target_bars = ax.bar(
        x - width / 2,
        targets,
        width,
        label="Target epsilon",
        color="#94A3B8",
    )

    achieved_bars = ax.bar(
        x + width / 2,
        achieved,
        width,
        yerr=errors,
        capsize=4,
        label="Achieved epsilon",
        color="#0D9488",
    )

    ax.bar_label(
        target_bars,
        fmt="%.0f",
        padding=4,
    )

    ax.bar_label(
        achieved_bars,
        fmt="%.6f",
        padding=4,
        fontsize=9,
    )

    ax.set_title(
        "Differential Privacy Budget Verification"
    )

    ax.set_xlabel("DP-SGD configuration")
    ax.set_ylabel("Epsilon")
    ax.set_xticks(
        x,
        [f"ε = {target}" for target in targets],
    )

    ax.set_ylim(0, 12)
    ax.legend()

    save_figure(
        fig,
        "07_privacy_budget.png",
        "Original DP-SGD experiments. Delta = 10^-6. "
        "Reported accounting applies per training run, "
        "not cumulatively across all released outputs.",
    )


# ------------------------------------------------------------
# Figure 08: Predictive utility retention
# ------------------------------------------------------------

def figure_utility_retention(groups):
    fig, ax = create_figure((12, 6.5))
    x = np.arange(len(groups))
    width = 0.34

    auc_retention = [g["comparison"]["auc_retention_percent_vs_nn"] for g in groups]
    f1_retention = [g["comparison"]["f1_retention_percent_vs_nn"] for g in groups]

    auc_bars = ax.bar(x - width / 2, auc_retention, width,
                      label="ROC-AUC retention", color="#2563EB")
    f1_bars = ax.bar(x + width / 2, f1_retention, width,
                     label="F1-score retention", color="#0D9488")
    ax.axhline(100, linestyle="--", color="#64748B", linewidth=1.4,
               label="Neural Network reference (100%)")

    # Keep labels clear of the 100% reference line.
    for bars in (auc_bars, f1_bars):
        for bar in bars:
            height = bar.get_height()
            label_y = height + 1.2
            if 95 <= height <= 101:
                label_y = 102.0
            ax.text(bar.get_x() + bar.get_width() / 2, label_y,
                    f"{height:.1f}%", ha="center", va="bottom", fontsize=9)

    ax.set_title("Predictive Utility Retention Relative to Neural Network")
    ax.set_ylabel("Metric retention (%)")
    ax.set_xticks(x, LABELS)
    ax.set_ylim(0, max(125, max(auc_retention + f1_retention) + 20))
    ax.legend(loc="upper center", ncol=3, fontsize=9, frameon=False)

    save_figure(
        fig, "08_utility_retention.png",
        "Ratios of original mean test metrics to the "
        "matched Neural Network reference. "
        "Values above 100% indicate higher reference-relative utility.",
    )


# ------------------------------------------------------------
# Main execution
# ------------------------------------------------------------

def main():

    print("=" * 65)
    print("MAC5043 FINAL CASE STUDY")
    print("PHASE 8: RESEARCH FIGURE GENERATION")
    print("=" * 65)

    print("Input:", INPUT)
    print("Output directory:", FIGURES)
    print("Matplotlib version:", matplotlib.__version__)
    print("Export resolution: 300 DPI")
    print()

    data = load_results()
    groups = data["groups"]

    print()
    print("Generating research figures...")
    print("-" * 65)

    figure_predictive_performance(groups)
    figure_membership_inference(groups)
    figure_epsilon_vs_utility(groups)
    figure_privacy_utility(groups)
    figure_training_time(groups)
    figure_fedavg_convergence(data)
    figure_privacy_budget(groups)
    figure_utility_retention(groups)

    assert len(GENERATED) == 8

    print()
    print("=" * 65)
    print("FIGURE GENERATION VERIFICATION")
    print("=" * 65)

    for path in GENERATED:

        assert path.exists()
        assert path.stat().st_size > 0

        print(
            f"{path.name}: PASSED "
            f"({path.stat().st_size:,} bytes)"
        )

    print()
    print("Total figures generated:", len(GENERATED))
    print("Image format: PNG")
    print("Resolution: 300 DPI")
    print("Original input results preserved.")
    print("All eight research figures generated successfully.")
    print("Figures saved to:", FIGURES)
    print("Public release remains conditional.")
    print("=" * 65)


if __name__ == "__main__":
    main()
