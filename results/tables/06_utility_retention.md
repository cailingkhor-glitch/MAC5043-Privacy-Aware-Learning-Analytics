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
