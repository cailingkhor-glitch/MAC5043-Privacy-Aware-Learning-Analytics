
"""
MAC5043 Final Case Study
Phase 7: Empirical membership privacy evaluation.

Loss-based membership inference evaluation
informed by Yeom et al. (2018).

For controlled evaluation of the project's
own experimental models.

Only aggregate privacy metrics are returned.
"""

import numpy as np

from sklearn.metrics import roc_auc_score


ATTACK_SEED = 42
MEMBER_COUNT = 3597
NON_MEMBER_COUNT = 3597
PROBABILITY_CLIP = 1e-12


def sample_member_indices(
    num_training_records,
    sample_size=MEMBER_COUNT,
    seed=ATTACK_SEED
):

    if sample_size < 1:
        raise ValueError(
            "Sample size must be positive."
        )

    if sample_size > num_training_records:
        raise ValueError(
            "Insufficient training records."
        )

    rng = np.random.default_rng(seed)

    indices = rng.choice(
        num_training_records,
        size=sample_size,
        replace=False
    )

    assert len(indices) == sample_size

    assert len(
        np.unique(indices)
    ) == sample_size

    assert np.all(indices >= 0)

    assert np.all(
        indices < num_training_records
    )

    return indices


def binary_losses(labels, probabilities):

    labels = np.asarray(
        labels, dtype=np.float64
    ).reshape(-1)

    probabilities = np.asarray(
        probabilities, dtype=np.float64
    ).reshape(-1)

    assert len(labels) == len(probabilities)
    assert len(labels) > 0

    assert np.isfinite(labels).all()
    assert np.isfinite(probabilities).all()

    assert np.isin(labels, [0, 1]).all()

    assert np.all(probabilities >= 0)
    assert np.all(probabilities <= 1)

    probabilities = np.clip(
        probabilities,
        PROBABILITY_CLIP,
        1.0 - PROBABILITY_CLIP
    )

    losses = -(
        labels * np.log(probabilities)
        + (1.0 - labels)
        * np.log1p(-probabilities)
    )

    assert np.isfinite(losses).all()
    assert np.all(losses >= 0)

    return losses


def evaluate_membership(
    member_labels,
    member_probabilities,
    non_member_labels,
    non_member_probabilities
):

    member_losses = binary_losses(
        member_labels,
        member_probabilities
    )

    non_member_losses = binary_losses(
        non_member_labels,
        non_member_probabilities
    )

    assert len(member_losses) == MEMBER_COUNT

    assert (
        len(non_member_losses)
        == NON_MEMBER_COUNT
    )

    membership_labels = np.concatenate([
        np.ones(
            len(member_losses),
            dtype=np.int64
        ),
        np.zeros(
            len(non_member_losses),
            dtype=np.int64
        )
    ])

    membership_scores = -np.concatenate([
        member_losses,
        non_member_losses
    ])

    attack_auc = float(
        roc_auc_score(
            membership_labels,
            membership_scores
        )
    )

    member_mean_loss = float(
        np.mean(member_losses)
    )

    non_member_mean_loss = float(
        np.mean(non_member_losses)
    )

    loss_gap = (
        non_member_mean_loss
        - member_mean_loss
    )

    assert 0 <= attack_auc <= 1

    # Return aggregate results only.
    # Do not persist individual probabilities,
    # losses, membership labels or student IDs.

    return {
        "attack_method": "Loss-based MIA",
        "attack_seed": ATTACK_SEED,
        "member_records": len(member_losses),
        "non_member_records": len(non_member_losses),
        "total_attack_records": len(membership_labels),
        "member_mean_loss": member_mean_loss,
        "non_member_mean_loss": non_member_mean_loss,
        "loss_gap": float(loss_gap),
        "attack_roc_auc": attack_auc,
        "chance_reference": 0.5,
    }


def print_membership_results(results):

    print("\nMembership inference results")
    print("-" * 60)

    print("Attack method:", results["attack_method"])
    print("Attack seed:", results["attack_seed"])

    print(
        "Member records:",
        results["member_records"]
    )

    print(
        "Non-member records:",
        results["non_member_records"]
    )

    print(
        "Total attack records:",
        results["total_attack_records"]
    )

    print(
        f"Member mean loss: "
        f"{results['member_mean_loss']:.6f}"
    )

    print(
        f"Non-member mean loss: "
        f"{results['non_member_mean_loss']:.6f}"
    )

    print(
        f"Loss gap: "
        f"{results['loss_gap']:.6f}"
    )

    print(
        f"Attack ROC-AUC: "
        f"{results['attack_roc_auc']:.6f}"
    )


def main():

    print("=" * 60)
    print("MAC5043 MEMBERSHIP INFERENCE VERIFICATION")
    print("=" * 60)

    print("Attack method: Loss-based MIA")
    print("Attack sampling seed:", ATTACK_SEED)

    first = sample_member_indices(16783)
    second = sample_member_indices(16783)

    assert np.array_equal(first, second)

    print("\nMember sampling checks")
    print("-" * 60)

    print("Training records: 16783")
    print("Sampled member records:", len(first))
    print("Duplicate member indices: 0")
    print("Sampling reproducibility: PASSED")

    # Synthetic data only for unit verification.
    # These are not actual OULAD privacy results.

    labels = np.arange(MEMBER_COUNT) % 2

    confident = np.where(
        labels == 1, 0.95, 0.05
    )

    uncertain = np.full(
        NON_MEMBER_COUNT, 0.5
    )

    chance = evaluate_membership(
        labels,
        uncertain,
        labels,
        uncertain
    )

    assert np.isclose(
        chance["attack_roc_auc"], 0.5
    )

    print("\nSynthetic chance-level test")

    print(
        f"Attack ROC-AUC: "
        f"{chance['attack_roc_auc']:.6f}"
    )

    print("Chance-level verification: PASSED")

    separated = evaluate_membership(
        labels,
        confident,
        labels,
        uncertain
    )

    assert np.isclose(
        separated["attack_roc_auc"], 1.0
    )

    print("\nSynthetic separability test")

    print(
        f"Attack ROC-AUC: "
        f"{separated['attack_roc_auc']:.6f}"
    )

    print("Perfect separation verification: PASSED")

    # Check numerical stability at probability
    # boundaries.

    boundary_losses = binary_losses(
        [0, 1, 0, 1],
        [0, 1, 1, 0]
    )

    assert np.isfinite(boundary_losses).all()

    print("\nNumerical stability: PASSED")

    print("=" * 60)
    print("All MIA module checks passed.")
    print("Synthetic verification only.")
    print("Actual model privacy evaluation pending.")
    print("=" * 60)


if __name__ == "__main__":
    main()
