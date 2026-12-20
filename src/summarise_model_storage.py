"""
MAC5043 Phase 5 supplementary model storage comparison.

Reads aggregate storage measurements from an isolated
private workspace and generates a CSV table, Markdown
table and comparison figure.

Original experimental results are not overwritten.
"""

import argparse
import csv
import json

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np


ROOT = Path(__file__).resolve().parents[1]

CONFIGURATIONS = [
    ("E01", "Random Forest", "random_forest", "RF"),
    ("E04", "Matched Neural Network", "neural_network", "NN"),
    ("E07", "DP-SGD (epsilon=1)", "dp_sgd", "DP e=1"),
    ("E10", "DP-SGD (epsilon=3)", "dp_sgd", "DP e=3"),
    ("E13", "DP-SGD (epsilon=5)", "dp_sgd", "DP e=5"),
    ("E16", "DP-SGD (epsilon=10)", "dp_sgd", "DP e=10"),
    ("E19", "FedAvg", "fedavg", "FedAvg"),
]


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--results-dir",
        type=Path,
        required=True
    )

    parser.add_argument(
        "--output-dir",
        type=Path,
        default=ROOT / "results"
    )

    parser.add_argument("--dry-run", action="store_true")

    args = parser.parse_args()
    output_root = args.output_dir.resolve()
    print("Results directory:", args.results_dir.resolve())
    print("Output directory:", output_root)

    if args.dry_run:
        print("DRY RUN PASSED: configuration only")
        return

    source = args.results_dir.resolve()

    assert source.is_dir()

    files = list(
        source.glob("profile_storage_E*.json")
    )

    assert len(files) == 7

    rows = []

    print("=" * 60)
    print("MAC5043 MODEL STORAGE COMPARISON")
    print("=" * 60)

    for run_id, name, family, short_name in CONFIGURATIONS:

        path = source / f"profile_storage_{run_id}.json"

        data = json.loads(
            path.read_text(encoding="utf-8")
        )

        assert data["run_id"] == run_id

        assert data["model_family"] == family

        assert data["model_weights_saved_to_disk"] is False

        assert data["optimizer_state_included"] is False

        payload = int(
            data["payload_storage_bytes"]
        )

        serialized = int(
            data["serialized_model_bytes"]
        )

        additional = int(
            data["additional_serialized_bytes"]
        )

        assert payload > 0

        assert serialized >= payload

        assert additional == serialized - payload

        if family != "random_forest":

            assert data["parameter_count"] == 10881

            assert payload == 43524

        else:

            assert data["tree_count"] == 200

        row = {
            "run_id": run_id,
            "configuration": name,
            "model_family": family,
            "model_seed": 42,
            "payload_type": data["payload_type"],
            "payload_storage_bytes": payload,
            "serialized_model_bytes": serialized,
            "serialized_model_kib": round(
                serialized / 1024, 6
            ),
            "serialized_model_mib": round(
                serialized / (1024 ** 2), 6
            ),
            "additional_serialized_bytes": additional,
            "serialization_format": (
                data["serialization_format"]
            ),
            "optimizer_state_included": False,
            "model_weights_saved_to_disk": False,
        }

        rows.append(row)

        print(
            f"{run_id} | {name} | "
            f"{payload:,} payload bytes | "
            f"{serialized:,} serialized bytes | PASSED"
        )

    assert len(rows) == 7

    assert len({
        row["serialized_model_bytes"]
        for row in rows
        if row["model_family"] != "random_forest"
    }) == 1

    tables = output_root / "tables_35_runs"

    figures = output_root / "figures_35_runs"

    tables.mkdir(parents=True, exist_ok=True)

    figures.mkdir(parents=True, exist_ok=True)

    csv_path = (
        tables / "13_model_storage_comparison.csv"
    )

    md_path = (
        tables / "13_model_storage_comparison.md"
    )

    fig_path = (
        figures / "10_model_storage_comparison.png"
    )

    for output in (csv_path, md_path, fig_path):

        if output.exists():

            raise FileExistsError(
                f"Refusing to overwrite: {output}"
            )

    # Generate supplementary CSV table.

    with csv_path.open(
        "x",
        encoding="utf-8",
        newline=""
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=list(rows[0].keys())
        )

        writer.writeheader()

        writer.writerows(rows)

    # Generate supplementary Markdown table.

    lines = [
        "# Supplementary Model Storage Comparison",
        "",
        "| Configuration | Payload (bytes) | "
        "Serialized model (bytes) | "
        "Serialized model (KiB) | "
        "Additional serialized bytes |",
        "|---|---:|---:|---:|---:|",
    ]

    for row in rows:

        lines.append(
            f"| {row['configuration']} | "
            f"{row['payload_storage_bytes']:,} | "
            f"{row['serialized_model_bytes']:,} | "
            f"{row['serialized_model_kib']:,.4f} | "
            f"{row['additional_serialized_bytes']:,} |"
        )

    lines.extend([
        "",
        "One representative run per configuration "
        "using model seed 42 and the original fixed "
        "experimental configurations.",
        "",
        "Random Forest serialization includes the "
        "fitted preprocessing pipeline. Neural models "
        "use the underlying PyTorch state dictionary.",
        "",
        "The measurement excludes optimizer state, "
        "database storage and total deployment storage.",
        "",
        "Serialization was performed in memory. "
        "Trained weights were not exported by the "
        "supplementary storage measurement.",
        "",
        "These supplementary measurements do not "
        "replace the original experiments.",
        "",
    ])

    with md_path.open(
        "x",
        encoding="utf-8"
    ) as file:

        file.write("\n".join(lines))

    # Generate storage comparison figure.
    # A logarithmic scale is used because Random Forest
    # and neural model sizes differ substantially.

    labels = [
        item[3]
        for item in CONFIGURATIONS
    ]

    payload_kib = [
        row["payload_storage_bytes"] / 1024
        for row in rows
    ]

    serialized_kib = [
        row["serialized_model_bytes"] / 1024
        for row in rows
    ]

    positions = np.arange(len(rows))

    fig, ax = plt.subplots(
        figsize=(12, 6.5)
    )

    ax.scatter(
        positions - 0.12,
        payload_kib,
        color="#64748B",
        s=80,
        marker="o",
        label="Underlying model payload",
        zorder=3
    )

    ax.scatter(
        positions + 0.12,
        serialized_kib,
        color="#2563EB",
        s=80,
        marker="D",
        label="Serialized model",
        zorder=3
    )

    ax.set_yscale("log")

    ax.set_ylim(20, 500000)

    ax.set_xticks(positions)

    ax.set_xticklabels(
        labels,
        rotation=25,
        ha="right"
    )

    ax.set_ylabel(
        "Model storage (KiB, logarithmic scale)"
    )

    ax.set_title(
        "Supplementary Model Storage Comparison\n"
        "Representative runs, model seed 42"
    )

    for index, value in enumerate(serialized_kib):

        ax.annotate(
            f"{value:,.2f}",
            (index + 0.12, value),
            xytext=(0, 12),
            textcoords="offset points",
            ha="center",
            fontsize=9,
            color="#1D4ED8"
        )

    ax.grid(
        axis="y",
        which="major",
        alpha=0.25
    )

    ax.legend(
        loc="upper right"
    )

    fig.text(
        0.5,
        0.025,
        "Random Forest: fitted pipeline. "
        "Neural models: state dictionary. "
        "Optimizer and deployment storage excluded.",
        ha="center",
        fontsize=9
    )

    fig.tight_layout(
        rect=(0, 0.07, 1, 1)
    )

    try:
        with fig_path.open("xb") as file:
            fig.savefig(
                file,
                format="png",
                dpi=300,
                bbox_inches="tight"
            )
    finally:
        plt.close(fig)

    ratio = (
        rows[0]["serialized_model_bytes"]
        / rows[1]["serialized_model_bytes"]
    )

    print("\n" + "=" * 60)

    print(
        "Random Forest / Neural storage ratio:",
        f"{ratio:,.2f}"
    )

    print("Storage result files: 7/7 PASSED")
    print("Neural parameter checks: 6/6 PASSED")

    print(
        "Created:",
        csv_path
    )

    print(
        "Created:",
        md_path
    )

    print(
        "Created:",
        fig_path
    )

    print("FINAL MODEL STORAGE COMPARISON: PASSED")

    print("=" * 60)


if __name__ == "__main__":
    main()
