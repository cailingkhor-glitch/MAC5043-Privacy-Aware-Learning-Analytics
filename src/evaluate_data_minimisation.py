"""
MAC5043 PR2 supplementary data minimisation evaluation.

Validation-only Random Forest feature ablation.

Original experimental results remain unchanged.
No student records, model weights or individual predictions
are exported.
"""

import argparse
import getpass
import json
import os
import statistics
import tempfile

from pathlib import Path

import pandas as pd

from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder
from sklearn.impute import SimpleImputer
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, roc_auc_score, f1_score


ROOT = Path(__file__).resolve().parents[1]

CATEGORICAL = [
    "code_module",
    "code_presentation",
    "gender",
    "region",
    "highest_education",
    "imd_band",
    "age_band",
    "disability",
]

NUMERIC = [
    "num_of_prev_attempts",
    "studied_credits",
    "date_registration",
    "total_clicks",
    "active_days",
    "resources_accessed",
    "clicks_day0_30",
    "clicks_day31_60",
]

ALL_FEATURES = CATEGORICAL + NUMERIC

DEMOGRAPHIC = [
    "gender",
    "region",
    "highest_education",
    "imd_band",
    "age_band",
    "disability",
]

VARIANTS = {
    "original_16_features": ALL_FEATURES,
    "without_disability": [
        f for f in ALL_FEATURES
        if f != "disability"
    ],
    "without_demographics": [
        f for f in ALL_FEATURES
        if f not in DEMOGRAPHIC
    ],
}

CONFIG_IDS = [
    "E01",
    "E02",
    "E03",
    "E22",
    "E23",
]

SEEDS = [42, 43, 44, 45, 46]

SPLIT_SEED = 42


def load_configs():

    configs = []

    for run_id in CONFIG_IDS:

        path = ROOT / "configs" / f"{run_id}.json"

        config = json.loads(
            path.read_text(encoding="utf-8-sig")
        )

        assert config["run_id"] == run_id
        assert config["model"] == "Random Forest"
        assert config["split_seed"] == SPLIT_SEED
        assert config["observation_day"] == 60

        configs.append(config)

    assert sorted(
        c["seed"] for c in configs
    ) == SEEDS

    assert len({
        c["n_estimators"] for c in configs
    }) == 1

    assert len({
        json.dumps(c["class_weight"], sort_keys=True)
        for c in configs
    }) == 1

    return configs


