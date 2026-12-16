# Data Protection Impact Assessment (DPIA)

## 1. Scope

This assessment considers the proposed deployment of a Privacy-Aware Learning Analytics Data Management Framework within a Malaysian private higher education institution. The research prototype uses the de-identified Open University Learning Analytics Dataset (OULAD) to evaluate academic risk prediction using Random Forest, Matched Neural Network, Differentially Private Stochastic Gradient Descent (DP-SGD) and Federated Averaging (FedAvg).

The local PostgreSQL and Python environment processes demographic, registration, assessment and Virtual Learning Environment (VLE) records. Day-60 predictors are derived from student attributes, registration and learning activity; final academic outcomes are used to construct prediction labels. The assessment covers research processing, model training, membership inference evaluation and conditional disclosure of aggregate results. It does not constitute institutional approval. Malaysian PDPA provides the local regulatory context; GDPR is a comparative framework subject to its territorial applicability.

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

A full institutional DPIA is proposed due to the combined risks of student profiling, systematic monitoring and educational data integration.

## 3. Necessity and Proportionality

The Day-60 observation window supports early identification of academically at-risk students. The modelling dataset contains 23,977 unique students, split into 16,783 training, 3,597 validation and 3,597 testing records. The fixed split seed is 42.

SQL and preprocessing verification reported zero duplicate students, missing or invalid labels, overlapping split records, inconsistent click totals and invalid registration dates. All five relational integrity checks returned zero invalid records. VLE predictors are restricted to days 0–60. The neural preprocessing produces 136 encoded features from 16 original predictors.

Student identifiers are retained for internal linkage and integrity verification but excluded from predictors. Original final outcomes are also excluded from predictors; the derived binary at_risk label is used for supervised learning. The restricted analyst view contains 16 predictors and the binary label, without direct student identifiers or original outcomes.

Disability-related information and other potentially sensitive attributes require separate necessity, legal and ethical assessment. Predictor approval remains outstanding. The analyst view is not anonymous. Predictions are intended to support human academic intervention rather than automatically determine consequential student outcomes.

## 4. Implemented Privacy Engineering Measures

| Privacy measure | Case study implementation and verification |
|---|---|
| Data minimisation | Day-60 window, selected predictors and SQL runtime checks |
| Identifier exclusion | Student IDs and original outcomes excluded from predictors |
| Dataset integrity | Student uniqueness, split separation and relational integrity verified |
| Database access control | Restricted NOLOGIN roles; analyst view SELECT only; 10/10 predefined unauthorised operations rejected |
| Differential privacy | DP-SGD with epsilon targets of 1, 3, 5 and 10 |
| Privacy accounting | RDP, clipping, Poisson sampling and retrospective reconstruction of 40 runs (20 original and 20 controlled retraining) |
| Federated learning | Five simulated clients and sample-weighted FedAvg |
| Membership privacy evaluation | Loss-based membership inference across 35 controlled retraining evaluations |
| Credential handling | Environment variables and runtime password entry |
| Restricted storage | Data directory ACL reviewed; dataset and model exclusion rules configured; partial verification |
| Retention and disposal | Proposed schedules and controlled disposal documented in ROPA |
| Publication controls | Preliminary sensitive information scans and conditional release review |

## 5. Experimental Privacy Evidence

### 5.1 Differential Privacy Verification

| Target epsilon | Achieved epsilon | Delta | Budget verification |
|---:|---:|---:|---|
| 1 | 0.992908 | 0.000001 | Passed |
| 3 | 2.994534 | 0.000001 | Passed |
| 5 | 4.996318 | 0.000001 | Passed |
| 10 | 9.998779 | 0.000001 | Passed |

All 20 original and 20 controlled-retraining DP-SGD result files satisfied their respective target budgets in retrospective accounting verification. The designated epsilon = 1 configuration satisfies PR3. PR4 reconstruction using Opacus 1.6.0 reproduced all 1,200 recorded epoch accounting values with maximum absolute error 0.0 at a numerical tolerance of 1e-8, without model retraining, using 66 steps per epoch, 30 epochs and 1,980 reconstructed steps per run. These steps were reconstructed from recorded parameters and were not independently logged during historical training.

### 5.2 Membership Inference Evaluation

