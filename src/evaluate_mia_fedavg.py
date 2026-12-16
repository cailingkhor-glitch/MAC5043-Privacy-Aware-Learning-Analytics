
"""
MAC5043 Final Case Study
Phase 7: FedAvg membership inference evaluation.

Controlled retraining of experiments E19-E21.
Original experimental results are preserved.

Local federated learning simulation using PyTorch
and Flower sample-weighted parameter aggregation.

Only aggregate privacy evaluation results are saved.
"""

import argparse
import json
import os
import time
from pathlib import Path

import numpy as np
import torch
import flwr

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

from train_fedavg import (
    get_parameters,
    set_parameters,
    train_client,
)

from membership_inference import (
    sample_member_indices,
    evaluate_membership,
    print_membership_results,
)

from evaluate_mia_neural_network import (
    collect_probabilities,
)


ROOT = Path(__file__).resolve().parents[1]
CONFIGS = ROOT / "configs"
RESULTS = ROOT / "results"


def main():

    parser = argparse.ArgumentParser(
        description="MAC5043 FedAvg MIA experiments"
    )

    parser.add_argument(
        "--run-id",
        required=True,
        choices=["E19", "E20", "E21", "E34", "E35"]
    )

    args = parser.parse_args()

    run_id = args.run_id

    config = json.loads(
        (CONFIGS / f"{run_id}.json").read_text(
            encoding="utf-8-sig"
        )
    )

    # Verify experimental configuration.

    assert config["run_id"] == run_id
    assert config["model"] == "FedAvg"
    assert config["split_seed"] == 42
    assert config["partition_seed"] == 42
    assert config["observation_day"] == 60
    assert config["privacy"] == "No formal DP"
    assert config["client_participation"] == 1.0
    assert config["device"] == "cpu"
    assert config["optimizer"] == "Adam"

    expected_seeds = {
        "E19": 42,
        "E20": 43,
        "E21": 44,
        "E34":45,
        "E35": 46,
    }

    seed = config["seed"]

    assert seed == expected_seeds[run_id]

    num_clients = config["clients"]
    rounds = config["rounds"]
    local_epochs = config["local_epochs"]

    partition_seed = config["partition_seed"]
    batch_size = config["batch_size"]
    learning_rate = config["learning_rate"]

    threshold = config[
        "classification_threshold"
    ]

    assert num_clients == 5
    assert rounds == 10
    assert local_epochs == 3
    assert batch_size == 256
    assert learning_rate == 0.001
    assert threshold == 0.5

    RESULTS.mkdir(exist_ok=True)

    output = RESULTS / (
        f"{run_id}_mia_fedavg.json"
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
    print("Model: FedAvg")
    print("Evaluation type: Controlled retraining")
    print(f"Model seed: {seed}")
    print("Split seed: 42")
    print(f"Partition seed: {partition_seed}")
    print(f"Flower version: {flwr.__version__}")
    print("Deployment: Local simulation")
    print("Privacy: No formal DP")
    print("Attack method: Loss-based MIA")
    print("Device: CPU")
    print(f"Clients: {num_clients}")
    print(f"Communication rounds: {rounds}")
    print(f"Local epochs: {local_epochs}")
    print(f"Batch size: {batch_size}")
    print(f"Learning rate: {learning_rate}")
    print("Aggregation: Sample-weighted FedAvg")
    print("=" * 60)

    # Load the shared dataset.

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

    # Preserve original federated client partitioning.

    partitions = partition_clients(
        len(train),
        num_clients,
        partition_seed
    )

    combined = np.concatenate(partitions)

    assert len(partitions) == num_clients
    assert len(combined) == len(train)

    assert np.array_equal(
        np.sort(combined),
        np.arange(len(train))
    )

    assert len(np.unique(combined)) == len(train)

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
    print("Validation and test sets excluded from client training.")

    # Validation and testing loaders.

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

    assert parameters == 10881

    print(f"Trainable parameters: {parameters:,}")

    global_parameters = get_parameters(
        global_model
    )

    history = []

    # Controlled FedAvg retraining.
    # Reuse the original client training function.

    print(f"\nRetraining FedAvg ({run_id})...")

    start = time.perf_counter()

    for round_id in range(1, rounds + 1):

        client_updates = []
        weighted_loss = 0.0

        for client_id, dataset in enumerate(
            client_datasets, start=1
        ):

            # Preserve the original client seed formula.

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

        # Flower sample-weighted aggregation.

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

    # Predictive performance evaluation.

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

    # Phase 7: Membership inference evaluation.
    #
    # The target is the final global model.
    # Members are sampled from the combined training
    # population across all five simulated clients.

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

    assert np.isin(
        member_indices,
        combined
    ).all()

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

    print("Attack target: Final global FedAvg model")
    print("Member records sampled: 3,597")
    print("Non-member records: 3,597")
    print("Duplicate member indices: 0")
    print("Member training partition checks: PASSED")

    # Student-level separation relies on
    # the shared prepare_data() implementation.

    print("Member and non-member datasets: Train/Test")

    # Collect prediction probabilities locally.
    # Individual predictions are not saved.

    member_labels, member_probabilities = (
        collect_probabilities(
            global_model,
            member_loader
        )
    )

    non_member_labels, non_member_probabilities = (
        collect_probabilities(
            global_model,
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

    # Save aggregate experimental results only.

    results = {
        "run_id": run_id,
        "source_experiment": run_id,
        "evaluation_phase": "Phase 7",
        "evaluation_type": "Controlled retraining",
        "model": "FedAvg",
        "database": os.environ.get(
            "OULAD_DB",
            "mac5043_oulad_case_study"
        ),
        "privacy": "No formal DP",
        "formal_dp_guarantee": False,
        "mia_statistics_formal_dp": False,
        "deployment": "Local simulation",
        "aggregation": "Sample-weighted FedAvg",
        "attack_target": "Final global FedAvg model",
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
        "architecture": [
            input_dim, 64, 32, 1
        ],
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
        "mia_calculation_seconds": mia_seconds,
        "training_history": history,
        "validation": validation_metrics,
        "test": test_metrics,
        "membership_inference": mia_results,
    }

    # Exclusive creation prevents accidental
    # overwriting of existing MIA results.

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
        f"FedAvg MIA experiment "
        f"{run_id} completed."
    )

    print("Membership privacy evaluation: COMPLETED")
    print("Original experiment results preserved.")
    print("Only aggregate evaluation results saved.")
    print("Formal differential privacy: Not provided.")
    print(f"Results saved to: {output}")
    print("=" * 60)


if __name__ == "__main__":
    main()
