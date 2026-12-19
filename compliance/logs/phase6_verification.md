# Phase 6: Privacy Compliance and Security Verification

Verification completed: 20 December 2026.

## 1. Objective

Phase 6 evaluates the technical privacy and security controls implemented within the privacy-aware learning analytics research framework.

The verification covers database access control, data minimisation, differential privacy accounting, empirical membership inference, restricted storage, encryption in transit, data-subject access and documented retention controls.

## 2. Database Access Control

The PostgreSQL restricted analyst view and role permissions were reviewed.

- Authorised analyst access: verified.

- Negative access-control scenarios: 10/10 passed.

- Direct student identifiers excluded from the restricted analyst view.

- Original academic outcomes excluded from model predictors.

- Binary at-risk labels retained for supervised evaluation.

Independent user authentication and strict least-privilege model training have not been fully established.

## 3. Data Minimisation

Technical data minimisation checks passed.

The modelling dataset contains 23,977 records representing 23,977 unique students.

Predictors are restricted to the designated Day-60 observation window.

The necessity and institutional approval of demographic predictors, particularly disability-related information, remain outstanding.

The restricted analyst view contains student-level information and is not considered anonymous.

## 4. Differential Privacy Verification

All 20 original DP-SGD configurations and 20 historical controlled-retraining configurations satisfied their recorded target privacy budgets.

- Target epsilon values: 1, 3, 5 and 10.

- Delta: 0.000001.

- Privacy accountant: RDP.

- Maximum gradient norm: 1.0.

- Historical accounting files reconstructed: 40/40.

- Epoch-level epsilon values reproduced: 1,200/1,200.

- Maximum absolute reconstruction error: 0.0.

- Numerical tolerance: 1e-8.

- Privacy control unit tests: 9/9 passed.

The designated epsilon = 1 configuration achieved an epsilon of approximately 0.992908.

Historical optimiser steps were reconstructed from recorded settings rather than directly logged during the original experiments.

The reported privacy budgets apply to individual training mechanisms under the stated assumptions. No cumulative or end-to-end differential privacy guarantee is claimed.

## 5. Empirical Membership Privacy

The original evaluation included 35 controlled-retraining membership inference experiments across seven model configurations and five model seeds.

All five designated epsilon = 1 membership inference evaluations satisfied the research-specific attack ROC-AUC threshold of 0.55 or below.

A supplementary low-FPR evaluation completed a further 35 controlled-retraining experiments.

The supplementary evaluation measured true-positive rates at false-positive rates of 1% and 0.1%.

Near-chance attack performance does not establish protection against every membership inference attack.

Aggregate evaluation statistics are not themselves established as formally differentially private releases.

FedAvg remains a local simulation without formal differential privacy or secure aggregation.

## 6. Restricted Storage and Encryption at Rest

The following controls were inspected:

| Control | Verification result |

|---|---|

| Data directory permissions | Inspected |

| Individual dataset CSV files | 14 inspected |

| Supplementary JSON files | 49 inspected |

| Supplementary file ownership | Verified |

| Private evidence directory | Restricted permissions inspected |

| PostgreSQL storage location | Protected C drive |

| PostgreSQL storage directories | Selected permissions inspected |

| PostgreSQL service identity | NetworkService verified |

| BitLocker version | 2.0 |

| Encryption algorithm | XTS-AES 128 |

| Used-space encryption | 100% |

| BitLocker protection | On |

The inspected local account retains full control over selected PostgreSQL storage directories.

Complete recursive storage coverage, strict least privilege and comprehensive backup protection remain outstanding.

PR6 therefore remains partially verified.

## 7. Encryption in Transit

Initial testing identified two outstanding controls:

- Mandatory TLS enforcement was not established.

- Trusted server certificate verification could not be completed.

Both controls were subsequently remediated and reverified on 20 December 2026.

### 7.1 Final TLS verification

| Verification | Observed result | Status |

|---|---|---|

| TLS protocol | TLS 1.3 | Passed |

| Cipher | TLS_AES_256_GCM_SHA384 | Passed |

| TCP authentication rules | Four hostssl rules | Passed |

| Authentication rule parsing | No errors reported | Passed |

| Password authentication | SCRAM-SHA-256 retained | Verified |

| OpenSSL certificate verification | Successful | Passed |

| Trusted certificate verification | sslmode=verify-full | Passed |

| Unencrypted IPv4 connection | Rejected | Passed |

| Unencrypted IPv6 connection | Rejected | Passed |

