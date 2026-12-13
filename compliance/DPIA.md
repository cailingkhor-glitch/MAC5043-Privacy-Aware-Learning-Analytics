# Data Protection Impact Assessment (DPIA)

## 1. Scope

This assessment considers the proposed deployment of a Privacy-Aware Learning Analytics Data Management Framework within a Malaysian private higher education institution.

The current research prototype uses the de-identified Open University Learning Analytics Dataset (OULAD) to evaluate academic risk prediction using Random Forest, Matched Neural Network, Differentially Private Stochastic Gradient Descent (DP-SGD) and Federated Averaging (FedAvg).

The framework processes student demographic, registration, assessment and Virtual Learning Environment (VLE) interaction records within a defined Day-60 observation window.

This assessment incorporates the technical evidence obtained during the Case Study and does not constitute institutional approval for real-world deployment.

## 2. DPIA Screening

| Screening criterion | Applicability |
|---|---|
| Evaluation and profiling | Yes |
| Integration of multiple datasets | Yes |
| Sensitive personal data | Conditional |
| Large-scale processing | Conditional |
| Systematic monitoring | Yes |
| Innovative technology | Yes |
| Significant automated decisions | Not intended |

A full DPIA is proposed due to the combined risks of student profiling, systematic monitoring and educational data integration.

## 3. Necessity and Proportionality

The framework uses a defined Day-60 observation window to support early identification of academically at-risk students.

The modelling dataset contains 23,977 selected student records, divided into:

- Training: 16,783 records.
- Validation: 3,597 records.
- Testing: 3,597 records.

Student identifiers are retained for internal record linkage and integrity verification but excluded from model predictors.

Disability-related information and other potentially sensitive attributes require separate necessity, legal and ethical assessment before institutional deployment.

Predictions are intended to support academic intervention and human decision-making rather than automatically determine consequential student outcomes.

## 4. Implemented Privacy Engineering Measures

| Privacy measure | Case study implementation |
|---|---|
| Data minimisation | Defined Day-60 observation window and selected predictors |
| Identifier exclusion | Student identifiers excluded from model predictors |
| Dataset integrity | Student-level uniqueness and dataset validation checks |
| Differential privacy | DP-SGD with epsilon targets of 1, 3, 5 and 10 |
| Privacy accounting | RDP accountant, gradient clipping and Poisson sampling |
| Federated learning | Five simulated clients and sample-weighted FedAvg |
| Membership privacy evaluation | Loss-based membership inference across 21 experiments |
| Credential handling | Environment variables and runtime password entry |
| Publication controls | Preliminary sensitive information scans and conditional release review |

## 5. Experimental Privacy Evidence

### 5.1 Differential Privacy Verification

| Target epsilon | Achieved epsilon | Delta | Budget verification |
|---:|---:|---:|---|
| 1 | 0.992908 | 0.000001 | Passed |
| 3 | 2.994534 | 0.000001 | Passed |
| 5 | 4.996318 | 0.000001 | Passed |
| 10 | 9.998779 | 0.000001 | Passed |

All twelve DP-SGD membership evaluation runs satisfied their respective target privacy budgets.

The designated epsilon = 1 configuration satisfied the research-specific PR3 acceptance criterion.

### 5.2 Membership Inference Evaluation

| Model configuration | Mean attack ROC-AUC |
|---|---:|
| Random Forest | 0.872826 |
| Matched Neural Network | 0.519821 |
| DP-SGD (epsilon = 1) | 0.505601 |
| DP-SGD (epsilon = 3) | 0.505427 |
| DP-SGD (epsilon = 5) | 0.505120 |
| DP-SGD (epsilon = 10) | 0.505612 |
| FedAvg | 0.506901 |

All 21 membership inference evaluations were completed.

The three epsilon = 1 experiments satisfied the PR5 research-specific attack ROC-AUC threshold of 0.55 or below.

Random Forest demonstrated substantial empirical membership leakage, whereas the DP-SGD and FedAvg configurations demonstrated near-chance membership discrimination under the selected loss-based attack.

