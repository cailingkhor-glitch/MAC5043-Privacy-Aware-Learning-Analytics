# Phase 4: Membership Inference Attack and Privacy Evaluation

Verification date: 19 December 2026.

## 1. Execution Summary

- Original membership inference evaluations: 35/35 completed.

- Supplementary low-FPR evaluations: 35/35 completed.

- Model configurations: 7/7 verified.

- Model seeds: 42, 43, 44, 45 and 46.

- Supplementary synthetic verification: passed.

- Supplementary execution dry run: 35/35 passed.

- Representative functional verification: E01 passed.

- Supplementary result verification: 35/35 passed.

- Supplementary comparative analysis: passed.

- Comparative table and figure generation: completed.

- Original source code and experimental results: preserved.

## 2. Membership Inference Attack Methodology

A controlled loss-based membership inference attack was

implemented, informed by Yeom et al. (2018).

The evaluation assumes an adversary with access to model

prediction probabilities and the corresponding true labels.

Binary cross-entropy loss is calculated for member and

non-member records. Negative loss is used as the membership

score, where lower prediction loss indicates a stronger

membership prediction.

The attack evaluates the project's own experimental models.

It does not target an external production system.

## 3. Experimental Configuration

| Parameter | Value |

|---|---|

| Dataset | OULAD |

| Observation window | Day 0-60 |

| Total modelling records | 23,977 |

| Training records | 16,783 |

| Validation records | 3,597 |

| Testing records | 3,597 |

| Sampled member records | 3,597 |

| Non-member records | 3,597 |

| Total attack records per run | 7,194 |

| Split seed | 42 |

| Attack sampling seed | 42 |

| Model seeds | 42, 43, 44, 45, 46 |

| Attack method | Loss-based membership inference |

| Evaluation method | Controlled retraining |

Members were sampled without replacement from the training

partition. Non-members were obtained from the held-out test

partition.

Member and non-member separation and student-level dataset

partition checks were included in the experimental workflow.

## 4. Supplementary Low-FPR Evaluation

The supplementary evaluation was informed by Carlini et al.

(2022), who emphasise evaluating membership inference attacks

at low false-positive rates.

The following metrics were implemented:

- Attack ROC-AUC.

- True-positive rate at a maximum false-positive rate of 1%.

- True-positive rate at a maximum false-positive rate of 0.1%.

The low-FPR metrics were calculated using empirical ROC

operating points without interpolation.

The highest observed true-positive rate satisfying each

false-positive rate limit was selected.

With 3,597 non-member records, the 1% limit permits at most

35 false positives and the 0.1% limit permits at most

3 false positives.

The attack thresholds were not independently calibrated on

a separate attack calibration dataset.

## 5. Synthetic Verification

| Verification | Result |

|---|---|

| Member sampling reproducibility | PASSED |

| Duplicate member index prevention | PASSED |

| Identical-score ROC-AUC | PASSED |

| Perfect separation ROC-AUC | PASSED |

| Identical-score low-FPR evaluation | PASSED |

| Perfect separation low-FPR evaluation | PASSED |

| Empirical 1% FPR limit | PASSED |

| Empirical 0.1% FPR limit | PASSED |

| Numerical stability | PASSED |

| Aggregate-only output | PASSED |

Synthetic identical membership scores produced an attack

ROC-AUC of 0.5 and zero TPR at both restrictive FPR limits.

Synthetic perfect separation produced an attack ROC-AUC

of 1.0 and TPR of 1.0 at both FPR limits.

These synthetic results verify implementation behaviour

rather than actual OULAD privacy outcomes.

## 6. Supplementary Experimental Results

Results are reported as mean and sample standard deviation

across five model seeds.

| Configuration | Attack ROC-AUC | TPR at 1% FPR (%) | TPR at 0.1% FPR (%) |

|---|---:|---:|---:|

| Random Forest | 0.872367 +/- 0.001019 | 4.303586 +/- 0.506710 | 0.172366 +/- 0.385422 |

| Matched Neural Network | 0.520349 +/- 0.002633 | 1.095357 +/- 0.106952 | 0.144565 +/- 0.084324 |

| DP-SGD (epsilon=1) | 0.505059 +/- 0.000434 | 0.984153 +/- 0.082471 | 0.055602 +/- 0.019658 |

| DP-SGD (epsilon=3) | 0.505331 +/- 0.000317 | 1.073116 +/- 0.037299 | 0.077843 +/- 0.023260 |

| DP-SGD (epsilon=5) | 0.505435 +/- 0.000562 | 0.973033 +/- 0.034049 | 0.066722 +/- 0.015227 |

