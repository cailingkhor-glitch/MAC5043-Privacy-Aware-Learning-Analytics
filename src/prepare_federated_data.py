
"""
MAC5043 Final Case Study
Phase 6: Federated Learning client partitioning.

Creates reproducible, balanced random partitions
for simulated federated clients.
"""

import numpy as np


def partition_clients(
    num_records,
    num_clients=5,
    partition_seed=42
):
    if num_clients < 1:
        raise ValueError("Number of clients must be positive.")

    if num_records < num_clients:
        raise ValueError("Insufficient training records.")

    rng = np.random.default_rng(partition_seed)

    indices = rng.permutation(num_records)

    partitions = np.array_split(indices, num_clients)

    combined = np.concatenate(partitions)

    # Verify complete allocation
    assert len(combined) == num_records

    # Verify no duplicate records
    assert len(np.unique(combined)) == num_records

    # Verify no missing or invalid indices
    assert np.array_equal(
        np.sort(combined),
        np.arange(num_records)
    )

    # Verify balanced client sizes
    sizes = [len(part) for part in partitions]

    assert max(sizes) - min(sizes) <= 1

    return partitions


def main():

    num_records = 16783
    num_clients = 5
    partition_seed = 42

    print("=" * 60)
    print("MAC5043 FEDERATED CLIENT PARTITION VERIFICATION")
    print("=" * 60)

    print("Training records:", num_records)
    print("Number of clients:", num_clients)
    print("Partition seed:", partition_seed)
    print("Partition strategy: Random balanced IID approximation")

    partitions = partition_clients(
        num_records,
        num_clients,
        partition_seed
    )

    print("\nClient distribution")
    print("-" * 60)

    for client_id, indices in enumerate(partitions, start=1):

        percentage = len(indices) / num_records * 100

        print(
            f"Client {client_id}: "
            f"{len(indices):,} records "
            f"({percentage:.2f}%)"
        )

    repeated_partitions = partition_clients(
        num_records,
        num_clients,
        partition_seed
    )

    assert all(
        np.array_equal(first, second)
        for first, second in zip(
            partitions,
            repeated_partitions
        )
    )

    print("\nPartition integrity verification")
    print("-" * 60)

    print("Total allocated records:", sum(map(len, partitions)))
    print("Missing indices: 0")
    print("Duplicate indices: 0")
    print("Balanced client sizes: PASSED")
    print("Partition reproducibility: PASSED")

    print("=" * 60)
    print("All client partition checks passed.")
    print("=" * 60)


if __name__ == "__main__":
    main()
