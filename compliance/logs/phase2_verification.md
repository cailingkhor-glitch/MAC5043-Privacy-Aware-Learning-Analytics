# Phase 2: Baseline Reproduction and Literature Comparison

Verification date: 19 December 2026.

## 1. Baseline Implementation

Three baseline methods were implemented using the OULAD Day-60 modelling dataset:

- Random Forest: non-private conventional machine learning baseline.

- Matched Neural Network: non-private neural baseline for comparison with DP-SGD.

- FedAvg: literature-based federated learning baseline.

Each method was evaluated using five model seeds: 42, 43, 44, 45 and 46.

## 2. Dataset Partitioning

All three methods used the same dataset partition configuration.

| Partition | Records |

|---|---:|

| Training | 16,783 |

| Validation | 3,597 |

| Testing | 3,597 |

| Total | 23,977 |

The split seed was fixed at 42. The observation window was restricted to Day 0-60.

## 3. Baseline Configuration Verification

| Parameter | Random Forest | Neural Network | FedAvg |

|---|---|---|---|

| Trees | 200 | Not applicable | Not applicable |

| Architecture | Not applicable | 136-64-32-1 | 136-64-32-1 |

| Optimiser | Not applicable | Adam | Adam |

| Learning rate | Not applicable | 0.001 | 0.001 |

| Batch size | Not applicable | 256 | 256 |

| Training epochs | Not applicable | 30 | 3 per round |

| Clients | Not applicable | Not applicable | 5 |

| Communication rounds | Not applicable | Not applicable | 10 |

| Split seed | 42 | 42 | 42 |

The configuration consistency test produced the following results:

- Random Forest: PASSED (5/5).

- Neural Network: PASSED (5/5).

- FedAvg: PASSED (5/5).

- Total configuration verification: PASSED (15/15).

The Random Forest configuration follows the baseline documented in Assignment 2. Fixed model configurations were retained across the experimental seeds.

Source-code inspection identified model fitting and optimiser updates before validation and test metric generation. The original experiments used fixed configurations. A supplementary systematic validation-only hyperparameter search was completed on 19 December 2026, covering 12 candidate configurations and 60 training runs.

## 4. Baseline Test Results

Results are reported as mean plus or minus standard deviation across five model seeds.

| Method | Accuracy (%) | ROC-AUC | F1-score | Training time (s) |

|---|---:|---:|---:|---:|

| Random Forest | 71.25 ± 0.24 | 0.7629 ± 0.0019 | 0.6194 ± 0.0045 | 3.92 ± 0.10 |

| Matched Neural Network | 69.83 ± 0.35 | 0.7456 ± 0.0024 | 0.5907 ± 0.0095 | 7.14 ± 0.37 |

| FedAvg | 69.61 ± 0.28 | 0.7419 ± 0.0005 | 0.5844 ± 0.0095 | 7.58 ± 0.22 |

## 5. Comparison with Published Literature

Kovor et al. (2026), included in the Peer Review assignment and Assignment 2, evaluated federated learning for student-risk prediction using OULAD, including FedAvg and multilayer perceptron models.

The current implementation adopts the FedAvg algorithm as a literature-based methodological baseline.

| Characteristic | Kovor et al. (2026) | Current Case Study |

|---|---|---|

| Dataset | OULAD | OULAD |

| Algorithm | FedAvg MLP | FedAvg MLP |

| Simulated clients | 5 | 5 |

| Communication rounds | 10 | 10 |

| Local epochs | 10 | 3 |

| Experimental seeds | 10 | 5 |

| Train/validation/test split | 60/20/20 | 70/15/15 |

| ROC-AUC | 0.938, reported IID scenario ROC curve | 0.7419, five-seed mean |

The observed ROC-AUC difference is approximately 0.1961, equivalent to 19.61 percentage points.

Potential explanations include:

- Different dataset preparation and cohort-selection procedures.

- Restriction of the current case study to Day-60 predictors.

- Different feature engineering and model input dimensions.

- Inclusion of assessment-related predictors in the published study.

- Differences in class imbalance treatment, including SMOTE in the published study.

- Different local training epochs and dataset partitions.

These differences prevent a direct like-for-like numerical comparison. The observed discrepancy does not establish that either implementation is universally superior.

The current FedAvg model achieved approximately 99.51% of the matched centralised neural network's mean ROC-AUC on the same local evaluation protocol.

## 6. Limitations

The literature baseline is a methodological adaptation rather than an exact reproduction of the published experimental pipeline.

Supplementary systematic hyperparameter optimisation was completed after the original experiments. Original configurations and results were retained to preserve the existing matched privacy comparisons. The newly selected configurations were not evaluated on the test set.

The federated experiments use simulated clients on a local computer. FedAvg does not provide a formal differential privacy guarantee, and secure aggregation was not implemented.

## 7. Evidence Files

- configs/E01.json

- configs/E04.json

- configs/E19.json

- results/random_forest_summary_5_runs.json

- results/neural_network_summary_5_runs.json

- results/fedavg_summary_5_runs.json

- src/train_random_forest.py

- src/train_neural_network.py

- src/train_fedavg.py

- src/prepare_neural_data.py

- src/prepare_federated_data.py

## 8. Reference

D. K. Kovor, E. O. Osei, and E. N. Agyemang, "Federated learning for privacy-preserving at-risk student prediction in health professional education: A multi-scenario evaluation of FedAvg and FedProx," Computers and Education: Artificial Intelligence, vol. 11, Art. no. 100660, 2026, doi: 10.1016/j.caeai.2026.100660.

## 9. Supplementary Hyperparameter Optimisation

Date: 19 December 2026.

- Candidate configurations: 12/12 completed.
- Training runs: 60/60 completed.
- Seeds: 42, 43, 44, 45 and 46.
- Training records: 16783.
- Validation records: 3597.
- Reserved test records: 3597.
- Selection criterion: mean validation ROC-AUC.
- Test evaluation: not performed.

| Model | Original validation AUC | Selected validation AUC | Improvement |
|---|---:|---:|---:|
| Random Forest | 0.775581 | 0.778939 | 0.003358 |
| Neural Network | 0.763158 | 0.767316 | 0.004158 |
| FedAvg | 0.766887 | 0.766887 | 0.000000 |

Selected Random Forest: 300 trees, maximum depth 10.

Selected Neural Network: learning rate 0.0005.

Selected FedAvg: learning rate 0.001.

The optimisation was supplementary and retrospective. Original experimental configurations and results were retained. Validation improvements do not establish held-out test performance.

Evidence: src/tune_baselines.py and results/baseline_tuning_validation.json.
