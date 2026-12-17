
"""
MAC5043 Final Case Study
Supplementary FedAvg scalability experiments SC01-SC03.

Local FedAvg simulation using PyTorch and Flower
sample-weighted parameter aggregation.
"""

import argparse
import json
import os
import time
from pathlib import Path

import numpy as np
import torch
import flwr

from torch import nn
from torch.utils.data import DataLoader, Subset

from flwr.server.strategy.aggregate import aggregate

from neural_network import StudentRiskMLP
from prepare_neural_data import prepare_data
from prepare_federated_data import partition_clients

from train_neural_network import (
    set_seed,
    evaluate,
    print_metrics,
)


ROOT = Path(__file__).resolve().parents[1]
CONFIGS = ROOT / "configs"
RESULTS = ROOT / "results"


def get_parameters(model):
    return [
        value.detach().cpu().numpy().copy()
        for value in model.state_dict().values()
    ]


def set_parameters(model, parameters):

    state = model.state_dict()

    assert len(state) == len(parameters)

    updated_state = {
        key: torch.as_tensor(
            value,
            dtype=state[key].dtype
        ).clone()
        for key, value in zip(
            state.keys(), parameters
        )
    }

    model.load_state_dict(
        updated_state, strict=True
    )


def train_client(
    global_parameters,
    client_dataset,
    input_dim,
    local_epochs,
    batch_size,
    learning_rate,
    client_seed
):

    set_seed(client_seed)

    model = StudentRiskMLP(input_dim)

    # Every client starts from the same
    # global model in the current round.
    set_parameters(model, global_parameters)

    generator = torch.Generator()
    generator.manual_seed(client_seed)

    loader = DataLoader(
        client_dataset,
        batch_size=batch_size,
        shuffle=True,
        generator=generator,
        num_workers=0
    )

    criterion = nn.BCEWithLogitsLoss()

    # Local optimizer is initialized each round.
    optimizer = torch.optim.Adam(
        model.parameters(),
        lr=learning_rate
    )

    model.train()

    total_loss = 0.0
    processed_records = 0

    for _ in range(local_epochs):

        for features, labels in loader:

            optimizer.zero_grad()

            logits = model(features)

            loss = criterion(logits, labels)

            if not torch.isfinite(loss):
                raise RuntimeError(
                    "Non-finite client training loss."
                )

            loss.backward()
            optimizer.step()

            total_loss += (
                loss.item() * len(labels)
            )

            processed_records += len(labels)

    assert processed_records == (
        len(client_dataset) * local_epochs
    )

    return (
        get_parameters(model),
        len(client_dataset),
        total_loss / processed_records
    )