| Model configuration | Mean attack ROC-AUC |
|---|---:|
| Random Forest | 0.872367 |
| Matched Neural Network | 0.520349 |
| DP-SGD (epsilon = 1) | 0.505634 |
| DP-SGD (epsilon = 3) | 0.505368 |
| DP-SGD (epsilon = 5) | 0.505320 |
| DP-SGD (epsilon = 10) | 0.505687 |
| FedAvg | 0.506931 |

All 35 original training experiments and 35 membership inference evaluations were completed across seven configurations and five model seeds (42, 43, 44, 45 and 46). All five epsilon = 1 experiments (E07, E08, E09, E26 and E27) satisfied the PR5 research-specific attack ROC-AUC threshold of 0.55 or below. Random Forest exhibited substantial empirical membership leakage, whereas DP-SGD and FedAvg showed near-chance discrimination under the selected loss-based attack. Near-chance performance does not establish immunity against alternative attacks.

### 5.3 Database Access Control Verification (PR1)

The administrator created restricted roles mac5043_analyst and mac5043_unauthorised. The analyst was granted SELECT access to public.day60_analyst_view, while direct access to raw tables and the original modelling view was restricted.

| Verification | Observed result |
|---|---|
| Authorised analyst read | 23,977 records accessible |
| Analyst view columns | 17; no id_student or final_result |
| Analyst INSERT, UPDATE, DELETE and public schema CREATE privileges | Absent |
| Predefined unauthorised operations rejected | 10/10 |
| Rejection rate | 100% |
| PR1 | Passed within simulated role-testing scope |

Tests used SET ROLE within an administrative session, not independent authenticated accounts. Existing training scripts were not demonstrated to operate under the restricted analyst role.

### 5.4 Storage and Retention Evidence (PR6–PR7)

The data directory ACL listed SYSTEM, Administrators and the local account with full control. Only data/README.md was tracked under data/. Git exclusion rules cover dataset files in designated directories, credential files and common trained model artefacts. Individual file permissions, database storage, model storage, encryption, backup recovery and historical repository disclosure have not been fully verified. PR6 remains partially verified.

The ROPA documents processing purposes, proposed retention periods and controlled disposal arrangements. Actual disposal and institutional approval remain pending. PR7 is documented; operational verification is outstanding.

## 6. Privacy Risk Assessment

| Privacy risk | Initial risk | Mitigation and available evidence | Estimated residual risk |
|---|---|---|---|
| Unauthorised access | High | Restricted analyst view, role permissions, successful authorised read and 10/10 negative tests | Medium; independent authentication and storage controls pending |
| Re-identification | High | De-identified source data, identifier exclusion and minimised view | Medium; demographic linkage risk remains |
| Membership inference | High | DP-SGD accounting and completed empirical evaluation; Random Forest leakage observed | Medium for evaluated DP mechanisms; high for unrestricted Random Forest release |
| Federated model-update leakage | High | Local simulation and exclusion of individual client updates from proposed publication | High for deployment without additional safeguards |
| Algorithmic bias | High | Proposed subgroup evaluation and human oversight | High pending verification |
| Incorrect predictions | Medium | Predictive performance evaluation and proposed human review | Medium |
| Excessive retention | Medium | Proposed retention and controlled disposal procedures | Medium pending implementation verification |
| Aggregate information leakage | High | Preliminary information review and conditional publication | Medium pending final disclosure review |
| Storage or backup exposure | High | Data directory ACL and Git exclusions reviewed | Medium to high pending encryption, file-level and backup verification |

Residual ratings are provisional qualitative research assessments, not measured probabilities or institutional risk acceptance decisions. No unresolved risk is deemed accepted for production deployment.

## 7. Privacy Guarantee Boundaries

The DP-SGD accounting results apply to individual training mechanisms under the stated fixed training partition and student-level privacy assumptions. They do not establish an end-to-end guarantee for all data preparation, selection or publication activities. The individual epsilon values do not represent cumulative privacy expenditure across all runs. Composition must be considered where multiple outputs concerning the same protected data are released.

Membership inference statistics calculated directly from training and testing records are not formally differentially private releases. FedAvg is a local simulation without formal differential privacy or secure aggregation; the attack targets the final global model, not intermediate updates or client models. Cryptographically secure randomness remains disabled during DP-SGD experimentation.

