
"""
MAC5043 Final Case Study
Phase 26: Supplementary efficiency and fairness evaluation.

S01: Matched Neural Network
S02: DP-SGD (epsilon=1)

Original experimental results are preserved.
No individual predictions or model weights are saved.
"""

import argparse
import json
import time
from pathlib import Path

import numpy as np
import psutil
import torch

from torch import nn
from torch.utils.data import DataLoader, TensorDataset

from sklearn.model_selection import train_test_split
from sklearn.metrics import f1_score, roc_auc_score

from opacus import PrivacyEngine
from opacus.validators import ModuleValidator

from neural_network import StudentRiskMLP

from prepare_neural_data import (
    load_dataset,
    transform_features,
)

from train_neural_network import set_seed


ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"

SEED = 42
SPLIT_SEED = 42
EPOCHS = 30
BATCH_SIZE = 256
LEARNING_RATE = 0.001
THRESHOLD = 0.5

TARGET_EPSILON = 1.0
DELTA = 1e-6
MAX_GRAD_NORM = 1.0

MIN_GROUP_SIZE = 30


def peak_memory_mib():

    info = psutil.Process().memory_info()

    peak = getattr(info, "peak_wset", None)

    if peak is None:
        peak = getattr(info, "peak_rss", None)

    if peak is None:
        raise RuntimeError(
            "Peak working-set measurement unavailable."
        )

    return peak / (1024 ** 2)


def prepare_evaluation_data():

    df = load_dataset()

    X = transform_features(df)

    y = df["at_risk"].to_numpy(
        dtype=np.float32
    )

    indices = np.arange(len(df))

    train_idx, temp_idx = train_test_split(
        indices,
        test_size=0.30,
        random_state=SPLIT_SEED,
        stratify=y,
    )

    val_idx, test_idx = train_test_split(
        temp_idx,
        test_size=0.50,
        random_state=SPLIT_SEED,
        stratify=y[temp_idx],
    )

    assert len(train_idx) == 16783
    assert len(val_idx) == 3597
    assert len(test_idx) == 3597
    assert X.shape[1] == 136

    assert not set(train_idx) & set(test_idx)
    assert not set(train_idx) & set(val_idx)
    assert not set(val_idx) & set(test_idx)

    def make_dataset(idx):

        return TensorDataset(
            torch.tensor(
                X[idx], dtype=torch.float32
            ),
            torch.tensor(
                y[idx], dtype=torch.float32
            ),
        )

    groups = (
        df.iloc[test_idx][["gender", "age_band"]]
        .fillna("UNKNOWN")
        .astype(str)
        .reset_index(drop=True)
    )

    return (
        make_dataset(train_idx),
        make_dataset(test_idx),
        groups,
        X.shape[1],
    )


