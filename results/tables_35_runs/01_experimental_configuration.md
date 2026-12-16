# Table 1. Experimental Configuration

| Configuration | Experiments | Runs | Model seeds | Split seed | Privacy mechanism | Privacy accounting | Target epsilon |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Random Forest | E01, E02, E03, E22, E23 | 5 | 42, 43, 44, 45, 46 | 42 | Centralised non-private | No formal DP | N/A |
| Matched Neural Network | E04, E05, E06, E24, E25 | 5 | 42, 43, 44, 45, 46 | 42 | Centralised non-private | No formal DP | N/A |
| DP-SGD (epsilon=1) | E07, E08, E09, E26, E27 | 5 | 42, 43, 44, 45, 46 | 42 | DP-SGD | RDP accounting | 1 |
| DP-SGD (epsilon=3) | E10, E11, E12, E28, E29 | 5 | 42, 43, 44, 45, 46 | 42 | DP-SGD | RDP accounting | 3 |
| DP-SGD (epsilon=5) | E13, E14, E15, E30, E31 | 5 | 42, 43, 44, 45, 46 | 42 | DP-SGD | RDP accounting | 5 |
| DP-SGD (epsilon=10) | E16, E17, E18, E32, E33 | 5 | 42, 43, 44, 45, 46 | 42 | DP-SGD | RDP accounting | 10 |
| FedAvg | E19, E20, E21, E34, E35 | 5 | 42, 43, 44, 45, 46 | 42 | Federated learning | No formal DP | N/A |

**Note:** OULAD Day 0-60 dataset. 23,977 student records, including 16,783 training, 3,597 validation and 3,597 test records. All configurations use five model seeds.
