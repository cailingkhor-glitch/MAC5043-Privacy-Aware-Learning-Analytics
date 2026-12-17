# Computational Efficiency and Scalability Verification

Date: 17 December 2026

## 1. Execution Summary

- Computational efficiency profiling: 7/7 configurations completed.

- FedAvg scalability evaluation: 3/3 configurations completed.

- Reusable profiling script: implemented.

- Python syntax verification: passed.

- Dry-run verification: 10/10 configurations passed.

- Representative functional verification: 2/2 configurations passed.

- Original experimental results preserved.

- Supplementary experiments executed in isolated private workspaces.

## 2. Computational Efficiency Findings

Random Forest demonstrated the lowest training duration and peak process memory among the evaluated configurations.

DP-SGD introduced additional computational overhead compared with the matched non-private neural network. The four representative DP-SGD configurations required approximately 17.22-18.94 seconds of training and 480.89-482.79 MiB of peak process memory.

These findings demonstrate the computational cost associated with privacy-preserving training.

## 3. FedAvg Scalability Findings

FedAvg was evaluated using 2, 5 and 10 simulated clients while maintaining a fixed dataset, model architecture, random seed, 10 communication rounds and three local epochs.

| Clients | Training time (s) | Peak memory (MiB) | Test accuracy | ROC-AUC | Estimated communication (MiB) |

|---|---:|---:|---:|---:|---:|

| 2 | 8.42 | 485.02 | 0.7084 | 0.7458 | 1.66 |

| 5 | 9.12 | 480.28 | 0.6981 | 0.7420 | 4.15 |

| 10 | 8.95 | 485.33 | 0.6783 | 0.7245 | 8.30 |

Increasing the number of clients resulted in higher estimated communication requirements and lower predictive performance in the evaluated configurations. Training duration and peak process memory remained relatively stable within the local simulation.

## 4. Functional Verification

The reusable profiling script was successfully executed for Random Forest E01 and FedAvg SC01.

Both experiments completed successfully, generated profiling JSON files and used the isolated reproduction database.

All four generated evidence files were confirmed to exist within the private profiling workspace.

## 5. Evidence

- results/tables_35_runs/10_peak_memory_comparison.csv

- results/tables_35_runs/11_fedavg_scalability.csv

- compliance/logs/efficiency_environment.md

- scripts/profile_case_study.py

- src/train_fedavg_scalability.py

- configs/SC01.json

- configs/SC02.json

- configs/SC03.json

## 6. Limitations

The supplementary profiling experiments used single-run measurements and therefore do not establish statistical significance.

Peak working set represents process-level memory rather than training-only memory.

Communication overhead represents estimated model parameter payloads rather than measured network traffic.

FedAvg was evaluated through local simulation rather than a real distributed deployment.

The reusable profiling script passed all ten dry-run configuration checks and two representative runtime tests. Full execution of all ten configurations through the reusable script remains unverified.

These supplementary evaluations do not replace or modify the original 35 training experiments and 35 membership inference evaluations.
