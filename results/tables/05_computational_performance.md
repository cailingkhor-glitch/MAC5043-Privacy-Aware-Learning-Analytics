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
