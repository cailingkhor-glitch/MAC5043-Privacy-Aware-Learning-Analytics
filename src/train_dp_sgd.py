
"""
MAC5043 Final Case Study
Differentially private neural network experiments E07-E18.
"""

import argparse
import json
import os
import time
from pathlib import Path

import torch
import opacus

from torch import nn
from torch.utils.data import DataLoader

from opacus import PrivacyEngine
from opacus.validators import ModuleValidator

from neural_network import StudentRiskMLP
from prepare_neural_data import prepare_data

from train_neural_network import (
    set_seed,
    evaluate,
    print_metrics,
)


ROOT = Path(__file__).resolve().parents[1]
CONFIGS = ROOT / "configs"
RESULTS = ROOT / "results"


def main():

    parser = argparse.ArgumentParser(
        description="MAC5043 DP-SGD Experiments"
    )

    parser.add_argument(
        "--run-id",
        required=True,
        choices=[
            "E07", "E08", "E09",
            "E10", "E11", "E12",
            "E13", "E14", "E15",
            "E16", "E17", "E18",
            "E26", "E27", "E28", "E29",
            "E30", "E31", "E32", "E33"
        ]
    )

    args = parser.parse_args()
    run_id = args.run_id

    config = json.loads(
        (CONFIGS / f"{run_id}.json").read_text(
            encoding="utf-8-sig"
        )
    )

    assert config["run_id"] == run_id
    assert config["model"] == "DP-SGD"
    assert config["split_seed"] == 42
    assert config["observation_day"] == 60
    assert config["privacy_unit"] == "Student"

    seed = config["seed"]
    epochs = config["epochs"]
    batch_size = config["batch_size"]
    learning_rate = config["learning_rate"]

    target_epsilon = float(
        config["target_epsilon"]
    )

    delta = float(config["delta"])

    max_grad_norm = float(
        config["max_grad_norm"]
    )

    threshold = config[
        "classification_threshold"
    ]

    assert target_epsilon in [1, 3, 5, 10]
    assert delta == 1e-6

    set_seed(seed)

    torch.use_deterministic_algorithms(True)

    print("=" * 60)
    print("MAC5043 FINAL CASE STUDY")
    print(f"Experiment: {run_id}")
    print("Model: DP-SGD")
    print(f"Model seed: {seed}")
    print("Split seed: 42")
    print("Privacy unit: Student")
    print(f"Target epsilon: {target_epsilon}")
    print(f"Delta: {delta}")
    print(f"Maximum gradient norm: {max_grad_norm}")
    print("Privacy accountant: RDP")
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

    # Separate experimental randomness from
    # model initialization randomness.
    sampling_generator = torch.Generator()
    sampling_generator.seed()

    noise_generator = torch.Generator()
    noise_generator.seed()

    train_loader = DataLoader(
        train,
        batch_size=batch_size,
        shuffle=True,
        generator=sampling_generator,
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

    ModuleValidator.validate(
        model,
        strict=True
    )

    print("Opacus architecture compatibility: PASSED")

    criterion = nn.BCEWithLogitsLoss()

    optimizer = torch.optim.Adam(
        model.parameters(),
        lr=learning_rate
    )

    privacy_engine = PrivacyEngine(
        accountant="rdp",
        secure_mode=False
    )

    print("\nCalibrating privacy mechanism...")

    calibration_start = time.perf_counter()

    model, optimizer, train_loader = (
        privacy_engine.make_private_with_epsilon(
            module=model,
            optimizer=optimizer,
            data_loader=train_loader,
            target_epsilon=target_epsilon,
            target_delta=delta,
            epochs=epochs,
            max_grad_norm=max_grad_norm,
            poisson_sampling=True,
            noise_generator=noise_generator
        )
    )

    calibration_seconds = (
        time.perf_counter() - calibration_start
    )

    noise_multiplier = float(
        optimizer.noise_multiplier
    )

    sample_rate = 1.0 / len(train_loader)

    print("Privacy mechanism initialized.")
    print("Poisson sampling: Enabled")
    print("Secure mode: Disabled (research simulation)")
    print(f"Noise multiplier: {noise_multiplier:.6f}")
    print(f"Sample rate: {sample_rate:.6f}")
    print(
        f"Calibration time: "
        f"{calibration_seconds:.2f} seconds"
    )

    history = []

    print(f"\nTraining DP-SGD ({run_id})...")

    start = time.perf_counter()

    # Direct PR4 optimizer-step logging.
    optimizer_steps_observed = 0
    accountant_steps_observed = 0
    optimizer_step_history = []
    planned_optimizer_steps = (
        epochs * len(train_loader)
    )

    for epoch in range(1, epochs + 1):
        epoch_optimizer_steps = 0

        model.train()

        for features, labels in train_loader:

            optimizer.zero_grad()

            logits = model(features)

            # Handle an empty Poisson-sampled batch
            # without evaluating a mean over zero records.
            if labels.numel() == 0:
                loss = logits.sum()
            else:
                loss = criterion(logits, labels)

            if not torch.isfinite(loss):
                raise RuntimeError(
                    "Non-finite training loss."
                )

            loss.backward()
            optimizer.step()
            optimizer_steps_observed += 1
            epoch_optimizer_steps += 1

        # Read actual accumulated steps from the
        # existing Opacus RDP accountant.
        accountant_steps_observed = sum(
            int(steps)
            for _, _, steps in
            privacy_engine.accountant.history
        )

        if accountant_steps_observed != optimizer_steps_observed:
            raise RuntimeError(
                "Optimizer and RDP accountant step counts differ."
            )

        if epoch_optimizer_steps != len(train_loader):
            raise RuntimeError(
                "Observed epoch steps differ from planned steps."
            )

        optimizer_step_history.append({
            "epoch": int(epoch),
            "optimizer_steps": int(epoch_optimizer_steps),
            "cumulative_optimizer_steps": int(
                optimizer_steps_observed
            ),
            "cumulative_accountant_steps": int(
                accountant_steps_observed
            ),
        })

        print(
            f"PR4 step verification | "
            f"Epoch {epoch:02d} | "
            f"Observed: {epoch_optimizer_steps} | "
            f"Cumulative: {optimizer_steps_observed} | "
            f"Accountant: {accountant_steps_observed} | PASSED"
        )

        current_epsilon = float(
            privacy_engine.get_epsilon(delta)
        )

        history.append({
            "epoch": epoch,
            "epsilon": current_epsilon
        })

        if epoch == 1 or epoch % 5 == 0:
            print(
                f"Epoch {epoch:02d}/{epochs} | "
                f"Epsilon: {current_epsilon:.6f}"
            )

    training_seconds = (
        time.perf_counter() - start
    )

    # Verify complete direct optimizer-step evidence.
    if len(optimizer_step_history) != epochs:
        raise RuntimeError(
            "Incomplete optimizer-step history."
        )

    if optimizer_steps_observed != planned_optimizer_steps:
        raise RuntimeError(
            "Observed total optimizer steps differ from plan."
        )

    if optimizer_steps_observed != accountant_steps_observed:
        raise RuntimeError(
            "Final optimizer and accountant step mismatch."
        )

    print("\nPR4 DIRECT STEP VERIFICATION")
    print("-" * 60)
    print("Planned steps:", planned_optimizer_steps)
    print("Observed optimizer steps:", optimizer_steps_observed)
    print("Observed accountant steps:", accountant_steps_observed)
    print("Recorded epochs:", len(optimizer_step_history))
    print("Direct optimizer-step verification: PASSED")

    achieved_epsilon = float(
        privacy_engine.get_epsilon(delta)
    )

    budget_passed = (
        achieved_epsilon <= target_epsilon
    )

    print("\nPrivacy accounting results")
    print("-" * 60)
    print(f"Target epsilon: {target_epsilon:.6f}")
    print(f"Achieved epsilon: {achieved_epsilon:.6f}")
    print(f"Delta: {delta}")
    print(f"Noise multiplier: {noise_multiplier:.6f}")
    print(f"Maximum gradient norm: {max_grad_norm}")

    print(
        "Privacy budget verification:",
        "PASSED" if budget_passed else "FAILED"
    )

    if not budget_passed:
        raise RuntimeError(
            "Achieved epsilon exceeded target epsilon."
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
        "model": "DP-SGD",
        "database": os.environ.get(
            "OULAD_DB",
            "mac5043_oulad_case_study"
        ),
        "privacy": "Differential Privacy",
        "privacy_unit": "Student",
        "privacy_scope": "Fixed training partition only",
        "target_epsilon": target_epsilon,
        "achieved_epsilon": achieved_epsilon,
        "delta": delta,
        "noise_multiplier": noise_multiplier,
        "max_grad_norm": max_grad_norm,
        "privacy_accountant": "RDP",
        "privacy_budget_passed": budget_passed,
        "poisson_sampling": True,
        "sample_rate": sample_rate,
        "secure_mode": False,
        "random_seed": seed,
        "dp_randomness": "Independent unrecorded seeds",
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
        "torch_version": torch.__version__,
        "opacus_version": opacus.__version__,
        "calibration_seconds": calibration_seconds,
        "training_seconds": training_seconds,
        "training_history": history,
        "planned_optimizer_steps": int(
            planned_optimizer_steps
        ),
        "optimizer_steps_observed": int(
            optimizer_steps_observed
        ),
        "accountant_steps_observed": int(
            accountant_steps_observed
        ),
        "optimizer_step_history": optimizer_step_history,
        "optimizer_step_logging_method": (
            "Direct successful optimizer.step call counting "
            "cross-checked against live Opacus RDP accountant history"
        ),
        "optimizer_step_verification_passed": True,
        "validation": validation_metrics,
        "test": test_metrics
    }

    RESULTS.mkdir(exist_ok=True)

    output = RESULTS / (
        f"{run_id}_dp_sgd.json"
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