| DP-SGD (epsilon=10) | 0.505899 +/- 0.000303 | 0.922991 +/- 0.108388 | 0.066722 +/- 0.015227 |

| FedAvg | 0.506931 +/- 0.000722 | 1.023075 +/- 0.066374 | 0.094523 +/- 0.046520 |

## 7. Interpretation

Random Forest exhibited the highest mean attack ROC-AUC

and the highest mean true-positive rate at the 1% FPR limit.

The matched neural network, DP-SGD and FedAvg showed much

weaker discrimination under the evaluated loss-based attack.

All four DP-SGD configurations achieved near-chance

attack ROC-AUC values.

At the 0.1% FPR limit, the DP-SGD configurations produced

mean true-positive rates below the nominal random ROC

diagonal reference.

However, these observations are descriptive and do not

establish a statistically significant privacy improvement

across every configuration.

The relatively large Random Forest standard deviation

at the 0.1% FPR limit indicates variability across the

five experimental seeds.

The comparison figure displays mean and sample standard

deviation. Error bars are not confidence intervals.

Negative portions of the standard deviation error bars

are clipped at the zero axis boundary.

## 8. Result Preservation and Reproducibility

The original shared membership inference implementation

was preserved.

The supplementary implementation was placed in a separate

source module.

The supplementary execution script copied source code and

configuration files into an isolated private workspace.

Only the private copy of the shared membership inference

module was replaced during supplementary execution.

The supplementary experiments used the isolated PostgreSQL

reproduction database.

SHA-256 comparisons of source code, configuration files

and original results passed before and after supplementary

execution.

All 35 supplementary runs completed. The separate E01

functional pilot was excluded from the five-seed summary.

The supplementary analysis script independently checked

result counts, model seeds, split configuration, membership

sample sizes and metric ranges.

The original 35 training experiments and 35 membership

inference evaluations were not replaced.

## 9. Privacy Accounting Scope

The supplementary DP-SGD runs passed their individual

recorded privacy-budget checks at delta = 0.000001.

The supplementary runs constitute additional retraining

and are not included in the earlier 40-run retrospective

privacy-accounting reconstruction.

Recorded privacy budgets apply to individual training

mechanisms under the stated assumptions.

No cumulative privacy guarantee is established across

the original and supplementary experiments.

Membership inference statistics are not themselves

formally differentially private.

## 10. Privacy Protection of Experimental Evidence

The supplementary attack implementation returns aggregate

metrics only.

Individual prediction probabilities, losses, membership

labels, attack scores, ROC thresholds and student identifiers

are not returned by the supplementary attack module.

Detailed supplementary runtime results remain in the

private experimental workspace.

Public release of the supplementary aggregate outputs

remains subject to candidate-file inspection and the

documented privacy-release review.

## 11. Limitations

- The evaluation considers a loss-based membership inference

&#x20; attack rather than every possible attack strategy.

- Near-chance attack ROC-AUC does not establish absence

&#x20; of membership leakage.

- DP-SGD results may vary between retraining executions.

- FedAvg does not provide a formal DP guarantee.

- FedAvg is evaluated through a local simulation.

- Only five model seeds are used per configuration.

- The 0.1% FPR evaluation has limited statistical resolution.

- No independent attack-threshold calibration was performed.

- No formal DP guarantee applies to the released MIA statistics.

- Cumulative privacy accounting across all runs is not established.

## 12. Evidence Files

- src/membership_inference.py

- src/membership_inference_low_fpr.py

- scripts/evaluate_low_fpr.py

- src/summarise_mia_low_fpr.py

- results/mia_summary_35_runs.json

- results/mia_low_fpr_summary.json

- results/tables_35_runs/03_membership_inference.md

- results/tables_35_runs/12_membership_inference_low_fpr.csv

- results/tables_35_runs/12_membership_inference_low_fpr.md

- results/figures_35_runs/02_membership_inference.png

- results/figures_35_runs/09_membership_inference_low_fpr.png

## 13. References

S. Yeom, I. Giacomelli, M. Fredrikson and S. Jha,

"Privacy Risk in Machine Learning: Analyzing the Connection

to Overfitting," 2018 IEEE 31st Computer Security

Foundations Symposium.

N. Carlini, S. Chien, M. Nasr, S. Song, A. Terzis and

F. Tramer, "Membership Inference Attacks From First

Principles," 2022 IEEE Symposium on Security and Privacy.

https://ieeexplore.ieee.org/document/9833649/
