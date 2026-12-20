"""
MAC5043 Phase 2 supplementary hyperparameter optimisation.

Validation-only systematic parameter search.
Original experimental results are preserved.
"""

import os
import json
import time
import argparse
from pathlib import Path
from statistics import mean, stdev
from itertools import product

import numpy as np
import torch

from torch import nn
from torch.utils.data import DataLoader, TensorDataset, Subset

from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder
from sklearn.impute import SimpleImputer
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import roc_auc_score, accuracy_score, f1_score

from flwr.server.strategy.aggregate import aggregate

from neural_network import StudentRiskMLP

from prepare_neural_data import (
    load_dataset,
    transform_features,
    CATEGORICAL,
    NUMERIC,
)

from prepare_federated_data import partition_clients

from train_neural_network import set_seed, evaluate

from train_fedavg import (
    get_parameters,
    set_parameters,
    train_client,
)


ROOT = Path(__file__).resolve().parents[1]

OUTPUT = ROOT / "results" / "baseline_tuning_validation.json"

SEEDS = [42, 43, 44, 45, 46]
SPLIT_SEED = 42

RF_GRID = [
    {
        "n_estimators": trees,
        "max_depth": depth,
    }
    for trees, depth in product(
        [100, 200, 300],
        [None, 10],
    )
]

LR_GRID = [
    {"learning_rate": lr}
    for lr in [0.0005, 0.001, 0.005]
]

GRIDS = {
    "Random Forest": RF_GRID,
    "Matched Neural Network": LR_GRID,
    "FedAvg": LR_GRID,
}

ORIGINAL = {
    "Random Forest": {
        "n_estimators": 200,
        "max_depth": None,
    },
    "Matched Neural Network": {
        "learning_rate": 0.001,
    },
    "FedAvg": {
        "learning_rate": 0.001,
    },
}


def prepare_validation_data():

    df = load_dataset()

    assert len(df) == 23977
    assert df["id_student"].is_unique

    labels = df["at_risk"].to_numpy(dtype=np.int64)
    indices = np.arange(len(df))

    train_idx, temp_idx = train_test_split(
        indices,
        test_size=0.30,
        random_state=SPLIT_SEED,
        stratify=labels,
    )

    val_idx, test_idx = train_test_split(
        temp_idx,
        test_size=0.50,
        random_state=SPLIT_SEED,
        stratify=labels[temp_idx],
    )

    assert len(train_idx) == 16783
    assert len(val_idx) == 3597
    assert len(test_idx) == 3597

    assert not set(train_idx) & set(val_idx)
    assert not set(train_idx) & set(test_idx)
    assert not set(val_idx) & set(test_idx)

    train_df = df.iloc[train_idx].copy()
    val_df = df.iloc[val_idx].copy()

    print("Training records:", len(train_df))
    print("Validation records:", len(val_df))
    print("Reserved test records:", len(test_idx))
    print("Split integrity: PASSED")
    print("Test partition excluded from tuning.")

    return train_df, val_df


def make_rf(seed, config):

    preprocessor = ColumnTransformer([
        (
            "numeric",
            SimpleImputer(strategy="median"),
            NUMERIC,
        ),
        (
            "categorical",
            Pipeline([
                (
                    "imputer",
                    SimpleImputer(
                        strategy="most_frequent"
                    ),
                ),
                (
                    "encoder",
                    OneHotEncoder(
                        handle_unknown="ignore"
                    ),
                ),
            ]),
            CATEGORICAL,
        ),
    ])

    return Pipeline([
        ("preprocessing", preprocessor),
        (
            "classifier",
            RandomForestClassifier(
                n_estimators=config["n_estimators"],
                max_depth=config["max_depth"],
                class_weight="balanced",
                random_state=seed,
                n_jobs=-1,
            ),
        ),
    ])


