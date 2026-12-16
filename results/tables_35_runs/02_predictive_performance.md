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
