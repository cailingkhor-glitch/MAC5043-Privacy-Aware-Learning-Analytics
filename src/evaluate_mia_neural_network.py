
"""
MAC5043 Final Case Study
Phase 7: Neural Network membership inference evaluation.

Controlled retraining of experiments E04-E06.
Original experimental results are preserved.
Only aggregate privacy evaluation results are saved.
"""

import argparse
import json
import os
import time
from pathlib import Path

import numpy as np
import torch

from torch import nn
from torch.utils.data import DataLoader, Subset

from neural_network import StudentRiskMLP
from prepare_neural_data import prepare_data

from train_neural_network import (
    set_seed,
    evaluate,
    print_metrics,
)

from membership_inference import (
    sample_member_indices,
    evaluate_membership,
    print_membership_results,
)


ROOT = Path(__file__).resolve().parents[1]
CONFIGS = ROOT / "configs"
RESULTS = ROOT / "results"


def collect_probabilities(model, loader):

    model.eval()

    all_labels = []
    all_probabilities = []

    with torch.no_grad():

        for features, labels in loader:

            logits = model(features)

            probabilities = torch.sigmoid(logits)

            all_labels.extend(
                labels.cpu().numpy().reshape(-1).tolist()
            )

            all_probabilities.extend(
                probabilities.cpu().numpy().reshape(-1).tolist()
            )

    labels = np.asarray(
        all_labels, dtype=np.float64
    )

    probabilities = np.asarray(
        all_probabilities, dtype=np.float64
    )

    assert len(labels) == len(probabilities)
    assert len(labels) == len(loader.dataset)

    assert np.isfinite(probabilities).all()

    return labels, probabilities


