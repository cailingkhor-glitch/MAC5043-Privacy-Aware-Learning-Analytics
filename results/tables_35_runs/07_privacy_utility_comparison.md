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
