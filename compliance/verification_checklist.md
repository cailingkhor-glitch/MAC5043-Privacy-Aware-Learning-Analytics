# Compliance Verification Checklist

## 1. Scope

This checklist assesses the Privacy-Aware Learning Analytics Data Management Framework developed for the MAC5043 Case Study.

The assessment considers a hypothetical Malaysian private higher education institution processing real student records. The experimental prototype uses the de-identified Open University Learning Analytics Dataset (OULAD).

The Malaysian Personal Data Protection Act 2010 and its 2024 amendment provide the local regulatory context. GDPR is used as a comparative compliance framework, subject to its territorial applicability under Article 3.

The checklist distinguishes implemented technical controls, experimental verification, proposed organisational measures and outstanding institutional requirements.

## 2. Verification Status Definitions

| Status | Meaning |
|---|---|
| Passed | Available experimental evidence satisfies the specified research acceptance criterion |
| Partially verified | Some supporting evidence is available, but additional verification is required |
| Documented | A proposed control or procedure has been documented |
| Pending | Implementation or verification evidence remains outstanding |
| Not applicable | The requirement is not applicable to the specified experimental scope, subject to justification |

## 3. Compliance Requirements

| ID | Legal provision | Control and verification criterion | Current status |
|---|---|---|---|
| C01 | PDPA General Principle, Section 6 | Establish lawful processing purposes and assess sensitive personal data | Documented; institutional verification pending |
| C02 | PDPA Notice and Choice, Section 7 | Establish an appropriate privacy notice and applicable notice procedures | Pending |
| C03 | PDPA Disclosure, Section 8 | Restrict unauthorised disclosure and review proposed information releases | Partially verified |
| C04 | PDPA Security, Section 9 | Implement database access restrictions and protected storage | Partially verified; restricted-role tests passed (10/10); storage and encryption verification incomplete |
| C05 | PDPA Retention, Section 10 | Establish retention periods and verify controlled disposal | Documented; operational verification pending |
| C06 | PDPA Data Integrity, Section 11 | Perform dataset validation and resolve key or relationship violations | Technical integrity checks passed within the experimental scope |
| C07 | PDPA Access, Section 12 | Establish authorised access and correction procedures | Pending |
| C08 | PDPA Amendment Act 2024 | Assess applicable breach response, DPO, portability, processor security and transfer obligations | Documented at planning level; verification pending |
| C09 | GDPR Article 5 | Apply purpose limitation, data minimisation, accuracy, security and accountability | Partially verified |
| C10 | GDPR Articles 6 and 9 | Establish applicable lawful processing bases and special-category safeguards | Pending institutional assessment |
| C11 | GDPR Article 25 | Apply privacy-by-design measures, identifier exclusion, DP-SGD and simulated FedAvg | Partially verified through experimental implementation |
| C12 | GDPR Article 32 | Verify access restrictions, encryption, recovery and appropriate security measures | Partially verified; additional security tests required |
| C13 | GDPR Article 35 | Document privacy risks, mitigation measures and residual risks through a DPIA | Research-level DPIA completed; institutional approval pending |
| C14 | GDPR Articles 15–22 | Establish and verify applicable data subject rights procedures | Pending |
| C15 | Education sector and ethical requirements | Evaluate fairness, transparency and human oversight | Documented; additional verification required |

## 4. Technical Privacy Acceptance Criteria