| Python trusted TLS connection | Successful | Passed |

| Case study database records | 23,977 | Passed |

| Case study unique students | 23,977 | Passed |

| Reproduction database records | 23,977 | Passed |

| Reproduction database unique students | 23,977 | Passed |

The original PostgreSQL authentication configuration backup was preserved in restricted local storage.

The local self-signed server certificate was explicitly trusted for certificate and hostname verification.

The mandatory TLS requirement applies to the configured local TCP connections.

Existing experimental scripts retain sslmode=require. Application-wide hostname verification and production certificate management remain outstanding.

Matching dataset counts do not independently establish complete database integrity.

Detailed evidence: storage_tls_verification.md.

## 8. Data-Subject Right of Access

The synthetic data-subject access demonstration completed five verification scenarios.

| Scenario | Result |

|---|---|

| DSR01: Authorised student request | Passed |

| DSR02: Cross-student access rejection | Passed |

| DSR03: Unauthorised requester rejection | Passed |

| DSR04: Second authorised student request | Passed |

| DSR05: Demonstration cleanup and dataset preservation | Passed |

Total scenarios: 5/5 passed.

The demonstration used synthetic student records and simulated database roles.

Demonstration objects were rolled back, and the original dataset count remained unchanged.

The demonstration does not establish full operational identity verification or legal compliance.

## 9. Retention and Disclosure Controls

The retention approach and temporary recovery artefact disposal were documented.

Current repository checks and targeted historical filename checks did not identify the selected raw dataset, trained-model or database-backup artefact patterns.

Dataset files, trained model weights, credentials and private evidence are excluded from the intended research release.

Operational retention enforcement, secure erasure, comprehensive historical disclosure review and institutional release approval remain outstanding.

## 10. Privacy Requirement Outcomes

| Requirement | Verification outcome | Status |

|---|---|---|

| PR1: Access control | Restricted-role access and 10 negative tests verified | Passed within technical scope |

| PR2: Data minimisation | Technical predictor restrictions verified; necessity approval outstanding | Partially verified overall |

| PR3: Differential privacy | Designated epsilon target satisfied | Passed within stated assumptions |

| PR4: Privacy accounting | 40 reconstructions and 1,200 epoch values verified; direct historical step logs absent | Reconstruction verified |

| PR5: Membership inference | Original and supplementary empirical evaluations completed | Passed within selected attack scope |

| PR6: Restricted storage | Selected file permissions, used-space encryption, mandatory TLS and local certificate verification demonstrated | Partially verified |

| PR7: Retention and disposal | Retention documentation and temporary artefact disposal verified | Partially verified |

## 11. Compliance Documentation

The following documents were updated to reflect the verified controls and remaining limitations:

- Project README.md

- compliance/DPIA.md

- compliance/README.md

- compliance/ROPA.md

- compliance/privacy_release_review.md

- compliance/verification_checklist.md

The documentation distinguishes technical verification from institutional approval and full operational legal compliance.

## 12. Evidence Files

- compliance/logs/storage_tls_verification.md

- compliance/logs/encryption_at_rest_verification.txt

- compliance/logs/database_storage_location_verification.txt

- compliance/logs/database_access_role_verification.txt

- compliance/logs/identifier_preprocessing_verification.txt

- compliance/logs/data_subject_access_verification.txt

- compliance/logs/privacy_control_tests.xml

- compliance/logs/phase1_verification.md

- compliance/logs/phase3_verification.md

- compliance/logs/phase4_verification.md

- compliance/tests/verify_data_subject_access.sql

- results/privacy_accounting_verification_40_runs.json

- results/mia_low_fpr_summary.json

## 13. Remaining Limitations

- Application-wide trusted certificate validation.

- Production certificate issuance and renewal management.

- Independent authentication and strict least privilege.

- Complete recursive storage and backup protection.

- Direct historical optimiser-step accounting logs.

- Cumulative differential privacy accounting where applicable.

- Operational retention enforcement and secure erasure.

- Comprehensive disclosure review and institutional approval.

- Generalisation beyond the selected empirical privacy evaluation.

## 14. Final Phase 6 Outcome

The planned local research privacy and security verification activities have been completed, with residual limitations documented.

Mandatory local TCP TLS enforcement: PASSED.

Explicit trusted server certificate verification: PASSED.

Original experimental results: PRESERVED.

Original training implementations: PRESERVED.

Phase 6 technical verification activities: COMPLETED.

Full operational and regulatory compliance: NOT ESTABLISHED.