def evaluate_subgroups(y_true, y_pred, groups):
    """Calculate F1 gaps without exporting detailed subgroup statistics."""
    results = {}

    for attribute in ["gender", "age_band"]:
        scores = []
        for group in sorted(groups[attribute].unique()):
            mask = groups[attribute].to_numpy() == group
            count = int(mask.sum())
            if count < MIN_GROUP_SIZE:
                continue

            true_group = y_true[mask]
            pred_group = y_pred[mask]
            if len(np.unique(true_group)) < 2:
                continue

            scores.append(float(f1_score(
                true_group, pred_group, zero_division=0
            )))

        results[attribute] = {
            "f1_gap": max(scores) - min(scores) if len(scores) >= 2 else None,
            "disclosure_control": "Detailed subgroup counts and metrics withheld",
        }

    return results


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--run-id",
        required=True,
        choices=["S01", "S02"],
    )

    args = parser.parse_args()

    private = args.run_id == "S02"

    model_name = (
        "DP-SGD (epsilon=1)"
        if private
        else "Matched Neural Network"
    )

    output = RESULTS / (
        f"{args.run_id}_efficiency_fairness.json"
    )

    if output.exists():
        raise FileExistsError(
            f"Result already exists: {output}"
        )

    set_seed(SEED)

    torch.use_deterministic_algorithms(True)

    print("=" * 65)
    print("MAC5043 FINAL CASE STUDY")
    print("Phase 26: Efficiency and Fairness")
    print("Supplementary run:", args.run_id)
    print("Model:", model_name)
    print("Model seed:", SEED)
    print("Split seed:", SPLIT_SEED)
    print("=" * 65)

    train, test, groups, input_dim = (
        prepare_evaluation_data()
    )

    print("Dataset integrity: PASSED")
    print("Training records:", len(train))
    print("Testing records:", len(test))

    generator = torch.Generator()

    if private:
        generator.seed()
    else:
        generator.manual_seed(SEED)

    train_loader = DataLoader(
        train,
        batch_size=BATCH_SIZE,
        shuffle=True,
        generator=generator,
        num_workers=0,
    )

    test_loader = DataLoader(
        test,
        batch_size=BATCH_SIZE,
        shuffle=False,
        num_workers=0,
    )

    model = StudentRiskMLP(input_dim)

    parameters = sum(
        p.numel()
        for p in model.parameters()
        if p.requires_grad
    )

    parameter_bytes = sum(
        p.numel() * p.element_size()
        for p in model.parameters()
    )

    assert parameters == 10881

    optimizer = torch.optim.Adam(
        model.parameters(),
        lr=LEARNING_RATE,
    )

    criterion = nn.BCEWithLogitsLoss()

    engine = None
    privacy = None

    if private:

        ModuleValidator.validate(
            model, strict=True
        )

        engine = PrivacyEngine(
            accountant="rdp",
            secure_mode=False,
        )

        noise_generator = torch.Generator()
        noise_generator.seed()

        model, optimizer, train_loader = (
            engine.make_private_with_epsilon(
                module=model,
                optimizer=optimizer,
                data_loader=train_loader,
                target_epsilon=TARGET_EPSILON,
                target_delta=DELTA,
                epochs=EPOCHS,
                max_grad_norm=MAX_GRAD_NORM,
                poisson_sampling=True,
                noise_generator=noise_generator,
            )
        )

    memory_before_training = peak_memory_mib()

    start = time.perf_counter()

    for epoch in range(1, EPOCHS + 1):

        model.train()

        for features, labels in train_loader:

            optimizer.zero_grad()

            logits = model(features)

            if labels.numel() == 0:
                loss = logits.sum()
            else:
                loss = criterion(logits, labels)

            assert torch.isfinite(loss)

            loss.backward()
            optimizer.step()

        if epoch == 1 or epoch % 5 == 0:

            if private:

                epsilon = engine.get_epsilon(
                    DELTA
                )

                print(
                    f"Epoch {epoch:02d}/{EPOCHS}"
                    f" | Epsilon: {epsilon:.6f}"
                )

            else:

                print(
                    f"Epoch {epoch:02d}/{EPOCHS}"
                    " | Completed"
                )

    training_seconds = (
        time.perf_counter() - start
    )

    memory_at_training_end = peak_memory_mib()

    if private:

        achieved = float(
            engine.get_epsilon(DELTA)
        )

        assert achieved <= TARGET_EPSILON

        privacy = {
            "target_epsilon": TARGET_EPSILON,
            "achieved_epsilon": achieved,
            "delta": DELTA,
            "noise_multiplier": float(
                optimizer.noise_multiplier
            ),
            "max_grad_norm": MAX_GRAD_NORM,
            "privacy_budget_passed": True,
            "secure_mode": False,
        }

        print("Privacy budget: PASSED")

    model.eval()

    probabilities = []
    labels_all = []

    with torch.no_grad():

        for features, labels in test_loader:

            probs = torch.sigmoid(
                model(features)
            )

            probabilities.extend(
                probs.cpu().numpy().tolist()
            )

            labels_all.extend(
                labels.cpu().numpy().tolist()
            )

    y_true = np.asarray(
        labels_all, dtype=int
    )

    y_prob = np.asarray(probabilities)

    y_pred = (
        y_prob >= THRESHOLD
    ).astype(int)

    assert len(y_true) == len(groups)
    assert len(y_true) == 3597
    assert np.isfinite(y_prob).all()

    fairness = evaluate_subgroups(
        y_true,
        y_pred,
        groups,
    )

    # Estimated FedAvg parameter payload:
    # five clients, ten rounds,
    # one upload and one download per client.

    communication_bytes = (
        parameter_bytes * 5 * 10 * 2
    )

    summary = {
        "run_id": args.run_id,
        "model": model_name,
        "evaluation_type": "Supplementary exploratory run",
        "model_seed": SEED,
        "split_seed": SPLIT_SEED,
        "epochs": EPOCHS,
        "batch_size": BATCH_SIZE,
        "learning_rate": LEARNING_RATE,
        "classification_threshold": THRESHOLD,
        "device": "CPU",
        "training_records": len(train),
        "testing_records": len(test),
        "trainable_parameters": parameters,
        "training_seconds": training_seconds,
        "process_peak_before_training_mib": (
            memory_before_training
        ),
        "process_peak_at_training_end_mib": (
            memory_at_training_end
        ),
        "memory_measurement": (
            "Process lifetime peak working set "
            "through end of training, including "
            "imports and data preparation"
        ),
        "psutil_version": psutil.__version__,
        "parameter_storage_bytes": parameter_bytes,
        "test_roc_auc": float(
            roc_auc_score(y_true, y_prob)
        ),
        "test_f1": float(
            f1_score(
                y_true,
                y_pred,
                zero_division=0,
            )
        ),
        "privacy": privacy,
        "fairness": fairness,
        "minimum_subgroup_size": MIN_GROUP_SIZE,
        "fedavg_communication_estimate": {
            "clients": 5,
            "rounds": 10,
            "transfers_per_client_per_round": 2,
            "parameter_payload_bytes": parameter_bytes,
            "total_payload_bytes": communication_bytes,
            "total_payload_mib": (
                communication_bytes / (1024 ** 2)
            ),
            "measured_network_traffic": False,
        },
        "limitations": [
            "One supplementary run per model.",
            "Fairness analysis is exploratory.",
            "F1 gaps do not establish overall fairness.",
            "Small subgroups are excluded from F1 gap calculations.",
            "Detailed subgroup counts and metrics are withheld from exported results.",
            "Aggregate subgroup metrics are not formally DP.",
            "Peak memory includes process initialization.",
            "Database server memory is excluded.",
            "Parameter storage excludes optimizer states.",
            "Communication estimate excludes protocol overhead.",
            "Supplementary DP training adds privacy expenditure.",
            "Original experiments remain unchanged.",
            "Public release requires disclosure review.",
        ],
    }

    print("\n" + "=" * 65)
    print("EFFICIENCY RESULTS")
    print("=" * 65)

    print(
        f"Training time: "
        f"{training_seconds:.6f} seconds"
    )

    print(
        f"Peak process memory: "
        f"{memory_at_training_end:.6f} MiB"
    )

    print(
        f"Model parameter storage: "
        f"{parameter_bytes} bytes"
    )

    print(
        f"Estimated FedAvg communication: "
        f"{communication_bytes / (1024 ** 2):.6f} MiB"
    )

    print("\nFAIRNESS RESULTS")

    for attribute, values in fairness.items():
        print(f"\n{attribute}:")
        print("F1 gap:", values["f1_gap"])
        print("Detailed subgroup statistics withheld.")

    RESULTS.mkdir(exist_ok=True)

    with output.open("x", encoding="utf-8") as file:

        json.dump(
            summary,
            file,
            indent=2,
            allow_nan=False,
        )

        file.write("\n")

    print("\n" + "=" * 65)
    print("Supplementary evaluation: COMPLETED")
    print("Original results preserved.")
    print("Individual predictions saved: No")
    print("Model weights saved: No")
    print("Results saved to:", output)
    print("=" * 65)


if __name__ == "__main__":
    main()
