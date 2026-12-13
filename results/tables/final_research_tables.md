# MAC5043 Final Comparative Research Tables

Dataset: Open University Learning Analytics Dataset (OULAD)

Observation window: Day 0-60

Original training experiments: 21

Controlled retraining experiments: 21

Model configurations: 7

Statistics: Mean and sample standard deviation

---

# Table 1. Experimental Configuration

| Configuration | Experiments | Runs | Model seeds | Split seed | Privacy mechanism | Privacy accounting | Target epsilon |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Random Forest | E01, E02, E03 | 3 | 42, 43, 44 | 42 | Centralised non-private | No formal DP | N/A |
| Matched Neural Network | E04, E05, E06 | 3 | 42, 43, 44 | 42 | Centralised non-private | No formal DP | N/A |
| DP-SGD (epsilon=1) | E07, E08, E09 | 3 | 42, 43, 44 | 42 | DP-SGD | RDP accounting | 1 |
| DP-SGD (epsilon=3) | E10, E11, E12 | 3 | 42, 43, 44 | 42 | DP-SGD | RDP accounting | 3 |
| DP-SGD (epsilon=5) | E13, E14, E15 | 3 | 42, 43, 44 | 42 | DP-SGD | RDP accounting | 5 |
| DP-SGD (epsilon=10) | E16, E17, E18 | 3 | 42, 43, 44 | 42 | DP-SGD | RDP accounting | 10 |
| FedAvg | E19, E20, E21 | 3 | 42, 43, 44 | 42 | Federated learning | No formal DP | N/A |

**Note:** OULAD Day 0-60 dataset. 23,977 student records, including 16,783 training, 3,597 validation and 3,597 test records. All configurations use three model seeds.


---

# Table 2. Original Predictive Performance

| Configuration | Accuracy | ROC-AUC | Precision | Recall | F1-score |
| --- | --- | --- | --- | --- | --- |
| Random Forest | 0.7111 ± 0.0019 | 0.7626 ± 0.0021 | 0.6677 ± 0.0034 | 0.5732 ± 0.0010 | 0.6168 ± 0.0019 |
| Matched Neural Network | 0.6975 ± 0.0046 | 0.7468 ± 0.0024 | 0.6511 ± 0.0066 | 0.5479 ± 0.0118 | 0.5950 ± 0.0081 |
| DP-SGD (epsilon=1) | 0.6707 ± 0.0026 | 0.7165 ± 0.0010 | 0.6966 ± 0.0198 | 0.3354 ± 0.0303 | 0.4519 ± 0.0238 |
| DP-SGD (epsilon=3) | 0.6885 ± 0.0022 | 0.7345 ± 0.0008 | 0.6538 ± 0.0029 | 0.4935 ± 0.0089 | 0.5624 ± 0.0059 |
| DP-SGD (epsilon=5) | 0.6919 ± 0.0013 | 0.7352 ± 0.0013 | 0.6557 ± 0.0051 | 0.5063 ± 0.0058 | 0.5713 ± 0.0018 |
| DP-SGD (epsilon=10) | 0.6923 ± 0.0035 | 0.7365 ± 0.0013 | 0.6568 ± 0.0166 | 0.5079 ± 0.0250 | 0.5723 ± 0.0092 |
| FedAvg | 0.6967 ± 0.0037 | 0.7422 ± 0.0005 | 0.6617 ± 0.0189 | 0.5188 ± 0.0297 | 0.5809 ± 0.0108 |

**Note:** Original training test results. Values are mean ± sample standard deviation across three model seeds.


---

# Table 3. Membership Inference Evaluation

