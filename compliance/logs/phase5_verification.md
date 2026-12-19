# Phase 5: Computational Efficiency and Scalability Verification

Verification date: 20 December 2026.

## 1. Verification Objective

Phase 5 evaluates the computational efficiency and scalability of the privacy-aware learning analytics framework.

The evaluation covers:

- Model training duration.

- Peak process memory.

- Model payload storage.

- Serialized model storage.

- Estimated federated communication volume.

- Scalability across different simulated client counts.

- Hardware and software environment.

Original experimental configurations and results were preserved.

## 2. Computing Environment

| Component | Specification |

|---|---|

| Processor | AMD Ryzen 9 8945H |

| Physical cores | 8 |

| Logical processors | 16 |

| Physical memory | 31.29 GiB |

| Computing device | CPU |

| Operating system | Windows 11 Home, 64-bit |

| Python | 3.13.5 |

| PostgreSQL | 17.12 |

| PyTorch | 2.15.0+cpu |

| Opacus | 1.6.0 |

| Flower | 1.46.0 |

| Scikit-learn | 1.9.1 |

| psutil | 7.2.2 |

Additional environment information is available in

compliance/logs/efficiency_environment.md.

## 3. Training Duration

Original training duration was evaluated across five model seeds: 42, 43, 44, 45 and 46.

| Configuration | Mean training time (s) | Sample SD (s) |

|---|---:|---:|

| Random Forest | 3.9248 | 0.0971 |

| Matched Neural Network | 7.1438 | 0.3704 |

| DP-SGD (epsilon=1) | 17.2383 | 1.8350 |

| DP-SGD (epsilon=3) | 17.3062 | 0.7662 |

| DP-SGD (epsilon=5) | 18.0400 | 0.4450 |

| DP-SGD (epsilon=10) | 17.6472 | 0.7765 |

| FedAvg | 7.5782 | 0.2220 |

DP-SGD introduced additional computational overhead associated with per-sample gradient processing, gradient clipping, noise addition and privacy accounting.

The designated epsilon=1 configuration required approximately 141.30% additional training time compared with the matched neural baseline.

The research-specific computational overhead threshold of 30% was not met.

## 4. Peak Process Memory

Peak process memory was measured using representative runs with model seed 42.

| Configuration | Run ID | Peak memory (MiB) |

|---|---|---:|

| Random Forest | E01 | 356.00 |

| Matched Neural Network | E04 | 473.89 |

| DP-SGD (epsilon=1) | E07 | 481.46 |

| DP-SGD (epsilon=3) | E10 | 480.89 |

| DP-SGD (epsilon=5) | E13 | 482.49 |

| DP-SGD (epsilon=10) | E16 | 482.79 |

| FedAvg | E19 | 479.71 |

Peak process memory includes imports and data preparation. PostgreSQL server memory is excluded.

These measurements are representative single-run observations rather than five-seed statistical summaries.

## 5. Supplementary Model Storage Measurement

A supplementary storage profiling script was implemented to address model storage measurement across all seven configurations.

The script used private copies of the original training scripts and experiment configurations.

Serialization was performed using in-memory buffers. Trained model weights were not exported by the supplementary storage measurement.

### 5.1 Measurement Method

| Model family | Payload measurement | Serialization method |

|---|---|---|

| Random Forest | Tree node and value arrays | Fitted pipeline using Python pickle |

| Matched Neural Network | Model parameter tensors | PyTorch state dictionary |

| DP-SGD | Underlying model parameter tensors | PyTorch state dictionary |

| FedAvg | Global model parameter tensors | PyTorch state dictionary |

All neural configurations contain 10,881 parameters.

The Random Forest configuration contains 200 fitted trees.

### 5.2 Storage Results

| Configuration | Payload (bytes) | Serialized model (bytes) | Serialized size (KiB) |

|---|---:|---:|---:|

| Random Forest | 127167840 | 127385149 | 124399.5596 |

| Matched Neural Network | 43524 | 46293 | 45.2080 |

| DP-SGD (epsilon=1) | 43524 | 46293 | 45.2080 |

| DP-SGD (epsilon=3) | 43524 | 46293 | 45.2080 |

| DP-SGD (epsilon=5) | 43524 | 46293 | 45.2080 |

| DP-SGD (epsilon=10) | 43524 | 46293 | 45.2080 |

| FedAvg | 43524 | 46293 | 45.2080 |

The serialized Random Forest pipeline occupied approximately 121.48 MiB.

Each serialized neural model occupied approximately 45.21 KiB.

The serialized Random Forest pipeline was approximately 2752 times larger than the serialized neural models under the selected serialization methods.

The additional serialized bytes were 217309 for Random Forest and 2769 for each neural configuration.

Identical storage sizes across the six neural configurations reflect their matched architecture and parameter count.