Additional privacy, security and governance measures are required before production deployment.

## 8. Publication and Disclosure Review

The preliminary privacy release review covered 21 membership inference JSON files, one aggregate statistical summary and six Python implementation scripts. This historical review does not establish disclosure safety for the expanded study. The current candidate release scope includes 70 individual experimental result files, five expanded statistical summaries, two comparative result files, eight PNG figures and seven research tables (15 table files including the combined Markdown document), 35 experiment configurations, updated source scripts, PR4 accounting evidence and revised documentation. Final file-level disclosure review, figure and metadata inspection, and repository history review remain pending.

Raw student records, individual predictions, membership scores, database credentials, local database files, trained model weights and individual client updates are excluded from the proposed public release. Source code and aggregate results may be considered for publication only following licensing, institutional and residual disclosure risk assessment. Preliminary keyword scans are not an exhaustive security audit. Detailed release decisions are documented in `privacy_release_review.md`.

## 9. Review and Approval

The experimental findings support the feasibility of the proposed privacy engineering measures but do not establish full compliance with the Malaysian PDPA or GDPR. Before real-world deployment, the institution must establish applicable lawful processing conditions, justify sensitive predictors, complete security and fairness assessments, provide applicable student rights procedures, verify retention and disposal and obtain governance approval.

Unresolved high risks must be escalated before deployment. Regulatory consultation should be considered where legally applicable. The DPIA must be reviewed following significant changes to processing purposes, data categories, risks or deployment environment.

## 10. Verification Status

| Requirement | Status |
|---|---|
| PR1 — Database access control | Passed within simulated role-testing scope |
| PR2 — Data minimisation | Technical checks passed; predictor necessity and approval pending |
| PR3 — Privacy budget | Passed within stated assumptions |
| PR4 — Privacy accounting | 40/40 reconstructions verified; 1,200 epoch values reproduced with zero numerical error; direct historical step logging absent |
| PR5 — Membership inference | Passed within defined experimental scope; 35 evaluations completed and all five epsilon = 1 runs met the acceptance threshold |
| PR6 — Restricted storage | Partially verified |
| PR7 — Retention and disposal | Documented; operational verification and approval pending |
| Preliminary publication review | Completed for original reviewed scope; final review pending |
| Full organisational compliance | Pending |
| Institutional DPIA approval | Not obtained |
| Production deployment approval | Not obtained |

This research-level DPIA records completed technical evidence and outstanding operational requirements. It is not a legal certification.

## 11. References

1. GDPR, Articles 35 and 36. https://eur-lex.europa.eu/eli/reg/2016/679/oj
2. Malaysian Personal Data Protection Act 2010 (Act 709).
3. Personal Data Protection (Amendment) Act 2024.
4. National Institute of Standards and Technology (2025). Guidelines for Evaluating Differential Privacy Guarantees. NIST SP 800-226. https://doi.org/10.6028/NIST.SP.800-226
5. MAC5043 Assignment 2, Section 6.5, Tables 6.7 and 6.8 (existing project reference, not independently rechecked in this revision).

## 12. Supporting Experimental Evidence

Paths are relative to the repository root.

- `results/random_forest_summary_5_runs.json`
- `results/neural_network_summary_5_runs.json`
- `results/privacy_accounting_verification_40_runs.json`
- `src/verify_privacy_accounting.py`

- `results/dp_sgd_summary_20_runs.json`
- `results/fedavg_summary_5_runs.json`
- `results/mia_summary_35_runs.json`
- `results/comparative_summary_35_runs.json`
- `results/comparative_results_35_runs.csv`
- `results/figures_35_runs/`
- `results/tables_35_runs/final_research_tables.md`
- `compliance/privacy_release_review.md`
- `compliance/verification_checklist.md`
- `compliance/ROPA.md`

Supporting local evidence screenshots: Phase9_02a_Data_Minimisation_Verification.png; Phase9_02b_SQL_Data_Minimisation_and_Integrity.png; Phase9_03f_Authorised_Analyst_Access.png; Phase9_03g_Unauthorised_Access_Verification.png; Phase9_04a_Restricted_Data_Storage.png (proposed evidence filenames; actual saved locations to be confirmed by researcher).
