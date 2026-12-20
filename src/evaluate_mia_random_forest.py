
"""
MAC5043 Final Case Study
Phase 7: Random Forest membership inference evaluation.

Controlled retraining of experiments E01-E03.
Original experimental results are preserved.
Only aggregate privacy evaluation results are saved.
"""

import os
import argparse
import json
import time
from pathlib import Path
from getpass import getpass

import pandas as pd

from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder
from sklearn.impute import SimpleImputer
from sklearn.ensemble import RandomForestClassifier

from sklearn.metrics import (
    accuracy_score,
    roc_auc_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
)

from membership_inference import (
    sample_member_indices,
    evaluate_membership,
    print_membership_results,
)


# Project directories
ROOT = Path(__file__).resolve().parents[1]
CONFIGS = ROOT / "configs"
RESULTS = ROOT / "results"

RESULTS.mkdir(exist_ok=True)


# Select experiment configuration
parser = argparse.ArgumentParser(
    description="MAC5043 Random Forest MIA experiments"
)

parser.add_argument(
    "--run-id",
    required=True,
    choices=["E01", "E02", "E03", "E22", "E23"]
)

args = parser.parse_args()

config_path = CONFIGS / f"{args.run_id}.json"

with open(config_path, encoding="utf-8-sig") as file:
    config = json.load(file)

run_id = config["run_id"]
seed = config["seed"]
split_seed = config["split_seed"]

assert run_id == args.run_id
assert config["model"] == "Random Forest"
assert config["observation_day"] == 60
assert split_seed == 42
assert config["privacy"] == "Non-private"

expected_seeds = {
    "E01": 42,
    "E02": 43,
    "E03": 44,
    "E22": 45,
    "E23": 46,
}

assert seed == expected_seeds[run_id]


# Separate output file for Phase 7
output = RESULTS / f"{run_id}_mia_random_forest.json"

print("=" * 60)
print("MAC5043 FINAL CASE STUDY")
print("Phase 7: Membership Inference Evaluation")
print(f"Source experiment: {run_id}")
print(f"Model: {config['model']}")
print("Evaluation type: Controlled retraining")
print(f"Model seed: {seed}")
print(f"Split seed: {split_seed}")
print(f"Number of trees: {config['n_estimators']}")
print(f"Class weight: {config['class_weight']}")
print(f"Privacy: {config['privacy']}")
print("Attack method: Loss-based MIA")
print("=" * 60)


# Secure database connection
database_name = os.getenv("OULAD_DB", "mac5043_oulad_case_study")

password = os.environ.get("PGPASSWORD") or getpass(
    "PostgreSQL password: "
)

url = URL.create(
    "postgresql+psycopg",
    username=os.environ.get("OULAD_DB_USER", "postgres"),
    query=(
        {
            "sslmode": "verify-full",
            "sslrootcert": os.environ["PGSSLROOTCERT"],
            "gssencmode": "disable",
        }
        if os.environ.get("OULAD_DB_USER", "postgres") != "postgres"
        else {}
    ),
    password=password,
    host="localhost",
    port=5432,
    database=database_name,
)

engine = create_engine(url)

print(f"\nDatabase: {database_name}")
print("Loading day-60 modelling dataset...")

try:
    with engine.connect() as connection:
        if os.environ.get("OULAD_DB_USER", "postgres") != "postgres":

            login = connection.execute(
                text(
                    "SELECT current_user, session_user, ssl "
                    "FROM pg_stat_ssl "
                    "WHERE pid = pg_backend_pid()"
                )
            ).one()

            expected_user = os.environ["OULAD_DB_USER"]

            if (
                login[0] != expected_user
                or login[1] != expected_user
                or login[2] is not True
            ):
                raise RuntimeError(
                    "Restricted database login verification failed."
                )

            print("Database login role:", login[0])
            print("Restricted TLS connection: PASSED")

        df = pd.read_sql_query(
            text("""
                SELECT
                    id_student,
                    code_module,
                    code_presentation,
                    gender,
                    region,
                    highest_education,
                    imd_band,
                    age_band,
                    disability,
                    num_of_prev_attempts,
                    studied_credits,
                    date_registration,
                    total_clicks,
                    active_days,
                    resources_accessed,
                    clicks_day0_30,
                    clicks_day31_60,
                    at_risk
                FROM public.day60_model_dataset
                ORDER BY id_student
            """),
            connection
        )
finally:
    engine.dispose()


# Dataset integrity checks
assert len(df) == 23977
assert df["id_student"].is_unique
assert df["at_risk"].notna().all()
assert set(df["at_risk"].unique()) == {0, 1}

print(f"Records loaded: {len(df):,}")
print("Dataset integrity checks: PASSED")


# Input features
categorical = [
    "code_module",
    "code_presentation",
    "gender",
    "region",
    "highest_education",
    "imd_band",
    "age_band",
    "disability",
]

numeric = [
    "num_of_prev_attempts",
    "studied_credits",
    "date_registration",
    "total_clicks",
    "active_days",
    "resources_accessed",
    "clicks_day0_30",
    "clicks_day31_60",
]


# Exclude student identifiers and future outcomes
X = df[categorical + numeric]
y = df["at_risk"].astype(int)

assert "id_student" not in X.columns
assert "final_result" not in X.columns
assert "at_risk" not in X.columns

assert X.shape[1] == 16

print(f"Input features: {X.shape[1]}")


# Fixed stratified dataset split
X_train, X_temp, y_train, y_temp = train_test_split(
    X,
    y,
    test_size=0.30,
    random_state=split_seed,
    stratify=y
)