| Configuration | Member mean loss | Non-member mean loss | Loss gap | Attack ROC-AUC | Formal DP accounting |
| --- | --- | --- | --- | --- | --- |
| Random Forest | 0.1582 ± 0.0005 | 0.5600 ± 0.0014 | 0.4018 ± 0.0015 | 0.872826 ± 0.001012 | Not provided |
| Matched Neural Network | 0.5323 ± 0.0060 | 0.5753 ± 0.0022 | 0.0430 ± 0.0075 | 0.519821 ± 0.003535 | Not provided |
| DP-SGD (epsilon=1) | 0.7863 ± 0.0058 | 0.8542 ± 0.0053 | 0.0679 ± 0.0015 | 0.505601 ± 0.000267 | DP-SGD only |
| DP-SGD (epsilon=3) | 0.8775 ± 0.0074 | 0.9553 ± 0.0113 | 0.0778 ± 0.0052 | 0.505427 ± 0.000440 | DP-SGD only |
| DP-SGD (epsilon=5) | 0.8632 ± 0.0229 | 0.9330 ± 0.0273 | 0.0698 ± 0.0057 | 0.505120 ± 0.000638 | DP-SGD only |
| DP-SGD (epsilon=10) | 0.8325 ± 0.0249 | 0.8933 ± 0.0347 | 0.0608 ± 0.0102 | 0.505612 ± 0.000290 | DP-SGD only |
| FedAvg | 0.5645 ± 0.0018 | 0.5820 ± 0.0006 | 0.0176 ± 0.0018 | 0.506901 ± 0.000894 | Not provided |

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
| Random Forest | 3.8700 ± 0.0321 | 3.8462 ± 0.0302 | 0.004192 ± 0.000119 | 0.5291 |
| Matched Neural Network | 7.3142 ± 0.2547 | 7.1580 ± 0.4002 | 0.004484 ± 0.000434 | 1.0000 |
| DP-SGD (epsilon=1) | 18.3240 ± 1.5207 | 16.0543 ± 0.3140 | 0.005022 ± 0.000657 | 2.5053 |
| DP-SGD (epsilon=3) | 17.4347 ± 1.0418 | 16.5635 ± 0.3209 | 0.005947 ± 0.000878 | 2.3837 |
| DP-SGD (epsilon=5) | 18.0535 ± 0.5309 | 16.9661 ± 0.1936 | 0.005274 ± 0.000043 | 2.4683 |
| DP-SGD (epsilon=10) | 17.7209 ± 0.9322 | 17.8865 ± 0.8391 | 0.004963 ± 0.000890 | 2.4228 |
| FedAvg | 7.5581 ± 0.2597 | 7.4897 ± 0.0792 | 0.005271 ± 0.000310 | 1.0333 |

**Note:** Mean ± sample standard deviation, n = 3. Original training and retraining are reported separately. Runtime ratios use original training measurements. FedAvg is a local simulation and does not include real distributed network costs.


---

# Table 6. Predictive Utility Retention

| Configuration | ROC-AUC retention (%) | F1 retention (%) |
| --- | --- | --- |
| Random Forest | 102.11 | 103.67 |
| Matched Neural Network | 100.00 | 100.00 |
| DP-SGD (epsilon=1) | 95.94 | 75.94 |
| DP-SGD (epsilon=3) | 98.35 | 94.52 |
| DP-SGD (epsilon=5) | 98.45 | 96.02 |
| DP-SGD (epsilon=10) | 98.62 | 96.18 |
| FedAvg | 99.38 | 97.63 |

**Note:** Original mean test metrics divided by the corresponding matched Neural Network mean and multiplied by 100. Values above 100% indicate higher reference-relative utility. These ratios are descriptive statistics.


---

# Table 7. Overall Privacy-Utility Comparison

| Configuration | Test accuracy | Predictive ROC-AUC | F1-score | MIA attack ROC-AUC | Achieved epsilon |
| --- | --- | --- | --- | --- | --- |
| Random Forest | 0.7111 ± 0.0019 | 0.7626 ± 0.0021 | 0.6168 ± 0.0019 | 0.872826 ± 0.001012 | N/A |
| Matched Neural Network | 0.6975 ± 0.0046 | 0.7468 ± 0.0024 | 0.5950 ± 0.0081 | 0.519821 ± 0.003535 | N/A |
| DP-SGD (epsilon=1) | 0.6749 ± 0.0007 | 0.7160 ± 0.0011 | 0.4888 ± 0.0113 | 0.505601 ± 0.000267 | 0.992908 |
| DP-SGD (epsilon=3) | 0.6896 ± 0.0008 | 0.7341 ± 0.0007 | 0.5707 ± 0.0082 | 0.505427 ± 0.000440 | 2.994534 |
| DP-SGD (epsilon=5) | 0.6909 ± 0.0011 | 0.7356 ± 0.0011 | 0.5766 ± 0.0083 | 0.505120 ± 0.000638 | 4.996318 |
| DP-SGD (epsilon=10) | 0.6922 ± 0.0012 | 0.7366 ± 0.0004 | 0.5717 ± 0.0088 | 0.505612 ± 0.000290 | 9.998779 |
| FedAvg | 0.6967 ± 0.0037 | 0.7422 ± 0.0005 | 0.5809 ± 0.0108 | 0.506901 ± 0.000894 | N/A |

**Note:** Predictive utility and membership inference measurements are taken from the same Phase 7 controlled retraining experiments. Mean ± sample standard deviation, n = 3. Random Forest, Neural Network and FedAvg provide no formal DP guarantee. The aggregate evaluation statistics are not formally DP releases.


---

## Interpretation limitations

- Three seeds provide descriptive evidence rather than statistical significance.
- Original training and controlled retraining measurements must remain distinguishable.
- Near-chance attack AUC is not proof of complete privacy.
- FedAvg is a local simulation without formal differential privacy.
- Privacy accounting is per training run under stated assumptions.
- Aggregate MIA statistics are not formally DP.
- Public release remains conditional on disclosure and governance review.
