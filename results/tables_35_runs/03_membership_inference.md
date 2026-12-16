# Table 3. Membership Inference Evaluation

| Configuration | Member mean loss | Non-member mean loss | Loss gap | Attack ROC-AUC | Formal DP accounting |
| --- | --- | --- | --- | --- | --- |
| Random Forest | 0.1581 ± 0.0004 | 0.5597 ± 0.0012 | 0.4016 ± 0.0014 | 0.872367 ± 0.001019 | Not provided |
| Matched Neural Network | 0.5326 ± 0.0043 | 0.5764 ± 0.0025 | 0.0438 ± 0.0055 | 0.520349 ± 0.002633 | Not provided |
| DP-SGD (epsilon=1) | 0.7815 ± 0.0100 | 0.8483 ± 0.0123 | 0.0668 ± 0.0028 | 0.505634 ± 0.000285 | DP-SGD only |
| DP-SGD (epsilon=3) | 0.8822 ± 0.0094 | 0.9611 ± 0.0119 | 0.0789 ± 0.0040 | 0.505368 ± 0.000345 | DP-SGD only |
| DP-SGD (epsilon=5) | 0.8648 ± 0.0338 | 0.9355 ± 0.0427 | 0.0707 ± 0.0092 | 0.505320 ± 0.000588 | DP-SGD only |
| DP-SGD (epsilon=10) | 0.8597 ± 0.0500 | 0.9284 ± 0.0650 | 0.0687 ± 0.0152 | 0.505687 ± 0.000230 | DP-SGD only |
| FedAvg | 0.5649 ± 0.0016 | 0.5824 ± 0.0009 | 0.0175 ± 0.0013 | 0.506931 ± 0.000722 | Not provided |

**Note:** Phase 7 controlled retraining. Each evaluation uses 3,597 members and 3,597 non-members. Chance-level attack ROC-AUC is 0.5. Near-chance results do not establish formal privacy. MIA statistics are not themselves formally DP.