def load_data(database, cert):

    password = (
        os.environ.get("PGPASSWORD")
        or getpass.getpass("PostgreSQL password: ")
    )

    url = URL.create(
        "postgresql+psycopg",
        username=os.environ.get("OULAD_DB_USER", "postgres"),
        password=password,
        host="localhost",
        port=5432,
        database=database,
        query={
            "sslmode": "verify-full",
            "sslrootcert": cert,
            "gssencmode": "disable",
        },
    )

    engine = create_engine(url)

    columns = ", ".join(
        ["id_student"] + ALL_FEATURES + ["at_risk"]
    )

    try:

        with engine.connect() as conn:
            if os.environ.get("OULAD_DB_USER", "postgres") != "postgres":

                login = conn.execute(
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


            tls = conn.execute(
                text("""
                    SELECT ssl
                    FROM pg_stat_ssl
                    WHERE pid = pg_backend_pid()
                """)
            ).scalar_one()

            assert tls is True

            df = pd.read_sql_query(
                text(
                    f"SELECT {columns} "
                    "FROM day60_model_dataset "
                    "ORDER BY id_student"
                ),
                conn,
            )

    finally:

        engine.dispose()

    assert len(df) == 23977
    assert df["id_student"].notna().all()
    assert df["id_student"].is_unique
    assert df["at_risk"].notna().all()

    assert set(df["at_risk"].unique()) == {0, 1}

    print("Trusted TLS: PASSED")
    print("Unique student records: 23977")
    print("Dataset integrity: PASSED")

    return df


def create_split(df):

    X = df[ALL_FEATURES].copy()

    y = df["at_risk"].astype(int)

    assert "id_student" not in X.columns
    assert "final_result" not in X.columns
    assert "at_risk" not in X.columns

    X_train, X_temp, y_train, y_temp = train_test_split(
        X,
        y,
        test_size=0.30,
        random_state=SPLIT_SEED,
        stratify=y,
    )

    X_val, X_test, y_val, y_test = train_test_split(
        X_temp,
        y_temp,
        test_size=0.50,
        random_state=SPLIT_SEED,
        stratify=y_temp,
    )

    assert len(X_train) == 16783
    assert len(X_val) == 3597
    assert len(X_test) == 3597

    train_ids = set(X_train.index)
    validation_ids = set(X_val.index)
    test_ids = set(X_test.index)

    assert train_ids.isdisjoint(validation_ids)
    assert train_ids.isdisjoint(test_ids)
    assert validation_ids.isdisjoint(test_ids)

    print("Training records:", len(X_train))
    print("Validation records:", len(X_val))
    print("Reserved test records:", len(X_test))
    print("Partition consistency: PASSED")

    # Test data will not be used for fitting,
    # feature selection or performance evaluation.

    return X_train, X_val, y_train, y_val


def create_model(features, config):

    categorical = [
        f for f in CATEGORICAL
        if f in features
    ]

    numeric = [
        f for f in NUMERIC
        if f in features
    ]

    preprocessing = ColumnTransformer([
        (
            "numeric",
            SimpleImputer(strategy="median"),
            numeric,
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
            categorical,
        ),
    ])

    return Pipeline([
        ("preprocessing", preprocessing),
        (
            "classifier",
            RandomForestClassifier(
                n_estimators=config["n_estimators"],
                random_state=config["seed"],
                class_weight=config["class_weight"],
                n_jobs=-1,
            ),
        ),
    ])


def summarise(runs):

    result = {}

    for metric in [
        "accuracy",
        "roc_auc",
        "f1",
    ]:

        values = [
            r[metric] for r in runs
        ]

        result[metric] = {
            "mean": statistics.mean(values),
            "sd": statistics.stdev(values),
        }

    return result


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--database",
        default="mac5043_final_reproduction_phase7_v2",
    )

    parser.add_argument(
        "--ssl-root-cert",
        required=True,
    )

    args = parser.parse_args()

    assert Path(args.ssl_root_cert).is_file()

    configs = load_configs()

    print("=" * 60)
    print("MAC5043 PR2 DATA MINIMISATION EVALUATION")
    print("=" * 60)

    df = load_data(
        args.database,
        args.ssl_root_cert,
    )

    X_train, X_val, y_train, y_val = create_split(df)

    groups = {}

    completed = 0

    for name, features in VARIANTS.items():

        print("\nConfiguration:", name)
        print("Predictors:", len(features))

        assert set(features).issubset(
            set(ALL_FEATURES)
        )

        runs = []

        for config in configs:

            model = create_model(
                features,
                config,
            )

            model.fit(
                X_train[features],
                y_train,
            )

            probabilities = model.predict_proba(
                X_val[features]
            )[:, 1]

            predictions = model.predict(
                X_val[features]
            )

            run = {
                "seed": config["seed"],
                "accuracy": float(
                    accuracy_score(
                        y_val,
                        predictions,
                    )
                ),
                "roc_auc": float(
                    roc_auc_score(
                        y_val,
                        probabilities,
                    )
                ),
                "f1": float(
                    f1_score(
                        y_val,
                        predictions,
                        zero_division=0,
                    )
                ),
            }

            runs.append(run)

            completed += 1

            print(
                f"[{completed}/15] "
                f"Seed {config['seed']} | "
                f"Validation AUC: {run['roc_auc']:.6f}"
            )

            del model, predictions, probabilities

        assert sorted(
            r["seed"] for r in runs
        ) == SEEDS

        groups[name] = {
            "features": features,
            "feature_count": len(features),
            "runs": runs,
            "validation_summary": summarise(runs),
        }

    assert completed == 15

    original_auc = groups[
        "original_16_features"
    ]["validation_summary"]["roc_auc"]["mean"]

    print("\n" + "=" * 60)
    print("VALIDATION RESULTS")
    print("=" * 60)

    for name, result in groups.items():

        auc = result[
            "validation_summary"
        ]["roc_auc"]

        retention = (
            auc["mean"] / original_auc * 100
        )

        result["auc_retention_percent"] = retention

        result["auc_difference_vs_original"] = (
            auc["mean"] - original_auc
        )

        print(
            f"{name}: "
            f"{auc['mean']:.6f} +/- "
            f"{auc['sd']:.6f} | "
            f"Retention: {retention:.2f}%"
        )

    private_root = (
        Path.home()
        / "MAC5043_Private_Evidence"
    )

    private_root.mkdir(exist_ok=True)

    workspace = Path(
        tempfile.mkdtemp(
            prefix="data_minimisation_",
            dir=private_root,
        )
    )

    report = {
        "database": args.database,
        "split_seed": SPLIT_SEED,
        "seeds": SEEDS,
        "configurations": 3,
        "completed_runs": completed,
        "training_records": len(X_train),
        "validation_records": len(X_val),
        "reserved_test_records": 3597,
        "test_evaluation_performed": False,
        "model_weights_exported": False,
        "individual_predictions_exported": False,
        "original_results_modified": False,
        "formal_dp_guarantee": False,
        "institutional_approval_established": False,
        "groups": groups,
        "limitations": [
            "Random Forest sensitivity analysis only.",
            "Validation-only comparisons.",
            "Predictive usefulness does not establish legal necessity.",
            "Institutional approval remains outstanding.",
            "Aggregate statistics require disclosure review.",
        ],
    }

    output = (
        workspace
        / "data_minimisation_validation.json"
    )

    with output.open("x", encoding="utf-8") as file:

        json.dump(
            report,
            file,
            indent=2,
        )

    print("\n" + "=" * 60)
    print("Completed configurations: 3/3")
    print("Completed training runs: 15/15")
    print("Test set evaluation: NOT PERFORMED")
    print("Original results modified: NO")
    print("Institutional approval established: NO")
    print("FINAL PR2 TECHNICAL EVALUATION: PASSED")
    print("Private evidence:", output)
    print("=" * 60)


if __name__ == "__main__":
    main()