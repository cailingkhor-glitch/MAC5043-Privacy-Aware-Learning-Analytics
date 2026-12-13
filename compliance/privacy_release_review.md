# Privacy Release Review

## 1. Purpose and Scope

This review evaluates the proposed release of source code and aggregate experimental results generated during the MAC5043 Privacy-Aware Learning Analytics Case Study using the de-identified Open University Learning Analytics Dataset (OULAD).

The review covers 21 membership inference evaluation result files, one statistical summary file and six Python implementation scripts.

## 2. Technical Verification

| Verification | Result |
|---|---|
| Membership inference result files | 21 available |
| Statistical summary | Available |
| Internal experimental consistency | Passed |
| Preliminary sensitive JSON field scan | No specified sensitive fields detected |
| Source code keyword scan | Six matches identified and reviewed |
| Hardcoded credentials in reviewed matches | None detected |
| Student identifier exclusion checks | Verified in reviewed source code |
| Raw student records in proposed release files | Not intended for release |

The keyword scans provide preliminary evidence and do not constitute an exhaustive security or disclosure audit.

## 3. Experimental Privacy Findings

All 21 membership inference evaluations were completed using controlled retraining and a consistent loss-based evaluation methodology.

| Model configuration | Mean attack ROC-AUC | Achieved epsilon |
|---|---:|---:|
| Random Forest | 0.872826 | N/A |
| Matched Neural Network | 0.519821 | N/A |
| DP-SGD (epsilon = 1) | 0.505601 | 0.992908 |
| DP-SGD (epsilon = 3) | 0.505427 | 2.994534 |
| DP-SGD (epsilon = 5) | 0.505120 | 4.996318 |
| DP-SGD (epsilon = 10) | 0.505612 | 9.998779 |
| FedAvg | 0.506901 | N/A |

All twelve DP-SGD membership evaluation runs satisfied their respective target privacy budgets.

The epsilon = 1 experiments also satisfied the research-specific membership inference acceptance threshold of attack ROC-AUC ≤ 0.55.

These thresholds are experimental acceptance criteria rather than statutory compliance requirements.

## 4. Proposed Information Release Decisions

| Information category | Release decision |
|---|---|
| Python implementation scripts | Eligible after final source review |
| Experimental configurations | Eligible after final review |
| Aggregate predictive metrics | Conditional release |
| Aggregate membership inference metrics | Conditional release |
| Differential privacy accounting parameters | Conditional release |
| Aggregate statistical summaries | Conditional release |
| Raw OULAD records | Excluded |
| Student identifiers | Excluded |
| Individual prediction probabilities | Excluded |
| Individual membership scores and losses | Excluded |
| Database credentials | Excluded |
| Trained model weights | Retained locally |
| Local database files | Excluded |

Conditional release requires confirmation of the applicable dataset licence, institutional requirements and residual disclosure risks.

## 5. Privacy Guarantee Boundaries

The DP-SGD privacy accounting results apply to individual training mechanisms under the specified fixed training partition and student-level privacy assumptions.

The reported epsilon values do not represent a cumulative privacy budget covering every experimental run.

Membership inference statistics are calculated using training and testing records and are not themselves formally differentially private releases.

Near-chance membership inference ROC-AUC does not demonstrate immunity against alternative attacks.

FedAvg is implemented as a local simulation without formal differential privacy or secure aggregation. Its membership inference evaluation targets the final global model rather than individual client models or intermediate updates.

Secure randomness remains disabled in the experimental DP-SGD implementation. Production deployment would require additional security, privacy and governance verification.

## 6. Residual Risk and Mitigation

| Residual risk | Mitigation |
|---|---|
| Membership inference | Empirical evaluation and DP-SGD accounting |
| Aggregate information leakage | Restricted and reviewed result publication |
| Cumulative privacy expenditure | Separate accounting of multiple releases where applicable |
| Credential exposure | Environment variables and runtime password entry |
| Student identifier exposure | Exclusion from model predictors and published results |
| Federated model-update leakage | No publication of individual client updates |
| Accidental dataset publication | Git ignore rules and explicit file staging |

## 7. Review Outcome

The preliminary technical review supports consideration of a limited research release containing source code and aggregate experimental results.

This assessment does not constitute institutional approval, legal certification or proof of complete privacy protection.

Public release remains subject to final disclosure review and applicable dataset licensing and institutional requirements.

## 8. Reference

National Institute of Standards and Technology (2025). Guidelines for Evaluating Differential Privacy Guarantees. NIST Special Publication 800-226.

https://doi.org/10.6028/NIST.SP.800-226