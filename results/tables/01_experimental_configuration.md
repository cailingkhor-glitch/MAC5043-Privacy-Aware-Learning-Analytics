# Table 1. Experimental Configuration

| Configuration | Experiments | Runs | Model seeds | Split seed | Privacy mechanism | Privacy accounting | Target epsilon |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Random Forest | E01, E02, E03 | 3 | 42, 43, 44 | 42 | Centralised non-private | No formal DP | N/A |
| Matched Neural Network | E04, E05, E06 | 3 | 42, 43, 44 | 42 | Centralised non-private | No formal DP | N/A |
| DP-SGD (epsilon=1) | E07, E08, E09 | 3 | 42, 43, 44 | 42 | DP-SGD | RDP accounting | 1 |
| DP-SGD (epsilon=3) | E10, E11, E12 | 3 | 42, 43, 44 | 42 | DP-SGD | RDP accounting | 3 |
| DP-SGD (epsilon=5) | E13, E14, E15 | 3 | 42, 43, 44 | 42 | DP-SGD | RDP accounting | 5 |
| DP-SGD (epsilon=10) | E16, E17, E18 | 3 | 42, 43, 44 | 42 | DP-SGD | RDP accounting | 10 |
| FedAvg | E19, E20, E21 | 3 | 42, 43, 44 | 42 | Federated learning | No formal DP | N/A |

**Note:** OULAD Day 0-60 dataset. 23,977 student records, including 16,783 training, 3,597 validation and 3,597 test records. All configurations use three model seeds.
