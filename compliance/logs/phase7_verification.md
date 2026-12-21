# Phase 7: Reproduction and Final Verification

Date: 20 December 2026

## 1. Verification Objective

Phase 7 verifies the reproducibility of the privacy-aware learning analytics framework, including the original experiments, supplementary evaluations, computational profiling and final evidence integrity.

## 2. Reproduction Workflow

The reproduction workflow was expanded to include 15 stages, covering database preparation, model experiments, membership inference evaluation, supplementary hyperparameter optimisation, low-FPR evaluation, computational profiling, model storage profiling and final evidence verification.

The previous 15-stage workflow completed successfully using an isolated reproduction environment.

## 3. Historical Evidence Integrity

| Verification | Result |

|---|---|

| Evidence files | 140/140 passed |

| File sizes during independent manifest verification | 140/140 passed |

| SHA-256 hashes | 140/140 passed |

The historical evidence manifest was preserved.

## 4. Computational Profiling Integration

The supplementary computational profiling summarisation script was integrated into Stage 13.

The workflow now generates:

- Table 10: Peak Memory Comparison.

- Table 11: FedAvg Scalability Comparison.

Stage 15 was extended to verify table existence, non-empty content, expected experiment coverage and SHA-256 integrity.

Both tables are included in the dynamically generated final evidence manifest during subsequent full workflow executions.

## 5. Targeted Runtime Verification

The newly integrated Stage 13 and Stage 15 sections were executed using previously reproduced computational profiling evidence in a separate private workspace.

| Verification | Result |

|---|---|

| Peak memory configurations | 7/7 passed |

| Scalability configurations | 3/3 passed |

| Database provenance | Passed |

| Research table generation | 2/2 passed |

| Table experiment coverage | Passed |

| Table SHA-256 integrity | Passed |

| Historical evidence integrity | 140/140 passed |

| PowerShell syntax | Passed |

| Python syntax | Passed |

| Updated workflow configuration dry run | Passed |

| Targeted runtime verification | Passed |

No additional model retraining was performed during the targeted integration test. Previous experimental results and the historical evidence manifest were not overwritten.

## 6. Reproducibility Limitations

The previous 15-stage workflow completed successfully. The subsequent computational profiling table integration was verified through syntax checks, a configuration-only dry run and targeted runtime execution.

The integrated 15-stage reproduction completed on 22 December 2026 with exit code 0 and independent verification of all 143 evidence files.

The additional two table artifacts were verified separately. They are not retrospectively represented as part of the original 140-file evidence manifest.

Computational measurements remain dependent on hardware, software and execution conditions. Stochastic differential privacy training may produce numerical differences between independent runs.

The reproduction workflow does not independently reproduce all host-level security configurations or establish full operational legal compliance.

## 7. Conclusion

Phase 7 reproduction evidence and the supplementary computational profiling integration were successfully verified within their documented scopes.

The original experimental results remain preserved, and the latest workflow includes automated computational profiling table generation and final artifact verification.

## Final Integrated Reproduction Verification

Date: 22 December 2026.

The integrated 15-stage reproduction completed successfully
in an isolated reproduction environment.

| Verification | Result |
|---|---|
| Reproduction exit code | 0 |
| Primary training experiments | 35/35 PASSED |
| Membership inference evaluations | 35/35 PASSED |
| Privacy control tests | 9 PASSED |
| Baseline tuning | 60/60 PASSED |
| Low-FPR evaluations | 35/35 PASSED |
| Efficiency and scalability profiling | 10/10 PASSED |
| Model storage profiling | 7/7 PASSED |
| PR7 synthetic verification | PASSED |
| Final supplementary verification | PASSED |
| Evidence file count | 143 |
| Independent file-size verification | 143/143 PASSED |
| Independent SHA-256 verification | 143/143 PASSED |

Original experimental results were preserved. Reproduced
stochastic results and computational measurements may differ
from the original measurements.

The supplementary FR3 and NFR5-NFR7 verification activities
were executed separately.

This verification does not establish full operational legal
compliance, institutional approval, production readiness,
secure erasure or independent clean-checkout provenance.

Detailed runtime evidence remains in restricted local storage.