def tune_rf(train_df, val_df, seed, config):

    columns = CATEGORICAL + NUMERIC

    assert "id_student" not in columns
    assert "at_risk" not in columns
    assert "final_result" not in columns

    X_train = train_df[columns]
    y_train = train_df["at_risk"].astype(int)

    X_val = val_df[columns]
    y_val = val_df["at_risk"].astype(int)

    model = make_rf(seed, config)

    start = time.perf_counter()

    model.fit(X_train, y_train)

    seconds = time.perf_counter() - start

    prob = model.predict_proba(X_val)[:, 1]
    pred = model.predict(X_val)

    return {
        "roc_auc": float(
            roc_auc_score(y_val, prob)
        ),
        "accuracy": float(
            accuracy_score(y_val, pred)
        ),
        "f1": float(
            f1_score(y_val, pred, zero_division=0)
        ),
        "training_seconds": seconds,
    }


def make_tensor_dataset(df):

    X = transform_features(df)

    y = df["at_risk"].to_numpy(
        dtype=np.float32
    )

    assert X.shape[1] == 136

    return TensorDataset(
        torch.tensor(X, dtype=torch.float32),
        torch.tensor(y, dtype=torch.float32),
    )


def validation_metrics(model, val, seconds):

    val_loader = DataLoader(
        val,
        batch_size=256,
        shuffle=False,
        num_workers=0,
    )

    metrics = evaluate(
        model,
        val_loader,
        threshold=0.5,
    )

    return {
        "roc_auc": metrics["roc_auc"],
        "accuracy": metrics["accuracy"],
        "f1": metrics["f1"],
        "training_seconds": seconds,
    }


def tune_nn(train, val, seed, config):

    set_seed(seed)
    torch.use_deterministic_algorithms(True)

    generator = torch.Generator()
    generator.manual_seed(seed)

    loader = DataLoader(
        train,
        batch_size=256,
        shuffle=True,
        generator=generator,
        num_workers=0,
    )

    model = StudentRiskMLP(136)

    criterion = nn.BCEWithLogitsLoss()

    optimizer = torch.optim.Adam(
        model.parameters(),
        lr=config["learning_rate"],
    )

    start = time.perf_counter()

    for epoch in range(30):

        model.train()

        for features, labels in loader:

            optimizer.zero_grad()

            logits = model(features)

            loss = criterion(logits, labels)

            if not torch.isfinite(loss):
                raise RuntimeError(
                    "Non-finite neural network loss."
                )

            loss.backward()
            optimizer.step()

    seconds = time.perf_counter() - start

    return validation_metrics(
        model, val, seconds
    )


def tune_fedavg(train, val, seed, config):

    set_seed(seed)
    torch.use_deterministic_algorithms(True)

    partitions = partition_clients(
        len(train),
        num_clients=5,
        partition_seed=42,
    )

    clients = [
        Subset(train, idx.tolist())
        for idx in partitions
    ]

    set_seed(seed)

    global_model = StudentRiskMLP(136)

    global_parameters = get_parameters(
        global_model
    )

    start = time.perf_counter()

    for round_id in range(1, 11):

        updates = []

        for client_id, dataset in enumerate(
            clients, start=1
        ):

            client_seed = (
                seed * 100000
                + round_id * 100
                + client_id
            )

            parameters, count, loss = train_client(
                global_parameters,
                dataset,
                136,
                3,
                256,
                config["learning_rate"],
                client_seed,
            )

            updates.append(
                (parameters, count)
            )

        assert len(updates) == 5

        assert sum(
            count for _, count in updates
        ) == len(train)

        global_parameters = aggregate(updates)

        assert all(
            np.isfinite(parameter).all()
            for parameter in global_parameters
        )

        set_parameters(
            global_model,
            global_parameters,
        )

    seconds = time.perf_counter() - start

    return validation_metrics(
        global_model, val, seconds
    )


def summarise_runs(runs):

    return {
        metric: {
            "mean": mean([
                run[metric] for run in runs
            ]),
            "std": stdev([
                run[metric] for run in runs
            ]),
        }
        for metric in [
            "roc_auc",
            "accuracy",
            "f1",
            "training_seconds",
        ]
    }