X_val, X_test, y_val, y_test = train_test_split(
    X_temp,
    y_temp,
    test_size=0.50,
    random_state=split_seed,
    stratify=y_temp
)


# Verify dataset separation
assert len(X_train) == 16783
assert len(X_val) == 3597
assert len(X_test) == 3597

assert not set(X_train.index) & set(X_val.index)
assert not set(X_train.index) & set(X_test.index)
assert not set(X_val.index) & set(X_test.index)

assert X_train.index.equals(y_train.index)
assert X_val.index.equals(y_val.index)
assert X_test.index.equals(y_test.index)

print(f"Training: {len(X_train):,}")
print(f"Validation: {len(X_val):,}")
print(f"Testing: {len(X_test):,}")

print("Student-level split checks: PASSED")
print("Dataset split consistency: PASSED")


# Preprocessing
numeric_pipeline = Pipeline([
    ("imputer", SimpleImputer(strategy="median"))
])

categorical_pipeline = Pipeline([
    ("imputer", SimpleImputer(
        strategy="most_frequent"
    )),
    ("encoder", OneHotEncoder(
        handle_unknown="ignore"
    ))
])

preprocessor = ColumnTransformer([
    ("numeric", numeric_pipeline, numeric),
    ("categorical", categorical_pipeline, categorical)
])


# Random Forest model
model = Pipeline([
    ("preprocessing", preprocessor),
    ("classifier", RandomForestClassifier(
        n_estimators=config["n_estimators"],
        random_state=seed,
        n_jobs=-1,
        class_weight=config["class_weight"]
    ))
])


# Controlled retraining
print(f"\nRetraining Random Forest ({run_id})...")

start_time = time.perf_counter()

model.fit(X_train, y_train)

training_seconds = time.perf_counter() - start_time

print(f"Training time: {training_seconds:.2f} seconds")

assert list(model.classes_) == [0, 1]


# Predictive performance evaluation
def evaluate(name, features, labels):

    predictions = model.predict(features)

    probabilities = model.predict_proba(
        features
    )[:, 1]

    metrics = {
        "accuracy": float(
            accuracy_score(labels, predictions)
        ),
        "roc_auc": float(
            roc_auc_score(labels, probabilities)
        ),
        "precision": float(
            precision_score(
                labels,
                predictions,
                zero_division=0
            )
        ),
        "recall": float(
            recall_score(
                labels,
                predictions,
                zero_division=0
            )
        ),
        "f1": float(
            f1_score(
                labels,
                predictions,
                zero_division=0
            )
        ),
        "confusion_matrix": confusion_matrix(
            labels,
            predictions,
            labels=[0, 1]
        ).tolist()
    }

    print(f"\n{name} results")

    for key, value in metrics.items():

        if isinstance(value, float):
            print(f"{key}: {value:.6f}")
        else:
            print(f"{key}: {value}")

    return metrics


validation_metrics = evaluate(
    "Validation", X_val, y_val
)

test_metrics = evaluate(
    "Test", X_test, y_test
)


# Phase 7: Membership inference evaluation
print("\nPreparing membership privacy evaluation...")

member_indices = sample_member_indices(
    len(X_train)
)

X_members = X_train.iloc[member_indices]
y_members = y_train.iloc[member_indices]

assert len(X_members) == 3597
assert len(y_members) == 3597
assert X_members.index.is_unique
assert X_members.index.equals(y_members.index)

assert len(X_test) == 3597
assert not set(X_members.index) & set(X_test.index)

assert set(X_members.index).issubset(
    set(X_train.index)
)

print("Member records sampled: 3,597")
print("Non-member records: 3,597")
print("Duplicate member indices: 0")
print("Member and non-member separation: PASSED")


# Obtain class probabilities
member_probabilities = model.predict_proba(
    X_members
)[:, 1]

non_member_probabilities = model.predict_proba(
    X_test
)[:, 1]


# Execute loss-based membership evaluation
mia_start = time.perf_counter()

mia_results = evaluate_membership(
    y_members.to_numpy(),
    member_probabilities,
    y_test.to_numpy(),
    non_member_probabilities
)

mia_seconds = time.perf_counter() - mia_start

print_membership_results(mia_results)

print(
    f"MIA metric calculation time: "
    f"{mia_seconds:.6f} seconds"
)


# Record experiment results
results = {
    "run_id": run_id,
    "source_experiment": run_id,
    "evaluation_phase": "Phase 7",
    "evaluation_type": "Controlled retraining",
    "model": "Random Forest (non-private)",
    "database": database_name,
    "privacy": config["privacy"],
    "formal_dp_guarantee": False,
    "random_seed": seed,
    "split_seed": split_seed,
    "n_estimators": config["n_estimators"],
    "class_weight": config["class_weight"],
    "observation_window": "Day 0-60",
    "records": len(df),
    "training_records": len(X_train),
    "validation_records": len(X_val),
    "testing_records": len(X_test),
    "features": categorical + numeric,
    "training_seconds": training_seconds,
    "mia_calculation_seconds": mia_seconds,
    "validation": validation_metrics,
    "test": test_metrics,
    "membership_inference": mia_results,
}


# Save separate privacy evaluation results
# Exclusive creation prevents accidental overwriting.

with open(output, "x", encoding="utf-8") as file:

    json.dump(
        results,
        file,
        indent=2,
        allow_nan=False
    )

    file.write("\n")


print("\n" + "=" * 60)
print(f"Random Forest MIA experiment {run_id} completed.")
print("Membership privacy evaluation: COMPLETED")
print("Original experiment results preserved.")
print("Only aggregate evaluation results saved.")
print(f"Results saved to: {output}")
print("=" * 60)
