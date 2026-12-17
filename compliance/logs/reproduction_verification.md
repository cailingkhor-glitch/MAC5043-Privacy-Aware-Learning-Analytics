# Final Case Study Reproduction Verification

Date: 17 December 2026

## Execution outcome

The isolated reproduction workflow was completed with corrective intervention and manual resumption of the remaining stages.

- Dataset checksums verified: 7/7
- Training experiments: 35/35
- Membership inference evaluations: 35/35
- Supplementary evaluations: 2/2
- Privacy control tests: 9 passed, 0 failed, 7 warnings
- All 70 main result files identify the isolated reproduction database.
- Statistical analysis and fairness disclosure verification completed.

## Corrective intervention

Four scripts were corrected to respect OULAD_DB while retaining the original database as the default. Five Random Forest training runs and five MIA evaluations were repeated using the isolated reproduction database. Stages 7 to 10 were subsequently completed manually. The original experimental results were preserved.

## Numerical comparison

- Experimental result files compared: 70
- Files matching all selected predictive and attack metrics within an absolute tolerance of 1e-12: 30
- Files showing differences: 40, all associated with DP-SGD
- Maximum absolute test accuracy difference: 0.005838
- Maximum absolute test ROC-AUC difference: 0.003943
- Maximum absolute attack ROC-AUC difference: 0.001233
- Maximum absolute test F1 difference: 0.063255
- Maximum absolute test precision difference: 0.060889
- Maximum absolute test recall difference: 0.071282

## Limitations

Stochastic DP-SGD results are not numerically identical. Secure RNG remains disabled for research experimentation. The corrected workflow has not been independently rerun as one uninterrupted command. Host-level encryption protection and full operational legal compliance are not established by this verification.