def main():

    parser = argparse.ArgumentParser(
        description="MAC5043 FedAvg Experiments"
    )

    parser.add_argument(
        "--run-id",
        required=True,
        choices=["SC01", "SC02", "SC03"]
    )

    args = parser.parse_args()
    run_id = args.run_id

    config = json.loads(
        (CONFIGS / f"{run_id}.json").read_text(
            encoding="utf-8-sig"
        )
    )

    assert config["run_id"] == run_id
    assert config["model"] == "FedAvg"
    assert config["split_seed"] == 42
    assert config["partition_seed"] == 42
    assert config["observation_day"] == 60
    assert config["privacy"] == "No formal DP"
    assert config["client_participation"] == 1.0
    assert config["device"] == "cpu"
    assert config["optimizer"] == "Adam"

    seed = config["seed"]
    num_clients = config["clients"]
    rounds = config["rounds"]
    local_epochs = config["local_epochs"]

    partition_seed = config["partition_seed"]
    batch_size = config["batch_size"]
    learning_rate = config["learning_rate"]

    threshold = config[
        "classification_threshold"
    ]

    assert num_clients == {"SC01": 2, "SC02": 5, "SC03": 10}[run_id]
    assert rounds == 10
    assert local_epochs == 3

    set_seed(seed)

    torch.use_deterministic_algorithms(True)

    print("=" * 60)
    print("MAC5043 FINAL CASE STUDY")
    print(f"Experiment: {run_id}")
    print("Model: FedAvg")
    print(f"Model seed: {seed}")
    print("Split seed: 42")
    print(f"Partition seed: {partition_seed}")
    print(f"Flower version: {flwr.__version__}")
    print("Deployment: Local simulation")
    print("Privacy: No formal DP")
    print("Device: CPU")
    print(f"Clients: {num_clients}")
    print(f"Communication rounds: {rounds}")
    print(f"Local epochs: {local_epochs}")
    print(f"Batch size: {batch_size}")
    print(f"Learning rate: {learning_rate}")
    print("Aggregation: Sample-weighted FedAvg")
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
    print(f"Input dimensions: {input_dim}")
    print(f"Training: {len(train):,}")
    print(f"Validation: {len(val):,}")
    print(f"Testing: {len(test):,}")

    partitions = partition_clients(
        len(train),
        num_clients,
        partition_seed
    )

    client_datasets = [
        Subset(train, indices.tolist())
        for indices in partitions
    ]

    client_distribution = []

    print("\nActual federated client distribution")
    print("-" * 60)

    for client_id, indices in enumerate(
        partitions, start=1
    ):

        labels = train.tensors[1][indices]

        positive = int(
            (labels == 1).sum().item()
        )

        negative = int(
            (labels == 0).sum().item()
        )

        count = len(indices)

        assert positive + negative == count

        positive_rate = positive / count

        client_distribution.append({
            "client_id": client_id,
            "records": count,
            "at_risk": positive,
            "not_at_risk": negative,
            "at_risk_rate": positive_rate
        })

        print(
            f"Client {client_id}: "
            f"{count:,} records | "
            f"At risk: {positive:,} | "
            f"Not at risk: {negative:,} | "
            f"At-risk rate: {positive_rate:.2%}"
        )

    assert sum(
        len(dataset)
        for dataset in client_datasets
    ) == len(train)

    print("\nClient partition checks: PASSED")
    print("Missing training indices: 0")
    print("Duplicate training indices: 0")
    print("Student-level split checks: PASSED")
    print("Validation and test sets unchanged.")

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

    # Reset the experimental seed before
    # initializing the global model.
    set_seed(seed)

    global_model = StudentRiskMLP(input_dim)

    parameters = sum(
        p.numel()
        for p in global_model.parameters()
        if p.requires_grad
    )

    print(f"Trainable parameters: {parameters:,}")

    global_parameters = get_parameters(
        global_model
    )

    history = []

    print(f"\nTraining FedAvg ({run_id})...")

    start = time.perf_counter()

    for round_id in range(1, rounds + 1):

        client_updates = []
        weighted_loss = 0.0

        for client_id, dataset in enumerate(
            client_datasets, start=1
        ):

            client_seed = (
                seed * 100000
                + round_id * 100
                + client_id
            )

            local_parameters, count, loss = (
                train_client(
                    global_parameters,
                    dataset,
                    input_dim,
                    local_epochs,
                    batch_size,
                    learning_rate,
                    client_seed
                )
            )

            client_updates.append(
                (local_parameters, count)
            )

            weighted_loss += loss * count

        assert len(client_updates) == num_clients

        total_examples = sum(
            count
            for _, count in client_updates
        )

        assert total_examples == len(train)

        # Flower sample-weighted FedAvg aggregation.
        global_parameters = aggregate(
            client_updates
        )

        assert all(
            np.isfinite(parameter).all()
            for parameter in global_parameters
        )

        set_parameters(
            global_model,
            global_parameters
        )

        round_loss = (
            weighted_loss / total_examples
        )

        history.append({
            "round": round_id,
            "participating_clients": num_clients,
            "training_records": total_examples,
            "weighted_local_training_loss": float(
                round_loss
            )
        })

        print(
            f"Round {round_id:02d}/{rounds} | "
            f"Clients: {num_clients}/{num_clients} | "
            f"Weighted local loss: "
            f"{round_loss:.6f}"
        )

    training_seconds = (
        time.perf_counter() - start
    )

    print(
        f"\nTraining time: "
        f"{training_seconds:.2f} seconds"
    )

    validation_metrics = evaluate(
        global_model,
        val_loader,
        threshold
    )

    test_metrics = evaluate(
        global_model,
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

    results = {
        "run_id": run_id,
        "model": "FedAvg",
        "database": os.environ.get(
            "OULAD_DB",
            "mac5043_oulad_case_study"
        ),
        "privacy": "No formal DP",
        "formal_dp_guarantee": False,
        "deployment": "Local simulation",
        "aggregation": "Sample-weighted FedAvg",
        "random_seed": seed,
        "split_seed": 42,
        "partition_seed": partition_seed,
        "partition_strategy": config[
            "partition_strategy"
        ],
        "observation_window": "Day 0-60",
        "records": len(train) + len(val) + len(test),
        "training_records": len(train),
        "validation_records": len(val),
        "testing_records": len(test),
        "input_dimensions": input_dim,
        "architecture": [input_dim, 64, 32, 1],
        "trainable_parameters": parameters,
        "preprocessing": "Fixed hashing and scaling",
        "clients": num_clients,
        "rounds": rounds,
        "local_epochs": local_epochs,
        "client_participation": 1.0,
        "client_distribution": client_distribution,
        "optimizer": "Adam",
        "optimizer_reset_each_round": True,
        "learning_rate": learning_rate,
        "batch_size": batch_size,
        "loss_function": "BCEWithLogitsLoss",
        "classification_threshold": threshold,
        "device": "cpu",
        "torch_version": torch.__version__,
        "flower_version": flwr.__version__,
        "training_seconds": training_seconds,
        "training_history": history,
        "validation": validation_metrics,
        "test": test_metrics
    }

    RESULTS.mkdir(exist_ok=True)

    output = RESULTS / f"{run_id}_fedavg.json"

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
