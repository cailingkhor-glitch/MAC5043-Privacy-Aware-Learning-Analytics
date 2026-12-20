\# PR4 Direct Privacy Accounting Verification



\## 1. Objective



This supplementary verification addresses the absence of

directly recorded optimizer steps in the historical DP-SGD

training and membership inference experiments.



The original experimental results and retrospective privacy

accounting evidence remain unchanged.



\## 2. Historical Privacy Accounting Evidence



The previous retrospective verification covered:



\- 20 original DP-SGD training experiments.

\- 20 DP-SGD membership inference retraining experiments.

\- 40 DP-SGD accounting result files in total.

\- 1,200 recorded epoch-level privacy accounting values.

\- 66 reconstructed optimization steps per epoch.

\- 1,980 reconstructed optimization steps per experiment.

\- Maximum absolute accounting error of 0.0.

\- Numerical verification tolerance of 1e-8.

\- Opacus version 1.6.0.



All historical target privacy budgets passed at delta = 1e-6.



Historical optimization steps were reconstructed rather than

directly recorded during the original experiments.



\## 3. Implementation Improvements



The following implementation files were updated:



\- src/train\_dp\_sgd.py

\- src/evaluate\_mia\_dp\_sgd.py



The improvements introduce:



\- Direct counting of successful optimizer.step() calls.

\- Per-epoch optimizer-step records.

\- Cumulative optimizer-step records.

\- Live RDP accountant step-count verification.

\- Planned versus observed step-count verification.

\- Final optimizer-step consistency verification.

\- Aggregate JSON accounting evidence.



The existing Opacus accountant, optimizer operations,

training configurations and privacy budget calculations

were preserved.



\## 4. Supplementary Runtime Methodology



Two representative E07 experiments were conducted:



1\. DP-SGD model training.

2\. DP-SGD membership inference controlled retraining.



Both evaluations used:



| Parameter | Value |

|---|---:|

| Model seed | 42 |

| Split seed | 42 |

| Target epsilon | 1.0 |

| Delta | 0.000001 |

| Epochs | 30 |

| Training records | 16,783 |

| Validation records | 3,597 |

| Testing records | 3,597 |

| Steps per epoch | 66 |

| Planned steps per run | 1,980 |



The evaluations were executed in an isolated private workspace

using the reproduction database.



Trusted PostgreSQL TLS verification passed using TLS 1.3

and TLS\_AES\_256\_GCM\_SHA384.



The modelling dataset retained 23,977 records representing

23,977 distinct students.



\## 5. Runtime Verification Results



| Verification | DP-SGD training | DP-SGD MIA retraining |

|---|---:|---:|

| Experiment | E07 | E07 |

| Target epsilon | 1.0 | 1.0 |

| Achieved epsilon | 0.9929081691799877 | 0.9929081691799877 |

| Delta | 0.000001 | 0.000001 |

| Recorded epochs | 30 | 30 |

| Steps per epoch | 66 | 66 |

| Planned optimizer steps | 1980 | 1980 |

| Observed optimizer steps | 1980 | 1980 |

| Observed accountant steps | 1980 | 1980 |

| Step count difference | 0 | 0 |

| Privacy budget verification | Passed | Passed |

| Direct step verification | Passed | Passed |



\## 6. Aggregate Verification



| Verification item | Result |

|---|---|

| Representative experiments | 2/2 passed |

| Recorded epoch-level step records | 60/60 passed |

| Directly observed optimizer steps | 3960 |

| Directly observed accountant steps | 3960 |

| Step-count discrepancies | 0 |

| Target privacy budgets | 2/2 passed |

| Original experimental results | Preserved |

| Historical results overwritten | No |

| Python syntax verification | Passed |

| Git whitespace verification | Passed |

| Direct step runtime verification | Passed |



The original repository result files were checked using

SHA-256 hashes before and after the supplementary evaluations.



No differences were reported.



\## 7. Evidence Management



Detailed runtime evidence is retained in the restricted

local private evidence directory.



The evidence includes:



\- E07\_dp\_sgd.json

\- E07\_mia\_dp\_sgd.json

\- pr4\_direct\_step\_verification.json



The supplementary verification report includes the

SHA-256 hashes of both experimental result files.



Individual student information, prediction probabilities,

membership scores, credentials and trained model weights

are not included in the supplementary verification report.



\## 8. Limitations



Direct optimizer-step logging was verified for two

representative DP-SGD experiments at target epsilon = 1.



The original 40 DP-SGD experiments remain retrospectively

verified using reconstructed optimization steps.



The supplementary evidence does not retrospectively

establish direct historical optimizer-step records.



Additional privacy expenditure arises from supplementary

DP-SGD training and controlled retraining.



No cumulative privacy guarantee across all experiments

or published aggregate statistics is claimed.



The results do not independently establish end-to-end

differential privacy for preprocessing, dataset selection

or aggregate evaluation releases.



Full execution of the latest reproduction workflow remains

subject to final clean-checkout verification.



\## 9. Final Status



PR4 retrospective privacy accounting verification: PASSED.



PR4 direct optimizer-step logging implementation: PASSED.



PR4 representative runtime verification: PASSED.



Historical direct step logging: Not available.



Original experimental results: PRESERVED.
