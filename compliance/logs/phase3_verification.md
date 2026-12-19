# Phase 3: Proposed Method Implementation Verification

Verification date: 19 December 2026.

## 1. Implemented Components

The proposed privacy-aware learning analytics framework

implements the following components:

- PostgreSQL relational data management.

- Day-60 dataset integration and feature extraction.

- Restricted analyst access through a minimised database view.

- Exclusion of student identifiers and future outcome labels

&#x20; from model predictors.

- Non-private Random Forest and matched neural network baselines.

- Differentially private neural network training using Opacus.

- Local federated learning simulation using Flower and FedAvg.

DP-SGD and FedAvg are evaluated as separate approaches.

## 2. DP-SGD Configuration

| Parameter | Configuration |

|---|---|

| Dataset | OULAD |

| Observation window | Day 0-60 |

| Privacy unit | Student |

| Architecture | 136-64-32-1 |

| Optimiser | Adam |

| Learning rate | 0.001 |

| Batch size | 256 |

| Epochs | 30 |

| Target epsilon | 1, 3, 5, 10 |

| Delta | 0.000001 |

| Clipping norm | 1.0 |

| Accountant | RDP |

| Poisson sampling | Enabled |

| Model seeds | 42, 43, 44, 45, 46 |

| Split seed | 42 |

Privacy parameters are supplied through experiment

configuration files.

## 3. DP-SGD Algorithm

Algorithm 1: Differentially Private Neural Network Training

Input:

&#x20;   Fixed student-level training partition

&#x20;   Target epsilon

&#x20;   Delta

&#x20;   Maximum gradient norm C

&#x20;   Number of training epochs

&#x20;   Model seed

Procedure:

&#x20;   1. Load the Day-60 modelling dataset.

&#x20;   2. Exclude student identifiers and outcome labels

&#x20;      from model predictors.

&#x20;   3. Apply fixed feature hashing and numerical scaling.

&#x20;   4. Initialise the neural network and optimiser.

&#x20;   5. Initialise the Opacus RDP privacy accountant.

&#x20;   6. Calibrate the Gaussian noise multiplier according

&#x20;      to the requested privacy parameters.

&#x20;   7. Enable the private optimiser and Poisson sampling.

&#x20;   8. For every sampled batch within each training epoch:

&#x20;      a. Obtain a sampled training batch.

&#x20;      b. Calculate per-sample gradients.

&#x20;      c. Clip each per-sample gradient to norm C.

&#x20;      d. Aggregate the clipped gradients.

&#x20;      e. Add calibrated Gaussian noise.

&#x20;      f. Scale gradients and update model parameters.

&#x20;      g. Update the privacy accountant.

&#x20;   9. Record achieved epsilon after each epoch.

&#x20;   10. Verify the final achieved epsilon against its target.

&#x20;   11. Evaluate predictive performance on the validation

&#x20;       and test partitions.

&#x20;   12. Save aggregate experimental results.

Output:

&#x20;   Predictive metrics, privacy accounting values,

&#x20;   training duration and experimental configuration.

## 4. FedAvg Algorithm

Algorithm 2: Federated Averaging

Input:

&#x20;   Fixed training partition

&#x20;   Five simulated clients

&#x20;   Ten communication rounds

&#x20;   Three local epochs per round

Procedure:

&#x20;   1. Partition training records across five clients

&#x20;      using the fixed partition seed.

&#x20;   2. Initialise the global neural network.

&#x20;   3. For each communication round:

&#x20;      a. Distribute global model parameters to clients.

&#x20;      b. Train each local model using client-specific data.

&#x20;      c. Collect updated local model parameters.

&#x20;      d. Aggregate client models using sample-size weights.

&#x20;      e. Update the global model.

&#x20;   4. Evaluate the final global model.

&#x20;   5. Record predictive metrics, convergence and

&#x20;      computational performance.

Output:

&#x20;   Global model evaluation and aggregate results.

The federated implementation is a local simulation.

It does not establish formal differential privacy or

secure aggregation guarantees.

## 5. Privacy Unit Test Verification

Execution date: 19 December 2026.

| Test | Result |

|---|---|

| Model architecture | PASSED |

| Per-sample gradient clipping | PASSED |

| Gaussian noise addition | PASSED |

| Noise calibration epsilon 1 | PASSED |

| Noise calibration epsilon 3 | PASSED |

| Noise calibration epsilon 5 | PASSED |

| Noise calibration epsilon 10 | PASSED |

| Privacy accounting progression | PASSED |

| Private training integration | PASSED |

Total: 9 passed, 0 failed, 7 warnings.

Execution duration: 12.20 seconds.

## 6. Small-scale Private Training Verification

The private training integration test uses 256 synthetic

records, 136 features, batch size 32, two training epochs,

target epsilon 3 and an RDP privacy accountant.

The test executes the private optimiser, gradient clipping,

noise addition and private training integration.

Result: PASSED.

This provides synthetic smoke-test evidence. It does not

establish when the smoke test was first executed relative

to the original historical experiments.

## 7. Full Privacy Parameter Sweep

| Target epsilon | Seeds | Runs |

|---|---|---|

| 1 | 42-46 | 5/5 |

| 3 | 42-46 | 5/5 |

| 5 | 42-46 | 5/5 |

| 10 | 42-46 | 5/5 |

Total configuration verification: PASSED (20/20).

## 8. Achieved Privacy Budgets

| Target epsilon | Achieved epsilon | Noise multiplier | Status |

|---|---|---|---|

| 1 | 0.992908 | 3.203125 | PASSED |

| 3 | 2.994534 | 1.347656 | PASSED |

| 5 | 4.996318 | 1.003418 | PASSED |

| 10 | 9.998779 | 0.746155 | PASSED |

All 20 original DP-SGD runs met their individual

target epsilon values.

Retrospective privacy accounting reconstruction covered

40 result files, including 20 original training runs

and 20 controlled retraining runs.

- Reconstructed epoch accounting values: 1200.

- Reconstructed steps per epoch: 66.

- Reconstructed steps per run: 1980.

- Maximum absolute numerical error: 0.0.

- Numerical tolerance: 1e-8.

## 9. Limitations and Implementation Scope

- Privacy budgets apply per training mechanism under

&#x20; the stated fixed-partition assumptions.

- Cumulative privacy across experiments and releases

&#x20; has not been established.

- Historical optimiser steps were reconstructed rather

&#x20; than independently logged during training.

- Secure random number generation is disabled for

&#x20; research experimentation.

- The implementation is not a production deployment.

- Federated clients are simulated locally.

- Secure aggregation is not implemented.

- FedAvg does not provide formal differential privacy.

- Upstream cohort selection and label-stratified splitting

&#x20; are outside the individual training-mechanism accounting.

- Original model configurations were preserved following

&#x20; supplementary Phase 2 hyperparameter optimisation.

## 10. Evidence Files

- src/train_dp_sgd.py

- src/train_fedavg.py

- src/prepare_neural_data.py

- src/prepare_federated_data.py

- tests/test_privacy_controls.py

- configs/

- results/dp_sgd_summary_20_runs.json

- results/fedavg_summary_5_runs.json

- results/privacy_accounting_verification_40_runs.json

- results/tables_35_runs/04_privacy_accounting.md

- compliance/logs/privacy_control_tests.xml

- compliance/logs/phase1_verification.md

- compliance/logs/phase2_verification.md