Differential privacy introduced additional training overhead but did not increase the measured final neural model storage size under the selected architecture and serialization method.

### 5.3 Storage Verification

- Python syntax verification: passed.

- Dry-run instrumentation verification: 7/7 passed.

- Representative Random Forest functional test: passed.

- Full storage profiling execution: 7/7 passed.

- Aggregate storage result generation: passed.

- Storage table inspection: completed.

- Storage figure visual inspection: completed.

- Original source, configuration and result file integrity checks: passed.

- Trained weights exported by the storage measurement: no.

The storage comparison figure uses a logarithmic scale to accommodate the substantial difference between Random Forest pipeline storage and neural model storage.

## 6. Supplementary Differential Privacy Accounting

Each of the four supplementary DP-SGD storage profiling runs satisfied its individual target privacy budget.

| Target epsilon | Achieved epsilon | Status |

|---|---:|---|

| 1 | 0.992908 | Passed |

| 3 | 2.994534 | Passed |

| 5 | 4.996318 | Passed |

| 10 | 9.998779 | Passed |

Delta was fixed at 0.000001.

These supplementary runs are outside the original historical accounting reconstruction of 40 DP-SGD files.

No cumulative privacy guarantee is claimed.

Secure randomness remained disabled for research experimentation.

## 7. Federated Learning Scalability

FedAvg was evaluated with 2, 5 and 10 simulated clients while maintaining a fixed dataset, model architecture and model seed.

| Clients | Training time (s) | Peak memory (MiB) | Test ROC-AUC | Estimated communication (MiB) |

|---|---:|---:|---:|---:|

| 2 | 8.42 | 485.02 | 0.7458 | 1.6603 |

| 5 | 9.12 | 480.28 | 0.7420 | 4.1508 |

| 10 | 8.95 | 485.33 | 0.7245 | 8.3015 |

The estimated communication volume increased with the number of clients.

Increasing simulated client counts was associated with lower predictive ROC-AUC in these representative experiments.

Training duration and peak process memory remained relatively stable within the local simulation.

These findings are exploratory and do not establish statistical significance.

## 8. Communication Volume Estimation

Communication volume was estimated using:

Communication bytes = parameter bytes x clients x rounds x 2

The factor of two represents one parameter upload and one download per client per round.

For five clients and ten communication rounds:

43524 x 5 x 10 x 2 = 4352400 bytes.

This corresponds to approximately 4.150772 MiB.

Actual distributed network traffic, protocol overhead, latency and secure aggregation overhead were not measured.

## 9. Evidence Files

- compliance/logs/efficiency_environment.md

- compliance/logs/efficiency_scalability_verification.md

- results/tables_35_runs/05_computational_performance.md

- results/tables_35_runs/10_peak_memory_comparison.csv

- results/tables_35_runs/11_fedavg_scalability.csv

- results/tables_35_runs/13_model_storage_comparison.csv

- results/tables_35_runs/13_model_storage_comparison.md

- results/figures_35_runs/05_training_time.png

- results/figures_35_runs/10_model_storage_comparison.png

- scripts/profile_model_storage.py

- src/summarise_model_storage.py

Individual supplementary retraining results and storage profiling files are retained in a separate private evidence workspace.

## 10. Limitations

Training duration measurements are hardware-dependent.

Peak process memory excludes PostgreSQL server memory.

Storage measurements use one representative run per configuration and do not establish statistical variation across model seeds.

Random Forest serialization includes the fitted preprocessing pipeline, whereas neural storage measurements use the underlying model state dictionary. These are different serialization scopes.

The storage measurements exclude optimizer state, database storage, backup storage, complete deployment storage and retained client-side model copies.

Additional serialized bytes represent the difference between the selected underlying payload and serialized representation, not solely serialization-format overhead.

Federated communication volume is estimated rather than measured using a distributed network.

The scalability experiments are local simulations and do not establish production scalability.

Complete execution of the earlier reusable efficiency and scalability profiling runner remains unverified; the supplementary storage profiling runner completed all seven configurations.

Additional DP-SGD training consumes privacy budget outside the original historical per-run accounting scope.

The storage results and other aggregate evaluation statistics are not established as formally differentially private releases.

## 11. Final Phase 5 Outcome

| Requirement | Outcome |

|---|---|

| Training duration | Completed |

| Peak process memory | Completed |

| Model payload storage | Completed |

| Serialized model storage | Completed |

| Federated communication volume | Estimated |

| Client-count scalability | Evaluated |

| Hardware and software environment | Documented |

| Efficiency comparison tables | Generated |

| Model storage comparison figure | Generated |

| Original experimental results | Preserved |

Phase 5 technical measurements and supplementary storage verification have been completed within the defined research scope.

The computational overhead acceptance threshold was not met.

The results establish experimental computational characteristics rather than production deployment readiness.
