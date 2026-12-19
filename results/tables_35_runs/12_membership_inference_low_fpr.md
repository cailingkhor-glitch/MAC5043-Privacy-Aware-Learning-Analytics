# Supplementary Membership Inference at Low FPR

| Configuration | Runs | Attack ROC-AUC | TPR at 1% FPR (%) | TPR at 0.1% FPR (%) |
|---|---:|---:|---:|---:|
| Random Forest | 5 | 0.872367 +/- 0.001019 | 4.303586 +/- 0.506710 | 0.172366 +/- 0.385422 |
| Matched Neural Network | 5 | 0.520349 +/- 0.002633 | 1.095357 +/- 0.106952 | 0.144565 +/- 0.084324 |
| DP-SGD (epsilon=1) | 5 | 0.505059 +/- 0.000434 | 0.984153 +/- 0.082471 | 0.055602 +/- 0.019658 |
| DP-SGD (epsilon=3) | 5 | 0.505331 +/- 0.000317 | 1.073116 +/- 0.037299 | 0.077843 +/- 0.023260 |
| DP-SGD (epsilon=5) | 5 | 0.505435 +/- 0.000562 | 0.973033 +/- 0.034049 | 0.066722 +/- 0.015227 |
| DP-SGD (epsilon=10) | 5 | 0.505899 +/- 0.000303 | 0.922991 +/- 0.108388 | 0.066722 +/- 0.015227 |
| FedAvg | 5 | 0.506931 +/- 0.000722 | 1.023075 +/- 0.066374 | 0.094523 +/- 0.046520 |

Values are mean +/- sample standard deviation.

Results are supplementary controlled retraining and do not replace the original MIA experiments.

Low-FPR values are empirical and do not establish formal privacy guarantees.
