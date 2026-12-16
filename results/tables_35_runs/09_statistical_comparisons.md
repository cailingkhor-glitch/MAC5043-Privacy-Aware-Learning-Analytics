# Direct Paired Statistical Comparisons

DP-SGD (epsilon = 1) versus three baselines.

| Baseline | Metric | DP-SGD mean | Baseline mean | Mean difference | Wilcoxon statistic | Raw p-value | Holm-adjusted p-value | Interpretation |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Random Forest | test_roc_auc | 0.716304 | 0.762940 | -0.046636 | 0.000000 | 0.062500 | 0.562500 | Not statistically significant |
| Random Forest | attack_roc_auc | 0.505634 | 0.872367 | -0.366733 | 0.000000 | 0.062500 | 0.562500 | Not statistically significant |
| Random Forest | training_seconds | 17.238255 | 3.924800 | 13.313455 | 0.000000 | 0.062500 | 0.562500 | Not statistically significant |
| Matched Neural Network | test_roc_auc | 0.716304 | 0.745572 | -0.029269 | 0.000000 | 0.062500 | 0.562500 | Not statistically significant |
| Matched Neural Network | attack_roc_auc | 0.505634 | 0.520349 | -0.014714 | 0.000000 | 0.062500 | 0.562500 | Not statistically significant |
| Matched Neural Network | training_seconds | 17.238255 | 7.143813 | 10.094442 | 0.000000 | 0.062500 | 0.562500 | Not statistically significant |
| FedAvg | test_roc_auc | 0.716304 | 0.741949 | -0.025645 | 0.000000 | 0.062500 | 0.562500 | Not statistically significant |
| FedAvg | attack_roc_auc | 0.505634 | 0.506931 | -0.001296 | 0.000000 | 0.062500 | 0.562500 | Not statistically significant |
| FedAvg | training_seconds | 17.238255 | 7.578180 | 9.660075 | 0.000000 | 0.062500 | 0.562500 | Not statistically significant |

Notes:

- Five matched model seeds per comparison.
- Nine exploratory two-sided Wilcoxon tests.
- Holm correction across nine comparisons.
- Mean difference = DP-SGD minus baseline.
- Lower attack ROC-AUC near 0.5 indicates weaker membership discrimination under the selected attack.
- Statistical power is limited by five paired runs.
- Non-significance does not establish equivalence.
- Results are conditional on the fixed dataset split.