| ID | Original acceptance criterion | Available evidence | Status |
|---|---|---|---|
| PR1 | Reject 100% of predefined unauthorised database operations | Authorised analyst read of 23,977 records; 10/10 predefined unauthorised operations rejected (100%) | Passed within simulated role-testing scope |
| PR2 | Exclude student identifiers and unapproved attributes from predictors, with at most one selected record per student | 23,977 unique students; zero duplicate students, missing or invalid labels, overlapping split records and observed SQL consistency violations; 16 predictors; identifiers and original outcomes excluded | Technical checks passed; predictor necessity and approval pending |
| PR3 | Verify achieved epsilon does not exceed 1 at delta = 0.000001 for the designated DP-SGD experiment | Achieved epsilon = 0.992908 | Passed |
| PR4 | Record epsilon, delta, clipping norm, noise multiplier, sampling settings, training steps and accounting method | 40/40 original and retraining files and 1,200 epoch accounting values reproduced; maximum absolute error 0.0; 1,980 reconstructed steps per run | Reconstruction verified; direct historical step logging absent |
| PR5 | Record membership inference ROC-AUC for every applicable model and seed; assess the epsilon = 1 threshold of 0.55 or below | All 35 evaluations completed; all five epsilon = 1 experiments satisfied the threshold | Passed |
| PR6 | Verify restricted access to student-level data and model artefacts | Restricted-role access tests passed; data directory ACL reviewed; only data/README.md tracked under data/; dataset and model exclusion rules configured; individual file, model storage and database storage permissions not fully verified | Partially verified |
| PR7 | Document processing purposes, retention periods and disposal procedures | ROPA records purposes, proposed retention periods and controlled disposal arrangements | Documented; operational verification and approval pending |

## 5. Dataset and Feature Verification

| Verification parameter | Recorded result |
|---|---|
| Selected modelling records | 23,977 |
| Training records | 16,783 |
| Validation records | 3,597 |
| Testing records | 3,597 |
| Observation window | Day 0–60 |
| Student-level uniqueness | Verified by dataset integrity checks |
| Student identifiers as predictors | Excluded |
| Final outcome labels as predictors | Excluded |
| Fixed dataset split seed | 42 |
| Unique students | 23,977 |
| Duplicate students | 0 |
| Missing or invalid binary labels | 0 |
| Invalid active-day counts, inconsistent click totals and late registrations | 0 for each tested condition |
| Relational integrity violations | 0 across five checks |
| Overlapping split records | 0 |
| Original / encoded input features | 16 / 136 |
| Neural preprocessing | Fixed transformations |

The implemented dataset controls support data minimisation and integrity objectives. However, the necessity and appropriateness of all potentially sensitive predictors require separate institutional assessment.

## 6. Differential Privacy Verification

### 6.1 Privacy Accounting Results

| Target epsilon | Achieved epsilon | Delta | Noise multiplier | Budget status |
|---:|---:|---:|---:|---|
| 1 | 0.992908 | 0.000001 | 3.203125 | Passed |
| 3 | 2.994534 | 0.000001 | 1.347656 | Passed |
| 5 | 4.996318 | 0.000001 | 1.003418 | Passed |
| 10 | 9.998779 | 0.000001 | 0.746155 | Passed |

All twenty original and twenty controlled retraining DP-SGD runs satisfied their respective target budgets, as verified by retrospective RDP reconstruction.

### 6.2 Privacy Mechanism Settings

| Parameter | Recorded setting |
|---|---|
| Privacy unit | Student |
| Privacy scope | Fixed training partition |
| Privacy accountant | RDP |
| Maximum gradient norm | 1.0 |
| Poisson sampling | Enabled |
| Training epochs | 30 |
| Configured batch size | 256 |
| Sampling rate | 1/66 (approximately 0.015152) |
| Reconstructed steps per epoch | 66 |
| Reconstructed accounting steps per run | 1,980 |
| Delta | 0.000001 |
| Secure randomness | Disabled for research experimentation |

The designated epsilon = 1 configuration satisfies PR3.

The reported privacy expenditure applies to each individual training mechanism under the stated assumptions. It does not represent cumulative privacy expenditure across all experimental runs.

Retrospective RDP accounting reproduced all 40 result files (20 original and 20 controlled retraining) and all 1,200 epoch-level epsilon values with maximum absolute error 0.0 at a numerical tolerance of 1e-8 using Opacus 1.6.0. Historical optimiser steps were reconstructed from the recorded settings and training loop, not directly logged. The original direct-logging requirement therefore remains a limitation. The RDP warning about the largest alpha indicates potential for a tighter bound; the original settings were retained. No retraining was performed. The fixed-partition scope excludes end-to-end guarantees for label-stratified partitioning and other unaccounted processing.

