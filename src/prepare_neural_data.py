
import os
from getpass import getpass

import numpy as np
import pandas as pd
import torch

from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction import FeatureHasher
from torch.utils.data import TensorDataset


SPLIT_SEED = 42
EXPECTED_RECORDS = 23977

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

HASH_FEATURES = 128

# Fixed engineering bounds, not fitted from student data
NUMERIC_BOUNDS = {
    "num_of_prev_attempts": (0, 10),
    "studied_credits": (0, 600),
    "date_registration": (-365, 60),
    "total_clicks": (0, 100000),
    "active_days": (0, 61),
    "resources_accessed": (0, 10000),
    "clicks_day0_30": (0, 100000),
    "clicks_day31_60": (0, 100000),
}


def load_dataset():
    password = os.environ.get("PGPASSWORD") or getpass(
        "PostgreSQL password: "
    )

    database = os.environ.get(
        "OULAD_DB", "mac5043_oulad_case_study"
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
        database=database,
    )

    engine = create_engine(url)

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
                connection,
            )
    finally:
        engine.dispose()

    assert len(df) == EXPECTED_RECORDS
    assert df["id_student"].is_unique
    assert df["at_risk"].notna().all()
    assert set(df["at_risk"].unique()) == {0, 1}

    return df


def transform_features(df):
    categorical = (
        df[CATEGORICAL]
        .fillna("UNKNOWN")
        .astype(str)
    )

    tokens = [
        [
            f"{column}={value}"
            for column, value in zip(
                CATEGORICAL, row
            )
        ]
        for row in categorical.itertuples(
            index=False, name=None
        )
    ]

    hasher = FeatureHasher(
        n_features=HASH_FEATURES,
        input_type="string",
        alternate_sign=False,
    )

    cat_array = hasher.transform(
        tokens
    ).toarray().astype(np.float32)

    numeric_arrays = []

    for column in NUMERIC:
        lower, upper = NUMERIC_BOUNDS[column]

        values = pd.to_numeric(
            df[column], errors="coerce"
        ).fillna(0).to_numpy(dtype=np.float32)

        values = np.clip(values, lower, upper)

        values = (
            (values - lower) / (upper - lower)
        )

        numeric_arrays.append(values)

    num_array = np.column_stack(
        numeric_arrays
    ).astype(np.float32)

    features = np.concatenate(
        [cat_array, num_array], axis=1
    )

    assert np.isfinite(features).all()

    return features


def prepare_data():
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

    assert not set(train_idx) & set(val_idx)
    assert not set(train_idx) & set(test_idx)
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

    return (
        make_dataset(train_idx),
        make_dataset(val_idx),
        make_dataset(test_idx),
        X.shape[1],
    )


if __name__ == "__main__":
    print("MAC5043 SHARED DATA PREPROCESSING")
    print("=" * 55)

    train, val, test, input_dim = prepare_data()

    print("Dataset integrity checks: PASSED")
    print("Original input features: 16")
    print(f"Encoded input features: {input_dim}")
    print(f"Split seed: {SPLIT_SEED}")

    print(f"Training records: {len(train):,}")
    print(f"Validation records: {len(val):,}")
    print(f"Testing records: {len(test):,}")

    print(f"Training tensor: {train.tensors[0].shape}")
    print(f"Validation tensor: {val.tensors[0].shape}")
    print(f"Testing tensor: {test.tensors[0].shape}")

    print("Missing or infinite features: 0")
    print("Overlapping split records: 0")
    print("Preprocessing: Fixed transformations")
    print("Student IDs excluded from predictors.")
    print("Final outcomes excluded from predictors.")
    print("=" * 55)
    print("Shared preprocessing verification passed.")
