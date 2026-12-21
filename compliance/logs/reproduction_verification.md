# Final Case Study Reproduction Verification

## 1. Initial Isolated Reproduction Verification

Date: 17 December 2026

### 1.1 Execution Outcome

The isolated reproduction workflow was completed with corrective intervention and manual resumption of the remaining stages.

| Verification | Result |
|---|---|
| Dataset checksums | 7/7 PASSED |
| Training experiments | 35/35 COMPLETED |
| Membership inference evaluations | 35/35 COMPLETED |
| Supplementary evaluations | 2/2 COMPLETED |
| Privacy control tests | 9 passed, 0 failed, 7 warnings |
| Database provenance | 70/70 main result files verified |
| Statistical analysis | COMPLETED |
| Fairness disclosure verification | COMPLETED |

All 70 main result files identify the isolated reproduction database.

### 1.2 Corrective Intervention

Four scripts were corrected to respect `OULAD_DB` while retaining the original database as the default.

Five Random Forest training runs and five membership inference attack evaluations were repeated using the isolated reproduction database.

Stages 7 to 10 were subsequently completed manually. The original experimental results were preserved.

### 1.3 Numerical Comparison

| Measurement | Result |
|---|---|
| Experimental result files compared | 70 |
| Files matching all selected predictive and attack metrics within an absolute tolerance of 1e-12 | 30 |
| Files showing differences | 40, all associated with DP-SGD |
| Maximum absolute test accuracy difference | 0.005838 |
| Maximum absolute test ROC-AUC difference | 0.003943 |
| Maximum absolute attack ROC-AUC difference | 0.001233 |
| Maximum absolute test F1 difference | 0.063255 |
| Maximum absolute test precision difference | 0.060889 |
| Maximum absolute test recall difference | 0.071282 |

### 1.4 Limitations

Stochastic DP-SGD results are not numerically identical. Secure RNG remains disabled for research experimentation.

At the time of this verification, the corrected workflow had not been independently rerun as one uninterrupted command.

Host-level encryption protection and full operational legal compliance were not established by this verification.

## 2. Subsequent Reproduction and Integration Verification

Date: 20 December 2026

### 2.1 Expanded Reproduction Workflow

The expanded 15-stage reproduction workflow completed successfully in an isolated reproduction environment.

Independent integrity verification confirmed the following:

| Verification | Result |
|---|---|
| Evidence files | 140/140 PASSED |
| Recorded file sizes | 140/140 PASSED |
| SHA-256 hashes | 140/140 PASSED |

### 2.2 Computational Profiling Integration

Computational profiling table generation was subsequently integrated into Stage 13, with artifact verification and final manifest inclusion added to Stage 15.

Targeted runtime verification confirmed the following:

| Verification | Result |
|---|---|
| Peak memory configurations | 7/7 PASSED |
| FedAvg scalability configurations | 3/3 PASSED |
| Computational profiling tables | 2/2 GENERATED AND VERIFIED |
| Database provenance | PASSED |
| Historical evidence integrity | 140/140 PASSED |
| Updated configuration-only dry run | PASSED |
| Targeted integration verification | PASSED |

The original 140-file evidence manifest remains unchanged. The additional two table artifacts were verified separately.

No additional model retraining was performed during the targeted integration verification.

### 2.3 Limitations

The latest revised workflow had not been independently rerun end-to-end following the computational profiling integration.

See `compliance/logs/phase7_verification.md` for further details.

## 3. PR7 Supplementary Integration Verification

Date: 21 December 2026

### 3.1 Implementation

The existing 15-stage reproduction workflow was extended to incorporate PR7 synthetic retention and disposal verification within Stage 15 — Final Supplementary Verification.

The integration includes:

- Execution of the existing PR7 synthetic verification script.
- Verification of successful Python process execution.
- PowerShell output capture.
- Private verification evidence generation.
- Registration of PR7 evidence for SHA-256 manifest generation.
- Final JSON reporting.
- Explicit documentation of operational limitations.

All existing reproduction stages and experimental results were preserved.

### 3.2 Standalone PR7 Verification Results

| Verification | Result |
|---|---|
| Retention eligibility scenarios | 7/7 PASSED |
| Dry-run preservation | 7/7 PASSED |
| Controlled synthetic disposal | 2/2 PASSED |
| Protected file integrity | 5/5 PASSED |
| Temporary synthetic workspace cleanup | PASSED |
| Existing research files targeted | NO |
| Existing databases modified | NO |
| Real student records processed | NO |

**Final PR7 standalone synthetic verification: PASSED.**

### 3.3 Targeted Integration Verification Results

| Verification | Result |
|---|---|
| PR7 integration extraction | PASSED |
| Manifest registration inspection | PASSED |
| PowerShell syntax verification | PASSED |
| Git whitespace verification | PASSED |
| Configuration dry run | PASSED |
| Integrated Python execution | PASSED |
| PowerShell output capture | PASSED |
| Private evidence generation | PASSED |
| Verification markers | 11/11 PASSED |
| Evidence registration | PASSED |
| SHA-256 evidence integrity | PASSED |
| Targeted JSON report verification | PASSED |
| Database creation | NOT PERFORMED |
| Model retraining | NOT PERFORMED |
| Exit code | 0 |

**Final PR7 targeted integration verification: PASSED.**

### 3.4 Assessment

The targeted runtime verification successfully exercised the extracted PR7 execution block and representative evidence integrity and JSON reporting mechanisms.

The verification confirmed successful Python execution, PowerShell output capture, private evidence generation, evidence registration and SHA-256 integrity verification.

The original reproduction script was not modified during the targeted runtime test. Existing research evidence, databases and experimental results remained preserved.

### 3.5 Scope and Limitations

At the time of the targeted PR7 verification, full integration testing remained outstanding. The integrated 15-stage reproduction completed on 22 December 2026 with exit code 0 and independent verification of all 143 evidence files.

The successful PR7 synthetic verification does not establish full operational or institutional retention compliance.

The following requirements remain unestablished:

- Institutional retention approval.
- Operational retention enforcement.
- Actual duplicate dataset disposal.
- Secure erasure.

The targeted verification does not replace full end-to-end reproduction verification.

## 4. Overall Reproduction Verification Status

| Component | Status |
|---|---|
| Initial isolated reproduction | COMPLETED WITH CORRECTIVE INTERVENTION |
| Expanded 15-stage isolated reproduction | COMPLETED |
| Historical evidence integrity | 140/140 PASSED |
| Computational profiling integration | TARGETED VERIFICATION PASSED |
| PR7 standalone synthetic verification | PASSED |
| PR7 Stage 15 integration | IMPLEMENTED |
| PR7 targeted runtime verification | PASSED |
| Latest configuration-only dry run | PASSED |
| Latest PowerShell syntax verification | PASSED |
| Latest complete integrated reproduction | PASSED - 143/143 evidence files independently verified |
| Full operational legal compliance | NOT ESTABLISHED |

The recorded verification results demonstrate successful isolated reproduction, historical evidence integrity and targeted verification of subsequent workflow improvements, subject to the documented limitations.

## 5. Implementation and Verification References

- `scripts/reproduce_case_study.ps1`
- `compliance/tests/verify_retention_disposal.py`
- `compliance/logs/phase7_verification.md`
- `compliance/logs/retention_disposal_verification.md`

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
