
"""
MAC5043 Final Case Study
Matched non-private neural network experiments E04-E06.
"""

import argparse
import json
import os
import random
import time
from pathlib import Path

import numpy as np
import torch
from torch import nn
from torch.utils.data import DataLoader

from sklearn.metrics import (
    accuracy_score,
    roc_auc_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
)

from neural_network import StudentRiskMLP
from prepare_neural_data import prepare_data


ROOT = Path(__file__).resolve().parents[1]
CONFIGS = ROOT / "configs"
RESULTS = ROOT / "results"


def set_seed(seed):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)


def evaluate(model, loader, threshold):
    model.eval()

    all_labels = []
    all_probabilities = []

    with torch.no_grad():
        for features, labels in loader:
            logits = model(features)
            probabilities = torch.sigmoid(logits)

            all_labels.extend(
                labels.cpu().numpy().tolist()
            )

            all_probabilities.extend(
                probabilities.cpu().numpy().tolist()
            )

    y_true = np.asarray(
        all_labels, dtype=int
    )

    y_prob = np.asarray(
        all_probabilities
    )

    y_pred = (
        y_prob >= threshold
    ).astype(int)

    return {
        "accuracy": float(
            accuracy_score(y_true, y_pred)
        ),
        "roc_auc": float(
            roc_auc_score(y_true, y_prob)
        ),
        "precision": float(
            precision_score(
                y_true, y_pred,
                zero_division=0
            )
        ),
        "recall": float(
            recall_score(
                y_true, y_pred,
                zero_division=0
            )
        ),
        "f1": float(
            f1_score(
                y_true, y_pred,
                zero_division=0
            )
        ),
        "confusion_matrix": confusion_matrix(
            y_true, y_pred,
            labels=[0, 1]
        ).tolist(),
    }


def print_metrics(name, metrics):
    print(f"\n{name} results")

    for key, value in metrics.items():
        if isinstance(value, float):
            print(f"{key}: {value:.6f}")
        else:
            print(f"{key}: {value}")


def main():

    parser = argparse.ArgumentParser(
        description="MAC5043 Neural Network Experiments"
    )

    parser.add_argument(
        "--run-id",
        required=True,
        choices=["E04", "E05", "E06", "E24", "E25"]
    )

    args = parser.parse_args()
    run_id = args.run_id

    config_path = CONFIGS / f"{run_id}.json"

    config = json.loads(
        config_path.read_text(
            encoding="utf-8-sig"
        )
    )

    assert config["run_id"] == run_id
    assert config["split_seed"] == 42
    assert config["privacy"] == "Non-private"
    assert config["observation_day"] == 60

    seed = config["seed"]
    epochs = config["epochs"]
    batch_size = config["batch_size"]
    learning_rate = config["learning_rate"]

    threshold = config[
        "classification_threshold"
    ]

    set_seed(seed)

    torch.use_deterministic_algorithms(True)

    print("=" * 60)
    print("MAC5043 FINAL CASE STUDY")
    print(f"Experiment: {run_id}")
    print("Model: Matched Neural Network")
    print(f"Model seed: {seed}")
    print("Split seed: 42")
    print("Privacy: Non-private")
    print("Device: CPU")
    print(f"Epochs: {epochs}")
    print(f"Batch size: {batch_size}")
    print(f"Learning rate: {learning_rate}")
    print("=" * 60)

    print("\nLoading shared Day-60 dataset...")

    train, val, test, input_dim = prepare_data()

    assert input_dim == 136

    assert config["architecture"] == [
        input_dim, 64, 32, 1
    ]

    print("Dataset integrity checks passed.")
    print(f"Input dimensions: {input_dim}")
    print(f"Training: {len(train):,}")
    print(f"Validation: {len(val):,}")
    print(f"Testing: {len(test):,}")

    generator = torch.Generator()
    generator.manual_seed(seed)

    train_loader = DataLoader(
        train,
        batch_size=batch_size,
        shuffle=True,
        generator=generator,
        num_workers=0
    )

    val_loader = DataLoader(
        val,
        batch_size=batch_size,
        shuffle=False,
        num_workers=0
    )

    test_loader = DataLoader(
        test,
        batch_size=batch_size,
        shuffle=False,
        num_workers=0
    )

    model = StudentRiskMLP(input_dim)

    parameters = sum(
        p.numel()
        for p in model.parameters()
        if p.requires_grad
    )

    print(f"Trainable parameters: {parameters:,}")

    criterion = nn.BCEWithLogitsLoss()

    optimizer = torch.optim.Adam(
        model.parameters(),
        lr=learning_rate
    )

    history = []

    print(f"\nTraining neural network ({run_id})...")

    start = time.perf_counter()

    for epoch in range(1, epochs + 1):

        model.train()
        total_loss = 0.0

        for features, labels in train_loader:

            optimizer.zero_grad()

            logits = model(features)

            loss = criterion(
                logits, labels
            )

            if not torch.isfinite(loss):
                raise RuntimeError(
                    "Non-finite training loss."
                )

            loss.backward()
            optimizer.step()

            total_loss += (
                loss.item() * len(labels)
            )

        epoch_loss = total_loss / len(train)

        history.append({
            "epoch": epoch,
            "training_loss": float(epoch_loss)
        })

        if epoch == 1 or epoch % 5 == 0:
            print(
                f"Epoch {epoch:02d}/{epochs} | "
                f"Loss: {epoch_loss:.6f}"
            )

    training_seconds = (
        time.perf_counter() - start
    )

    print(
        f"\nTraining time: "
        f"{training_seconds:.2f} seconds"
    )

    validation_metrics = evaluate(
        model, val_loader, threshold
    )

    test_metrics = evaluate(
        model, test_loader, threshold
    )

    print_metrics(
        "Validation", validation_metrics
    )

    print_metrics(
        "Test", test_metrics
    )

    results = {
        "run_id": run_id,
        "model": "Matched Neural Network",
        "database": os.environ.get(
            "OULAD_DB",
            "mac5043_oulad_case_study"
        ),
        "privacy": "Non-private",
        "random_seed": seed,
        "split_seed": 42,
        "observation_window": "Day 0-60",
        "records": len(train) + len(val) + len(test),
        "training_records": len(train),
        "validation_records": len(val),
        "testing_records": len(test),
        "input_dimensions": input_dim,
        "architecture": [input_dim, 64, 32, 1],
        "trainable_parameters": parameters,
        "preprocessing": "Fixed hashing and scaling",
        "optimizer": "Adam",
        "learning_rate": learning_rate,
        "batch_size": batch_size,
        "epochs": epochs,
        "loss_function": "BCEWithLogitsLoss",
        "classification_threshold": threshold,
        "device": "cpu",
        "training_seconds": training_seconds,
        "training_history": history,
        "validation": validation_metrics,
        "test": test_metrics,
    }

    RESULTS.mkdir(exist_ok=True)

    output = RESULTS / (
        f"{run_id}_neural_network.json"
    )

    output.write_text(
        json.dumps(
            results,
            indent=2,
            allow_nan=False
        ) + "\n",
        encoding="utf-8"
    )

    print("\n" + "=" * 60)
    print(f"Experiment {run_id} completed successfully.")
    print(f"Results saved to: {output}")
    print("=" * 60)


if __name__ == "__main__":
    main()
