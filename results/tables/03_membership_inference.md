# Table 3. Membership Inference Evaluation

| Configuration | Member mean loss | Non-member mean loss | Loss gap | Attack ROC-AUC | Formal DP accounting |
| --- | --- | --- | --- | --- | --- |
| Random Forest | 0.1582 ± 0.0005 | 0.5600 ± 0.0014 | 0.4018 ± 0.0015 | 0.872826 ± 0.001012 | Not provided |
| Matched Neural Network | 0.5323 ± 0.0060 | 0.5753 ± 0.0022 | 0.0430 ± 0.0075 | 0.519821 ± 0.003535 | Not provided |
| DP-SGD (epsilon=1) | 0.7863 ± 0.0058 | 0.8542 ± 0.0053 | 0.0679 ± 0.0015 | 0.505601 ± 0.000267 | DP-SGD only |
| DP-SGD (epsilon=3) | 0.8775 ± 0.0074 | 0.9553 ± 0.0113 | 0.0778 ± 0.0052 | 0.505427 ± 0.000440 | DP-SGD only |
| DP-SGD (epsilon=5) | 0.8632 ± 0.0229 | 0.9330 ± 0.0273 | 0.0698 ± 0.0057 | 0.505120 ± 0.000638 | DP-SGD only |
| DP-SGD (epsilon=10) | 0.8325 ± 0.0249 | 0.8933 ± 0.0347 | 0.0608 ± 0.0102 | 0.505612 ± 0.000290 | DP-SGD only |
| FedAvg | 0.5645 ± 0.0018 | 0.5820 ± 0.0006 | 0.0176 ± 0.0018 | 0.506901 ± 0.000894 | Not provided |

**Note:** Phase 7 controlled retraining. Each evaluation uses 3,597 members and 3,597 non-members. Chance-level attack ROC-AUC is 0.5. Near-chance results do not establish formal privacy. MIA statistics are not themselves formally DP.