def main():

    parser = argparse.ArgumentParser(
        description="MAC5043 Neural Network MIA experiments"
    )

    parser.add_argument(
        "--run-id",
        required=True,
        choices=["E04", "E05", "E06", "E24", "E25"]
    )

    args = parser.parse_args()

    run_id = args.run_id

    config = json.loads(
        (CONFIGS / f"{run_id}.json").read_text(
            encoding="utf-8-sig"
        )
    )

    assert config["run_id"] == run_id
    assert config["split_seed"] == 42
    assert config["privacy"] == "Non-private"
    assert config["observation_day"] == 60

    expected_seeds = {
        "E04": 42,
        "E05": 43,
        "E06": 44,
        "E24": 45,
        "E25": 46,
    }

    seed = config["seed"]

    assert seed == expected_seeds[run_id]

    epochs = config["epochs"]
    batch_size = config["batch_size"]
    learning_rate = config["learning_rate"]

    threshold = config[
        "classification_threshold"
    ]

    assert epochs == 30
    assert batch_size == 256

    RESULTS.mkdir(exist_ok=True)

    output = RESULTS / (
        f"{run_id}_mia_neural_network.json"
    )

    if output.exists():

        raise FileExistsError(
            f"MIA result already exists: {output}. "
            "Existing results will not be overwritten."
        )

    set_seed(seed)

    torch.use_deterministic_algorithms(True)

    print("=" * 60)
    print("MAC5043 FINAL CASE STUDY")
    print("Phase 7: Membership Inference Evaluation")
    print(f"Source experiment: {run_id}")
    print("Model: Matched Neural Network")
    print("Evaluation type: Controlled retraining")
    print(f"Model seed: {seed}")
    print("Split seed: 42")
    print("Privacy: Non-private")
    print("Attack method: Loss-based MIA")
    print("Device: CPU")
    print(f"Epochs: {epochs}")
    print(f"Batch size: {batch_size}")
    print(f"Learning rate: {learning_rate}")
    print("=" * 60)

    print("\nLoading shared Day-60 dataset...")

    train, val, test, input_dim = prepare_data()

    assert input_dim == 136

    assert len(train) == 16783
    assert len(val) == 3597
    assert len(test) == 3597

    assert config["architecture"] == [
        input_dim, 64, 32, 1
    ]

    print("Dataset integrity checks: PASSED")
    print("Student-level split checks: PASSED")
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

    assert parameters == 10881

    print(
        f"Trainable parameters: {parameters:,}"
    )

    criterion = nn.BCEWithLogitsLoss()

    optimizer = torch.optim.Adam(
        model.parameters(),
        lr=learning_rate
    )

    history = []

    print(
        f"\nRetraining Neural Network ({run_id})..."
    )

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

    # Predictive performance evaluation

    validation_metrics = evaluate(
        model,
        val_loader,
        threshold
    )

    test_metrics = evaluate(
        model,
        test_loader,
        threshold
    )

    print_metrics(
        "Validation",
        validation_metrics
    )

    print_metrics(
        "Test",
        test_metrics
    )

    # Membership inference evaluation

    print(
        "\nPreparing membership privacy evaluation..."
    )

    member_indices = sample_member_indices(
        len(train)
    )

    assert len(member_indices) == 3597

    assert len(
        np.unique(member_indices)
    ) == 3597

    assert np.all(member_indices >= 0)

    assert np.all(
        member_indices < len(train)
    )

    member_dataset = Subset(
        train,
        member_indices.tolist()
    )

    assert len(member_dataset) == 3597
    assert len(test) == 3597

    member_loader = DataLoader(
        member_dataset,
        batch_size=batch_size,
        shuffle=False,
        num_workers=0
    )

    print("Member records sampled: 3,597")
    print("Non-member records: 3,597")
    print("Duplicate member indices: 0")

    print(
        "Member and non-member separation: PASSED"
    )

    # Obtain predictions locally.
    # Individual predictions are not saved.

    member_labels, member_probabilities = (
        collect_probabilities(
            model,
            member_loader
        )
    )

    non_member_labels, non_member_probabilities = (
        collect_probabilities(
            model,
            test_loader
        )
    )

    mia_start = time.perf_counter()

    mia_results = evaluate_membership(
        member_labels,
        member_probabilities,
        non_member_labels,
        non_member_probabilities
    )

    mia_seconds = (
        time.perf_counter() - mia_start
    )

    print_membership_results(
        mia_results
    )

    print(
        f"MIA metric calculation time: "
        f"{mia_seconds:.6f} seconds"
    )

    # Record aggregate results only

    results = {
        "run_id": run_id,
        "source_experiment": run_id,
        "evaluation_phase": "Phase 7",
        "evaluation_type": "Controlled retraining",
        "model": "Matched Neural Network",
        "database": os.environ.get(
            "OULAD_DB",
            "mac5043_oulad_case_study"
        ),
        "privacy": "Non-private",
        "formal_dp_guarantee": False,
        "random_seed": seed,
        "split_seed": 42,
        "observation_window": "Day 0-60",
        "records": len(train) + len(val) + len(test),
        "training_records": len(train),
        "validation_records": len(val),
        "testing_records": len(test),
        "input_dimensions": input_dim,
        "architecture": [
            input_dim, 64, 32, 1
        ],
        "trainable_parameters": parameters,
        "preprocessing": "Fixed hashing and scaling",
        "optimizer": "Adam",
        "learning_rate": learning_rate,
        "batch_size": batch_size,
        "epochs": epochs,
        "loss_function": "BCEWithLogitsLoss",
        "classification_threshold": threshold,
        "device": "cpu",
        "torch_version": torch.__version__,
        "training_seconds": training_seconds,
        "mia_calculation_seconds": mia_seconds,
        "training_history": history,
        "validation": validation_metrics,
        "test": test_metrics,
        "membership_inference": mia_results,
    }

    # Exclusive creation protects existing results.

    with open(
        output,
        "x",
        encoding="utf-8"
    ) as file:

        json.dump(
            results,
            file,
            indent=2,
            allow_nan=False
        )

        file.write("\n")

    print("\n" + "=" * 60)

    print(
        f"Neural Network MIA experiment "
        f"{run_id} completed."
    )

    print("Membership privacy evaluation: COMPLETED")
    print("Original experiment results preserved.")
    print("Only aggregate evaluation results saved.")
    print(f"Results saved to: {output}")
    print("=" * 60)


if __name__ == "__main__":
    main()
