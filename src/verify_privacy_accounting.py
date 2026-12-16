
"""
MAC5043 Final Case Study
PR4: Retrospective RDP privacy accounting verification.

Verifies 40 DP-SGD result files without retraining.
Historical accounting steps are reconstructed, not directly logged.
"""

import json
import math
from pathlib import Path
from functools import lru_cache

import opacus
from opacus.accountants import RDPAccountant


ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"

GROUPS = {
    1: ["E07", "E08", "E09", "E26", "E27"],
    3: ["E10", "E11", "E12", "E28", "E29"],
    5: ["E13", "E14", "E15", "E30", "E31"],
    10: ["E16", "E17", "E18", "E32", "E33"],
}

SEEDS = [42, 43, 44, 45, 46]

TOLERANCE = 1e-8
EXPECTED_EPOCHS = 30
EXPECTED_STEPS_PER_EPOCH = 66


@lru_cache(maxsize=None)
def reconstruct(noise, rate, delta, steps, epochs):

    accountant = RDPAccountant()
    values = []

    for epoch in range(1, epochs + 1):

        for _ in range(steps):
            accountant.step(
                noise_multiplier=noise,
                sample_rate=rate,
            )

        values.append(
            accountant.get_epsilon(delta=delta)
        )

    return values


def verify_file(path, run_id, target, seed):

    data = json.loads(
        path.read_text(encoding="utf-8-sig")
    )

    assert data["run_id"] == run_id
    assert data["random_seed"] == seed
    assert data["split_seed"] == 42
    assert data["target_epsilon"] == target
    assert data["delta"] == 1e-6
    assert data["max_grad_norm"] == 1.0
    assert data["privacy_unit"] == "Student"
    assert data["privacy_accountant"].upper() == "RDP"
    assert data["poisson_sampling"] is True
    assert data["privacy_budget_passed"] is True

    noise = data["noise_multiplier"]
    rate = data["sample_rate"]
    delta = data["delta"]
    epochs = data["epochs"]

    assert math.isfinite(noise) and noise > 0
    assert math.isfinite(rate) and 0 < rate <= 1
    assert epochs == EXPECTED_EPOCHS

    steps = round(1 / rate)

    assert steps == EXPECTED_STEPS_PER_EPOCH
    assert math.isclose(
        rate,
        1 / steps,
        rel_tol=0,
        abs_tol=TOLERANCE,
    )

    history = data["training_history"]

    assert len(history) == epochs

    reconstructed = reconstruct(
        noise, rate, delta, steps, epochs
    )

    errors = []

    for epoch, (recorded, calculated) in enumerate(
        zip(history, reconstructed), start=1
    ):

        assert recorded["epoch"] == epoch

        original = recorded["epsilon"]

        assert math.isfinite(original)
        assert math.isfinite(calculated)

        error = abs(original - calculated)
        errors.append(error)

        assert error <= TOLERANCE, (
            f"{path.name}: epoch {epoch}, "
            f"recorded={original}, "
            f"reconstructed={calculated}"
        )

    achieved = data["achieved_epsilon"]

    assert math.isfinite(achieved)
    assert 0 < achieved <= target

    assert abs(
        achieved - reconstructed[-1]
    ) <= TOLERANCE

    print(
        f"{path.name}: PASSED | "
        f"epsilon={achieved:.6f} | "
        f"epochs={epochs} | "
        f"max error={max(errors):.3e}"
    )

    return {
        "file": path.name,
        "run_id": run_id,
        "model_seed": seed,
        "target_epsilon": target,
        "recorded_epsilon": achieved,
        "reconstructed_epsilon": reconstructed[-1],
        "delta": delta,
        "noise_multiplier": noise,
        "sample_rate": rate,
        "epochs_verified": epochs,
        "reconstructed_steps_per_epoch": steps,
        "reconstructed_steps_per_run": steps * epochs,
        "maximum_absolute_error": max(errors),
        "status": "PASSED",
    }


def main():

    print("=" * 75)
    print("MAC5043 FINAL CASE STUDY")
    print("PR4: RETROSPECTIVE PRIVACY ACCOUNTING VERIFICATION")
    print("=" * 75)

    print("Opacus version:", opacus.__version__)
    print("Privacy accountant: RDP")
    print("Numerical tolerance:", TOLERANCE)
    print("Model retraining: Not required")
    print()

    expected_files = set()
    verified = []

    for target, run_ids in GROUPS.items():

        assert len(run_ids) == len(SEEDS)

        for run_id, seed in zip(run_ids, SEEDS):

            for suffix in ["dp_sgd", "mia_dp_sgd"]:

                filename = f"{run_id}_{suffix}.json"
                expected_files.add(filename)

                path = RESULTS / filename

                assert path.is_file(), (
                    f"Missing result: {filename}"
                )

                verified.append(
                    verify_file(
                        path, run_id, target, seed
                    )
                )

    actual_files = {
        path.name
        for path in RESULTS.glob("E*_dp_sgd.json")
    }

    assert actual_files == expected_files
    assert len(verified) == 40

    original_count = sum(
        "_mia_" not in item["file"]
        for item in verified
    )

    mia_count = sum(
        "_mia_" in item["file"]
        for item in verified
    )

    total_epochs = sum(
        item["epochs_verified"]
        for item in verified
    )

    max_error = max(
        item["maximum_absolute_error"]
        for item in verified
    )

    assert original_count == 20
    assert mia_count == 20
    assert total_epochs == 1200
    assert max_error <= TOLERANCE

    summary = {
        "requirement": "PR4",
        "verification_type": "Retrospective RDP reconstruction",
        "opacus_version": opacus.__version__,
        "original_training_files": original_count,
        "mia_retraining_files": mia_count,
        "total_files_verified": len(verified),
        "total_epoch_values_verified": total_epochs,
        "reconstructed_steps_per_epoch": 66,
        "reconstructed_steps_per_run": 1980,
        "numerical_tolerance": TOLERANCE,
        "maximum_absolute_error": max_error,
        "direct_historical_step_logging": False,
        "model_retraining_performed": False,
        "privacy_scope": "Individual training mechanism under fixed-partition assumptions",
        "cumulative_privacy_accounting": False,
        "status": "PASSED",
        "verified_results": verified,
    }

    output = RESULTS / "privacy_accounting_verification_40_runs.json"

    output.write_text(
        json.dumps(
            summary,
            indent=2,
            allow_nan=False,
        ) + "\n",
        encoding="utf-8",
    )

    print()
    print("=" * 75)
    print("FINAL PRIVACY ACCOUNTING VERIFICATION")
    print("=" * 75)
    print("Original training files:", original_count)
    print("MIA retraining files:", mia_count)
    print("Total files verified:", len(verified))
    print("Epoch values verified:", total_epochs)
    print("Reconstructed steps per epoch: 66")
    print("Reconstructed steps per run: 1980")
    print("Maximum absolute error:", max_error)
    print("Numerical tolerance:", TOLERANCE)
    print("Privacy budget verification: PASSED")
    print("Retrospective RDP reconstruction: PASSED")
    print("Direct historical step logging: Not available")
    print("Model retraining: Not performed")
    print("Original experiment results preserved.")
    print("Results saved to:", output)
    print("=" * 75)


if __name__ == "__main__":
    main()
