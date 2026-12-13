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
