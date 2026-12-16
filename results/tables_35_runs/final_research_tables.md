# MAC5043 Final Comparative Research Tables

Dataset: Open University Learning Analytics Dataset (OULAD)

Observation window: Day 0-60

Original training experiments: 35

Controlled retraining experiments: 35

Model configurations: 7

Statistics: Mean and sample standard deviation

---

# Table 1. Experimental Configuration

| Configuration | Experiments | Runs | Model seeds | Split seed | Privacy mechanism | Privacy accounting | Target epsilon |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Random Forest | E01, E02, E03, E22, E23 | 5 | 42, 43, 44, 45, 46 | 42 | Centralised non-private | No formal DP | N/A |
| Matched Neural Network | E04, E05, E06, E24, E25 | 5 | 42, 43, 44, 45, 46 | 42 | Centralised non-private | No formal DP | N/A |
| DP-SGD (epsilon=1) | E07, E08, E09, E26, E27 | 5 | 42, 43, 44, 45, 46 | 42 | DP-SGD | RDP accounting | 1 |
| DP-SGD (epsilon=3) | E10, E11, E12, E28, E29 | 5 | 42, 43, 44, 45, 46 | 42 | DP-SGD | RDP accounting | 3 |
| DP-SGD (epsilon=5) | E13, E14, E15, E30, E31 | 5 | 42, 43, 44, 45, 46 | 42 | DP-SGD | RDP accounting | 5 |
| DP-SGD (epsilon=10) | E16, E17, E18, E32, E33 | 5 | 42, 43, 44, 45, 46 | 42 | DP-SGD | RDP accounting | 10 |
| FedAvg | E19, E20, E21, E34, E35 | 5 | 42, 43, 44, 45, 46 | 42 | Federated learning | No formal DP | N/A |

**Note:** OULAD Day 0-60 dataset. 23,977 student records, including 16,783 training, 3,597 validation and 3,597 test records. All configurations use five model seeds.


---

# Table 2. Original Predictive Performance

| Configuration | Accuracy | ROC-AUC | Precision | Recall | F1-score |
| --- | --- | --- | --- | --- | --- |
| Random Forest | 0.7125 ± 0.0024 | 0.7629 ± 0.0019 | 0.6688 ± 0.0029 | 0.5768 ± 0.0068 | 0.6194 ± 0.0045 |
| Matched Neural Network | 0.6983 ± 0.0035 | 0.7456 ± 0.0024 | 0.6570 ± 0.0096 | 0.5369 ± 0.0193 | 0.5907 ± 0.0095 |
| DP-SGD (epsilon=1) | 0.6711 ± 0.0020 | 0.7163 ± 0.0034 | 0.6908 ± 0.0216 | 0.3452 ± 0.0343 | 0.4589 ± 0.0255 |
| DP-SGD (epsilon=3) | 0.6879 ± 0.0020 | 0.7335 ± 0.0017 | 0.6504 ± 0.0074 | 0.4988 ± 0.0146 | 0.5644 ± 0.0069 |
| DP-SGD (epsilon=5) | 0.6927 ± 0.0016 | 0.7355 ± 0.0010 | 0.6550 ± 0.0051 | 0.5124 ± 0.0105 | 0.5749 ± 0.0053 |
| DP-SGD (epsilon=10) | 0.6924 ± 0.0026 | 0.7363 ± 0.0011 | 0.6542 ± 0.0125 | 0.5142 ± 0.0198 | 0.5754 ± 0.0078 |
| FedAvg | 0.6961 ± 0.0028 | 0.7419 ± 0.0005 | 0.6569 ± 0.0149 | 0.5272 ± 0.0246 | 0.5844 ± 0.0095 |

**Note:** Original training test results. Values are mean ± sample standard deviation across five model seeds.


---

# Table 3. Membership Inference Evaluation

| Configuration | Member mean loss | Non-member mean loss | Loss gap | Attack ROC-AUC | Formal DP accounting |
| --- | --- | --- | --- | --- | --- |
| Random Forest | 0.1581 ± 0.0004 | 0.5597 ± 0.0012 | 0.4016 ± 0.0014 | 0.872367 ± 0.001019 | Not provided |
| Matched Neural Network | 0.5326 ± 0.0043 | 0.5764 ± 0.0025 | 0.0438 ± 0.0055 | 0.520349 ± 0.002633 | Not provided |
| DP-SGD (epsilon=1) | 0.7815 ± 0.0100 | 0.8483 ± 0.0123 | 0.0668 ± 0.0028 | 0.505634 ± 0.000285 | DP-SGD only |
| DP-SGD (epsilon=3) | 0.8822 ± 0.0094 | 0.9611 ± 0.0119 | 0.0789 ± 0.0040 | 0.505368 ± 0.000345 | DP-SGD only |
| DP-SGD (epsilon=5) | 0.8648 ± 0.0338 | 0.9355 ± 0.0427 | 0.0707 ± 0.0092 | 0.505320 ± 0.000588 | DP-SGD only |
| DP-SGD (epsilon=10) | 0.8597 ± 0.0500 | 0.9284 ± 0.0650 | 0.0687 ± 0.0152 | 0.505687 ± 0.000230 | DP-SGD only |
| FedAvg | 0.5649 ± 0.0016 | 0.5824 ± 0.0009 | 0.0175 ± 0.0013 | 0.506931 ± 0.000722 | Not provided |

**Note:** Phase 7 controlled retraining. Each evaluation uses 3,597 members and 3,597 non-members. Chance-level attack ROC-AUC is 0.5. Near-chance results do not establish formal privacy. MIA statistics are not themselves formally DP.