def main():

    parser = argparse.ArgumentParser(
        description="Validation-only baseline tuning"
    )

    parser.add_argument(
        "--dry-run",
        action="store_true",
    )

    args = parser.parse_args()

    candidates = sum(
        len(grid) for grid in GRIDS.values()
    )

    total_runs = candidates * len(SEEDS)

    print("MAC5043 BASELINE OPTIMISATION")
    print("=" * 60)
    print("Candidate configurations:", candidates)
    print("Seeds:", SEEDS)
    print("Total training runs:", total_runs)
    print("Selection metric: Validation ROC-AUC")

    for model_name, grid in GRIDS.items():

        print(model_name)

        for config in grid:
            print(" ", config)

    assert candidates == 12
    assert total_runs == 60

    if args.dry_run:

        print("DRY RUN PASSED: 60 planned runs")

        return

    if OUTPUT.exists():

        raise FileExistsError(
            f"Existing results preserved: {OUTPUT}"
        )

    os.environ["PGSSLMODE"] = "require"
    os.environ["PGGSSENCMODE"] = "disable"

    train_df, val_df = prepare_validation_data()

    train_tensor = make_tensor_dataset(train_df)
    val_tensor = make_tensor_dataset(val_df)

    all_results = {}

    completed = 0

    for model_name, grid in GRIDS.items():

        model_results = []

        for config in grid:

            runs = []

            for seed in SEEDS:

                if model_name == "Random Forest":

                    result = tune_rf(
                        train_df,
                        val_df,
                        seed,
                        config,
                    )

                elif model_name == "Matched Neural Network":

                    result = tune_nn(
                        train_tensor,
                        val_tensor,
                        seed,
                        config,
                    )

                else:

                    result = tune_fedavg(
                        train_tensor,
                        val_tensor,
                        seed,
                        config,
                    )

                result["seed"] = seed

                runs.append(result)

                completed += 1

                print(
                    f"[{completed}/{total_runs}] "
                    f"{model_name} | "
                    f"{config} | Seed {seed} | "
                    f"Validation AUC="
                    f"{result['roc_auc']:.6f}",
                    flush=True,
                )

            model_results.append({
                "configuration": config,
                "runs": runs,
                "validation_summary": summarise_runs(runs),
            })

        best = max(
            model_results,
            key=lambda item: (
                item["validation_summary"]["roc_auc"]["mean"],
                item["configuration"] == ORIGINAL[model_name],
            ),
        )

        original = next(
            item
            for item in model_results
            if item["configuration"] == ORIGINAL[model_name]
        )

        all_results[model_name] = {
            "candidates": model_results,
            "original_configuration": ORIGINAL[model_name],
            "selected_configuration": best["configuration"],
            "original_validation": original["validation_summary"],
            "selected_validation": best["validation_summary"],
        }

    assert completed == total_runs

    report = {
        "experiment": "Supplementary baseline tuning",
        "dataset": "OULAD",
        "database": os.environ.get(
            "OULAD_DB", "mac5043_oulad_case_study"
        ),
        "observation_day": 60,
        "split_seed": SPLIT_SEED,
        "model_seeds": SEEDS,
        "training_records": len(train_df),
        "validation_records": len(val_df),
        "reserved_test_records": 3597,
        "test_evaluation_performed": False,
        "selection_metric": "Mean validation ROC-AUC",
        "candidate_configurations": candidates,
        "completed_runs": completed,
        "original_results_modified": False,
        "models": all_results,
    }

    OUTPUT.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    with OUTPUT.open("x", encoding="utf-8") as file:

        json.dump(
            report,
            file,
            indent=2,
            allow_nan=False,
        )

        file.write("\n")

    print("\n" + "=" * 60)
    print("BASELINE TUNING SUMMARY")
    print("=" * 60)

    for model_name, result in all_results.items():

        print("\nModel:", model_name)

        print(
            "Original configuration:",
            result["original_configuration"],
        )

        print(
            "Selected configuration:",
            result["selected_configuration"],
        )

        original_auc = (
            result["original_validation"]
            ["roc_auc"]["mean"]
        )

        selected_auc = (
            result["selected_validation"]
            ["roc_auc"]["mean"]
        )

        print(
            "Original validation ROC-AUC:",
            round(original_auc, 6),
        )

        print(
            "Selected validation ROC-AUC:",
            round(selected_auc, 6),
        )

        print(
            "Validation improvement:",
            round(selected_auc - original_auc, 6),
        )

    print("\nCompleted runs:", completed)
    print("Test evaluation performed: NO")
    print("Original results preserved: YES")
    print("Saved:", OUTPUT)
    print("FINAL BASELINE TUNING: PASSED")


if __name__ == "__main__":
    main()
