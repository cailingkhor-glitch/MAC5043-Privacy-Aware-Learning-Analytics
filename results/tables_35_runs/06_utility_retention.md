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
