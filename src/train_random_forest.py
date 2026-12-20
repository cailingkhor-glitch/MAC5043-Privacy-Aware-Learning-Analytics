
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

# Project directories
ROOT = Path(__file__).resolve().parents[1]
CONFIGS = ROOT / "configs"
RESULTS = ROOT / "results"
RESULTS.mkdir(exist_ok=True)

# Select experiment configuration
parser = argparse.ArgumentParser(
    description="MAC5043 Random Forest experiments"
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

print("=" * 55)
print("MAC5043 FINAL CASE STUDY")
print(f"Experiment: {run_id}")
print(f"Model: {config['model']}")
print(f"Model seed: {seed}")
print(f"Split seed: {split_seed}")
print(f"Number of trees: {config['n_estimators']}")
print(f"Privacy: {config['privacy']}")
print("=" * 55)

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
print("Dataset integrity checks passed.")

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

print(f"Training: {len(X_train):,}")
print(f"Validation: {len(X_val):,}")
print(f"Testing: {len(X_test):,}")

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

# Training and runtime measurement
print(f"\nTraining Random Forest ({run_id})...")

start_time = time.perf_counter()

model.fit(X_train, y_train)

training_seconds = time.perf_counter() - start_time

print(f"Training time: {training_seconds:.2f} seconds")

# Model evaluation
def evaluate(name, features, labels):

    predictions = model.predict(features)
    probabilities = model.predict_proba(features)[:, 1]

    metrics = {
        "accuracy": float(
            accuracy_score(labels, predictions)
        ),
        "roc_auc": float(
            roc_auc_score(labels, probabilities)
        ),
        "precision": float(
            precision_score(
                labels, predictions, zero_division=0
            )
        ),
        "recall": float(
            recall_score(
                labels, predictions, zero_division=0
            )
        ),
        "f1": float(
            f1_score(
                labels, predictions, zero_division=0
            )
        ),
        "confusion_matrix": confusion_matrix(
            labels, predictions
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

# Record experiment results
results = {
    "run_id": run_id,
    "model": "Random Forest (non-private)",
    "database": database_name,
    "privacy": config["privacy"],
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
    "validation": validation_metrics,
    "test": test_metrics
}

# Separate output file for each experiment
output = RESULTS / f"{run_id}_random_forest.json"

with open(output, "w", encoding="utf-8") as file:
    json.dump(results, file, indent=2)

print("\n" + "=" * 55)
print(f"Experiment {run_id} completed successfully.")
print(f"Results saved to: {output}")
print("=" * 55)
