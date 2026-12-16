# Table 4. Differential Privacy Accounting

| Target epsilon | Original achieved epsilon | Retraining achieved epsilon | Delta | Noise multiplier | Accountant | Privacy unit | Budget comparison |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 0.992908 | 0.992908 | 1e-06 | 3.203125 | RDP | Student | PASSED |
| 3 | 2.994534 | 2.994534 | 1e-06 | 1.347656 | RDP | Student | PASSED |
| 5 | 4.996318 | 4.996318 | 1e-06 | 1.003418 | RDP | Student | PASSED |
| 10 | 9.998779 | 9.998779 | 1e-06 | 0.746155 | RDP | Student | PASSED |

**Note:** Reported mean achieved epsilon values are compared against their targets. Individual-run verification was performed during earlier experimental phases. Accounting applies per training mechanism under the stated fixed-partition assumptions, not cumulatively across all releases.
