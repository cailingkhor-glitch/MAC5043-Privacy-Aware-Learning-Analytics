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