## 7. Membership Inference Verification

### 7.1 Experimental Configuration

| Parameter | Recorded result |
|---|---|
| Attack method | Loss-based membership inference |
| Total evaluations | 35 |
| Model configurations | Seven |
| Model seeds | 42, 43, 44, 45 and 46 |
| Attack sampling seed | 42 |
| Member records per evaluation | 3,597 |
| Non-member records per evaluation | 3,597 |
| Total attack records per evaluation | 7,194 |
| Chance-level ROC-AUC reference | 0.5 |

### 7.2 Aggregate Membership Privacy Results

| Model configuration | Mean attack ROC-AUC |
|---|---:|
| Random Forest | 0.872367 |
| Matched Neural Network | 0.520349 |
| DP-SGD (epsilon = 1) | 0.505634 |
| DP-SGD (epsilon = 3) | 0.505368 |
| DP-SGD (epsilon = 5) | 0.505320 |
| DP-SGD (epsilon = 10) | 0.505687 |
| FedAvg | 0.506931 |

### 7.3 PR5 Acceptance Threshold

| Experiment | Target epsilon | Attack ROC-AUC | Maximum acceptable ROC-AUC | Status |
|---|---:|---:|---:|---|
| E07 | 1 | 0.505745 | 0.55 | Passed |
| E08 | 1 | 0.505292 | 0.55 | Passed |
| E09 | 1 | 0.505764 | 0.55 | Passed |
| E26 | 1 | 0.505980 | 0.55 | Passed |
| E27 | 1 | 0.505391 | 0.55 | Passed |

All applicable membership inference evaluations have been completed, and all five designated epsilon = 1 experiments satisfied the research-specific acceptance threshold.

PR5 is therefore satisfied within the defined experimental scope.

Near-chance attack ROC-AUC does not establish immunity against alternative privacy attacks.

## 8. Federated Learning Verification

| Parameter | Recorded result |
|---|---|
| Deployment | Local simulation |
| Simulated clients | Five |
| Communication rounds | Ten |
| Local epochs | Three |
| Client participation | 100% |
| Aggregation | Sample-weighted FedAvg |
| Missing training indices | Zero |
| Duplicate training indices | Zero |
| Membership inference target | Final global model |
| Formal differential privacy | Not provided |
| Secure aggregation | Not implemented |

The federated learning experiments demonstrate the feasibility of simulated distributed training. They do not establish production-level protection against malicious participants, intermediate model-update leakage or alternative inference attacks.

## 9. Preliminary Publication Verification

| Verification activity | Result |
|---|---|
| Membership inference JSON files | 35 available and numerically verified |
| Statistical summary JSON | Five expanded summaries available |
| Comparative analysis | Seven configurations compared; original and retraining results separated |
| Research figures | Eight PNG files generated at 300 DPI |
| Research tables | Seven tables; 15 CSV/Markdown files generated |
| Sensitive JSON field scan | No specified sensitive fields detected in the original Phase 7 review; expanded outputs pending disclosure inspection |
| Source code keyword scan | Six matches reviewed in the original Phase 7 scope; expanded source review pending |
| Hardcoded credentials in reviewed matches | None detected |
| Git ignore rules | Configured |
| Raw dataset publication | Excluded from proposed release |
| Individual prediction publication | Excluded from proposed release |
| Trained model publication | Excluded from proposed release |
| Aggregate result publication | Conditional release |

The preliminary keyword scans do not constitute an exhaustive repository security audit. Final disclosure inspection of the expanded results, source code, figures, tables and repository history remains pending. The current tracked-file ignore-rule check returned no matches; this does not establish that sensitive information has never been committed.

Aggregate membership inference statistics are not themselves formally differentially private releases.

Public disclosure remains subject to applicable dataset licensing, institutional requirements and residual disclosure risk assessment.

