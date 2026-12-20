"""PR7 synthetic retention and controlled disposal verification."""

import hashlib
import tempfile
from pathlib import Path


def check(condition, message):
    if not condition:
        raise AssertionError(message)


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def eligible(record):
    return all([
        record["expired"],
        record["purpose_complete"],
        record["approved"],
        not record["hold"],
        record["backup_resolved"],
    ])


def main():

    print("=" * 60)
    print("MAC5043 PR7 RETENTION AND DISPOSAL VERIFICATION")
    print("=" * 60)

    # All approvals and retention states are simulated.
    # No existing research files are accessed or deleted.

    scenarios = [
        ("expired_recovery", True, True, True, False, True, True),
        ("expired_backup", True, True, True, False, True, True),
        ("active_assessment", True, False, True, False, True, False),
        ("approval_pending", True, True, False, False, True, False),
        ("retention_hold", True, True, True, True, True, False),
        ("backup_pending", True, True, True, False, False, False),
        ("retention_not_expired", False, True, True, False, True, False),
    ]

    records = []

    with tempfile.TemporaryDirectory(
        prefix="mac5043_pr7_synthetic_"
    ) as directory:

        root = Path(directory).resolve()

        for scenario in scenarios:

            name, expired, complete, approved, hold, backup, expected = scenario

            path = root / f"{name}.txt"

            path.write_text(
                f"Synthetic retention fixture: {name}\n",
                encoding="utf-8"
            )

            records.append({
                "name": name,
                "path": path,
                "expired": expired,
                "purpose_complete": complete,
                "approved": approved,
                "hold": hold,
                "backup_resolved": backup,
                "expected": expected,
                "hash": sha256(path),
            })

        print("\nSTAGE 1: Retention eligibility")

        for record in records:

            decision = eligible(record)

            check(
                decision == record["expected"],
                f'Eligibility failed: {record["name"]}'
            )

            status = "DELETE" if decision else "RETAIN"

            print(
                f'{record["name"]}: {status} - PASSED'
            )

        print("\nEligibility scenarios: 7/7 PASSED")

        print("\nSTAGE 2: Non-destructive dry run")

        plan = [
            record for record in records
            if eligible(record)
        ]

        check(len(plan) == 2, "Incorrect disposal plan")

        for record in records:
            check(
                record["path"].is_file(),
                "File missing during dry run"
            )
            check(
                sha256(record["path"]) == record["hash"],
                "File modified during dry run"
            )

        print("Eligible synthetic files: 2")
        print("Protected synthetic files: 5")
        print("Dry-run preservation: 7/7 PASSED")

        print("\nSTAGE 3: Controlled synthetic disposal")

        for record in plan:

            path = record["path"]

            check(
                path.parent.resolve() == root,
                "Disposal path outside sandbox"
            )

            check(
                not path.is_symlink(),
                "Symbolic link rejected"
            )

            check(
                eligible(record),
                "Disposal not authorised"
            )

            check(
                sha256(path) == record["hash"],
                "File changed after inspection"
            )

            path.unlink()

            check(
                not path.exists(),
                "Synthetic disposal unsuccessful"
            )

            print(
                f'{record["name"]}: DISPOSAL PASSED'
            )

        print("\nSTAGE 4: Protected file verification")

        retained = 0

        for record in records:

            if not eligible(record):

                check(
                    record["path"].is_file(),
                    "Protected fixture deleted"
                )

                check(
                    sha256(record["path"]) == record["hash"],
                    "Protected fixture modified"
                )

                retained += 1

                print(
                    f'{record["name"]}: PRESERVED'
                )

        check(retained == 5, "Protected count incorrect")

        print("\nControlled disposal: 2/2 PASSED")
        print("Protected file integrity: 5/5 PASSED")

    check(
        not root.exists(),
        "Synthetic workspace cleanup failed"
    )

    print("\nTemporary synthetic workspace cleanup: PASSED")
    print("Existing research files targeted: NO")
    print("Existing databases modified: NO")
    print("Real student records processed: NO")
    print("Institutional approval established: NO")
    print("Secure erasure established: NO")

    print("=" * 60)
    print("FINAL PR7 SYNTHETIC VERIFICATION: PASSED")
    print("=" * 60)


if __name__ == "__main__":
    main()