Near-chance attack performance does not establish immunity against alternative attacks.

## 6. Privacy Risk Assessment

| Privacy risk | Initial risk | Mitigation and available evidence | Estimated residual risk |
|---|---|---|---|
| Unauthorised access | High | PostgreSQL access controls and runtime credential handling; access-control evidence requires final review | Medium |
| Re-identification | High | De-identified research dataset, identifier exclusion and data minimisation | Medium |
| Membership inference | High | DP-SGD accounting and completed empirical membership evaluation | Medium |
| Federated model-update leakage | High | Local simulation and exclusion of individual client updates from proposed publication | High for deployment without additional safeguards |
| Algorithmic bias | High | Proposed subgroup evaluation and human oversight | High pending verification |
| Incorrect predictions | Medium | Predictive performance evaluation and proposed human review | Medium |
| Excessive retention | Medium | Proposed retention and controlled disposal procedures | Medium pending implementation verification |
| Aggregate information leakage | High | Preliminary sensitive information review and conditional publication | Medium pending final disclosure review |

Residual risk ratings are provisional research assessments rather than verified institutional risk acceptance decisions.

## 7. Privacy Guarantee Boundaries

The DP-SGD accounting results apply to individual training mechanisms under the stated fixed training partition and student-level privacy assumptions.

The individual epsilon values do not represent the cumulative privacy expenditure of all experimental runs.

Membership inference statistics calculated directly from training and testing records are not formally differentially private releases.

FedAvg is implemented as a local simulation without formal differential privacy or secure aggregation. Its membership inference evaluation targets the final global model rather than individual client models or intermediate updates.

Cryptographically secure randomness remains disabled during DP-SGD experimentation.

Additional privacy, security and governance measures are required before production deployment.

## 8. Publication and Disclosure Review

A preliminary privacy release review has been conducted covering:

- Twenty-one membership inference result files.
- One aggregate statistical summary.
- Six Python implementation scripts.

Raw student records, individual predictions, membership scores, database credentials and trained model weights are excluded from the proposed public release.

Publication of aggregate experimental results remains conditional on dataset licensing, institutional requirements and residual disclosure risk assessment.

Detailed release decisions are documented in `privacy_release_review.md`.

## 9. Review and Approval

The experimental findings provide evidence supporting the feasibility of the proposed privacy engineering measures.

However, the successful completion of experimental privacy acceptance criteria does not establish full compliance with the Malaysian Personal Data Protection Act or the GDPR.

Before real-world deployment, the institution must establish applicable lawful processing conditions, complete outstanding security and fairness assessments, verify retention and disposal procedures, and obtain appropriate governance approval.

Unresolved high risks must be escalated before deployment. Regulatory consultation should be considered where legally applicable.

The DPIA must be reviewed following significant changes to the framework, processing purposes, data categories or deployment environment.

## 10. Verification Status

- Experimental privacy accounting: Completed.
- Membership inference evaluation: Completed.
- Preliminary publication risk review: Completed.
- Full organisational compliance verification: Pending.
- Institutional DPIA approval: Not obtained.
- Production deployment approval: Not obtained.

This document represents an updated research-level DPIA supported by experimental evidence.

## 11. References

1. GDPR, Articles 35 and 36. https://eur-lex.europa.eu/eli/reg/2016/679/oj
2. Malaysian Personal Data Protection Act 2010.
3. Personal Data Protection (Amendment) Act 2024.
4. National Institute of Standards and Technology (2025). Guidelines for Evaluating Differential Privacy Guarantees. NIST SP 800-226. https://doi.org/10.6028/NIST.SP.800-226
5. MAC5043 Assignment 2, Section 6.5, Tables 6.7 and 6.8.

## 12. Supporting Experimental Evidence

- `results/dp_sgd_summary.json`
- `results/fedavg_summary.json`
- `results/mia_summary.json`
- `compliance/privacy_release_review.md`
- `compliance/verification_checklist.md`