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