## 10. Outstanding Verification Activities

The following activities require further implementation or supporting evidence before institutional deployment:

- Independent login testing and integration of least-privilege access into existing training scripts, which still use the administrator account.
- Recursive file permissions, model artefact and database storage verification, and repository history disclosure review.
- Encryption and backup restoration verification.
- Retention and secure disposal testing.
- Assessment of student access and correction procedures.
- Fairness and subgroup performance evaluation.
- Direct logging of optimiser/accounting steps in future runs (historical accounting reconstructed successfully).
- Assessment of applicable breach notification and DPO obligations.
- Lawful processing and sensitive-data assessment.
- Final disclosure and international transfer review.
- Institutional risk acceptance and governance approval.

## 11. Overall Verification Outcome

The Case Study completed all 35 original model training experiments and all 35 membership inference evaluations.

The experimental evidence satisfies PR1, PR3 and PR5 within their defined research scopes. PR1 rejected ten of ten predefined operations using SET ROLE in an administrator session; the analyst was able to read the approved 17-column view containing 23,977 records.

PR2 technical checks passed, but predictor necessity and approval remain outstanding, especially disability-related information. PR4 accounting reconstruction passed for 40 runs and 1,200 epoch values with maximum absolute error 0.0, but direct historical step logging was absent. PR6 remains partially verified. PR7 is documented; actual disposal and institutional approval remain outstanding. The analyst view retains student-level demographic and behavioural data and is not anonymous.

These findings demonstrate progress towards the proposed privacy engineering objectives. They do not establish full legal compliance, institutional approval or production readiness.

The differential privacy and membership inference thresholds are research-specific acceptance criteria rather than statutory requirements.

## 12. Supporting Evidence

| Evidence file | Purpose |
|---|---|
| `results/random_forest_summary_5_runs.json` | Random Forest predictive performance |
| `results/neural_network_summary_5_runs.json` | Matched Neural Network predictive performance |
| `results/dp_sgd_summary_20_runs.json` | Original DP-SGD experiments and privacy accounting |
| `results/fedavg_summary_5_runs.json` | Federated learning performance |
| `results/mia_summary_35_runs.json` | Membership privacy and controlled retraining results |
| `results/comparative_summary_35_runs.json` | Comparative analysis |
| `results/comparative_results_35_runs.csv` | Comparative results |
| `results/figures_35_runs/` | Eight research figures |
| `results/tables_35_runs/` | Seven research tables |
| `results/privacy_accounting_verification_40_runs.json` | Expanded PR4 reconstruction evidence |
| `src/verify_privacy_accounting.py` | Retrospective accounting verification script |
| Phase9_01a and Phase9_01b screenshots | E07 and cross-experiment accounting reconstruction |
| Phase9_02a and Phase9_02b screenshots | Shared preprocessing and SQL integrity checks |
| Phase9_03a through Phase9_03g screenshots | Baseline permissions, role/view configuration and positive/negative access tests |
| Phase9_04a screenshot | Data folder ACL and Git exclusion evidence |
| `compliance/DPIA.md` | Privacy impact and residual risk assessment |
| `compliance/ROPA.md` | Processing activities and retention arrangements |
| `compliance/privacy_release_review.md` | Preliminary disclosure verification |

## 13. References

1. Malaysian Personal Data Protection Act 2010 (Act 709). https://www.pdp.gov.my/en/akta/pdp-act-2010-en/
2. Personal Data Protection (Amendment) Act 2024. https://www.pdp.gov.my/en/akta/personal-data-protection-amendment-act-2024/
3. General Data Protection Regulation (EU) 2016/679. https://eur-lex.europa.eu/eli/reg/2016/679/oj
4. National Institute of Standards and Technology (2025). Guidelines for Evaluating Differential Privacy Guarantees. NIST SP 800-226. https://doi.org/10.6028/NIST.SP.800-226
5. MAC5043 Assignment 2, Section 6.0 and Appendix 3.