---

# Table 4. Differential Privacy Accounting

| Target epsilon | Original achieved epsilon | Retraining achieved epsilon | Delta | Noise multiplier | Accountant | Privacy unit | Budget comparison |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 0.992908 | 0.992908 | 1e-06 | 3.203125 | RDP | Student | PASSED |
| 3 | 2.994534 | 2.994534 | 1e-06 | 1.347656 | RDP | Student | PASSED |
| 5 | 4.996318 | 4.996318 | 1e-06 | 1.003418 | RDP | Student | PASSED |
| 10 | 9.998779 | 9.998779 | 1e-06 | 0.746155 | RDP | Student | PASSED |

**Note:** Reported mean achieved epsilon values are compared against their targets. Individual-run verification was performed during earlier experimental phases. Accounting applies per training mechanism under the stated fixed-partition assumptions, not cumulatively across all releases.


---

# Table 5. Computational Performance

| Configuration | Original training (s) | Retraining (s) | MIA calculation (s) | Original runtime ratio vs NN |
| --- | --- | --- | --- | --- |
| Random Forest | 3.9248 ± 0.0971 | 4.0429 ± 0.3086 | 0.004378 ± 0.000546 | 0.5494 |
| Matched Neural Network | 7.1438 ± 0.3704 | 7.1956 ± 0.2948 | 0.004941 ± 0.000696 | 1.0000 |
| DP-SGD (epsilon=1) | 17.2383 ± 1.8350 | 16.5717 ± 0.7697 | 0.004935 ± 0.000697 | 2.4130 |
| DP-SGD (epsilon=3) | 17.3062 ± 0.7662 | 16.6966 ± 0.3097 | 0.005632 ± 0.000756 | 2.4225 |
| DP-SGD (epsilon=5) | 18.0400 ± 0.4450 | 17.3874 ± 0.6262 | 0.005232 ± 0.000071 | 2.5253 |
| DP-SGD (epsilon=10) | 17.6472 ± 0.7765 | 18.5372 ± 1.1619 | 0.005092 ± 0.000656 | 2.4703 |
| FedAvg | 7.5782 ± 0.2220 | 7.5352 ± 0.0874 | 0.005197 ± 0.000382 | 1.0608 |

**Note:** Mean ± sample standard deviation, n = 5. Original training and retraining are reported separately. Runtime ratios use original training measurements. FedAvg is a local simulation and does not include real distributed network costs.


---

# Table 6. Predictive Utility Retention

| Configuration | ROC-AUC retention (%) | F1 retention (%) |
| --- | --- | --- |
| Random Forest | 102.33 | 104.87 |
| Matched Neural Network | 100.00 | 100.00 |
| DP-SGD (epsilon=1) | 96.07 | 77.70 |
| DP-SGD (epsilon=3) | 98.38 | 95.56 |
| DP-SGD (epsilon=5) | 98.64 | 97.33 |
| DP-SGD (epsilon=10) | 98.75 | 97.42 |
| FedAvg | 99.51 | 98.94 |

**Note:** Original mean test metrics divided by the corresponding matched Neural Network mean and multiplied by 100. Values above 100% indicate higher reference-relative utility. These ratios are descriptive statistics.


---

# Table 7. Overall Privacy-Utility Comparison

| Configuration | Test accuracy | Predictive ROC-AUC | F1-score | MIA attack ROC-AUC | Achieved epsilon |
| --- | --- | --- | --- | --- | --- |
| Random Forest | 0.7125 ± 0.0024 | 0.7629 ± 0.0019 | 0.6194 ± 0.0045 | 0.872367 ± 0.001019 | N/A |
| Matched Neural Network | 0.6983 ± 0.0035 | 0.7456 ± 0.0024 | 0.5907 ± 0.0095 | 0.520349 ± 0.002633 | N/A |
| DP-SGD (epsilon=1) | 0.6725 ± 0.0034 | 0.7161 ± 0.0018 | 0.4714 ± 0.0299 | 0.505634 ± 0.000285 | 0.992908 |
| DP-SGD (epsilon=3) | 0.6896 ± 0.0009 | 0.7338 ± 0.0008 | 0.5675 ± 0.0073 | 0.505368 ± 0.000345 | 2.994534 |
| DP-SGD (epsilon=5) | 0.6915 ± 0.0019 | 0.7359 ± 0.0009 | 0.5770 ± 0.0059 | 0.505320 ± 0.000588 | 4.996318 |
| DP-SGD (epsilon=10) | 0.6925 ± 0.0010 | 0.7364 ± 0.0005 | 0.5624 ± 0.0147 | 0.505687 ± 0.000230 | 9.998779 |
| FedAvg | 0.6961 ± 0.0028 | 0.7419 ± 0.0005 | 0.5844 ± 0.0095 | 0.506931 ± 0.000722 | N/A |

**Note:** Predictive utility and membership inference measurements are taken from the same Phase 7 controlled retraining experiments. Mean ± sample standard deviation, n = 5. Random Forest, Neural Network and FedAvg provide no formal DP guarantee. The aggregate evaluation statistics are not formally DP releases.


---

## Interpretation limitations

- Five seeds provide descriptive evidence rather than statistical significance.
- Original training and controlled retraining measurements must remain distinguishable.
- Near-chance attack AUC is not proof of complete privacy.
- FedAvg is a local simulation without formal differential privacy.
- Privacy accounting is per training run under stated assumptions.
- Aggregate MIA statistics are not formally DP.
- Public release remains conditional on disclosure and governance review.
