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
| C04 | PDPA Security, Section 9 | Implement database access restrictions and protected storage | Partially verified; 10/10 restricted-role tests passed; TLS 1.3 demonstrated; mandatory local TCP TLS enforcement and trusted certificate verification passed; full storage protection and application-wide certificate validation remain outstanding |
| C05 | PDPA Retention, Section 10 | Establish retention periods and verify controlled disposal | Partially verified; temporary recovery database and backup deletion confirmed; operational retention enforcement and secure erasure pending |
| C06 | PDPA Data Integrity, Section 11 | Perform dataset validation and resolve key or relationship violations | Technical integrity checks passed within the experimental scope |
| C07 | PDPA Access, Section 12 | Establish authorised access and correction procedures | Partially verified; five synthetic access scenarios passed; correction and operational identity verification pending |
| C08 | PDPA Amendment Act 2024 | Assess applicable breach response, DPO, portability, processor security and transfer obligations | Documented at planning level; verification pending |
| C09 | GDPR Article 5 | Apply purpose limitation, data minimisation, accuracy, security and accountability | Partially verified |
| C10 | GDPR Articles 6 and 9 | Establish applicable lawful processing bases and special-category safeguards | Pending institutional assessment |
| C11 | GDPR Article 25 | Apply privacy-by-design measures, identifier exclusion, DP-SGD and simulated FedAvg | Partially verified through experimental implementation |
| C12 | GDPR Article 32 | Verify access restrictions, encryption, recovery and appropriate security measures | Partially verified; restricted-role tests, TLS 1.3 and basic backup recovery demonstrated; additional security tests required |
| C13 | GDPR Article 35 | Document privacy risks, mitigation measures and residual risks through a DPIA | Research-level DPIA completed; institutional approval pending |
| C14 | GDPR Articles 15–22 | Establish and verify applicable data subject rights procedures | Partially verified; 5/5 synthetic right-of-access scenarios passed; other rights and operational procedures pending |
| C15 | Education sector and ethical requirements | Evaluate fairness, transparency and human oversight | Partially verified; exploratory gender and age-band F1 evaluation completed; broader fairness, transparency and human oversight assessment pending |

## 4. Technical Privacy Acceptance Criteria

| ID | Original acceptance criterion | Available evidence | Status |
|---|---|---|---|
| PR1 | Reject 100% of predefined unauthorised database operations | Authorised analyst read of 23,977 records; 10/10 predefined unauthorised operations rejected (100%) | Passed within simulated role-testing scope |
| PR2 | Exclude student identifiers and unapproved attributes from predictors, with at most one selected record per student | 23,977 unique students; zero duplicate students, missing or invalid labels, overlapping split records and observed SQL consistency violations; 16 predictors; identifiers and original outcomes excluded | Technical checks and supplementary predictor ablation passed; institutional necessity and approval remain outstanding |
| PR3 | Verify achieved epsilon does not exceed 1 at delta = 0.000001 for the designated DP-SGD experiment | Achieved epsilon = 0.992908 | Passed |
| PR4 | Record epsilon, delta, clipping norm, noise multiplier, sampling settings, training steps and accounting method | 40/40 original and retraining files and 1,200 epoch accounting values reproduced; maximum absolute error 0.0; 1,980 reconstructed steps per run | Historical reconstruction verified; supplementary direct step logging passed for 2/2 representative runs |
| PR5 | Record membership inference ROC-AUC for every applicable model and seed; assess the epsilon = 1 threshold of 0.55 or below | All 35 evaluations completed; all five epsilon = 1 experiments satisfied the threshold | Passed |
| PR6 | Verify restricted access to student-level data and model artefacts | Restricted-role testing completed; 14 dataset CSV files and 49 supplementary JSON file permissions inspected; supplementary ownership confirmed; PostgreSQL directory permissions and service identity inspected; current and targeted historical filename checks completed; BitLocker 100% used-space encryption with protection on | Partially verified; complete recursive coverage, backup protection, strict least privilege and broader disclosure review remain outstanding |
| PR7 | Document processing purposes, retention periods and disposal procedures | ROPA records purposes, proposed retention periods and controlled disposal arrangements; temporary recovery database and backup file removed; original modelling count preserved | Documented; limited disposal demonstration passed; operational enforcement, secure erasure and approval pending |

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
| Dataset SHA-256 verification | Seven of seven local CSV files matched the recorded manifest in a fresh workspace |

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

### 8.1 Supplementary technical verification (16 December 2026)

| Control | Recorded evidence | Remaining limitation |
|---|---|---|
| Privacy unit tests | 9/9 passed in original and fresh environments; zero failures | Seven warnings, including disabled secure randomness and RDP order range; tests do not certify production privacy |
| Data-subject access | 5/5 synthetic scenarios passed using simulated roles and row-level security; demonstration rolled back and original modelling count remained 23,977 | Independent authentication, real request handling, correction and other rights not verified |
| Encryption in transit | PostgreSQL TLS 1.3 with TLS_AES_256_GCM_SHA384 using sslmode=require | Mandatory TLS enforced for local TCP connections; trusted certificate and hostname verification passed using sslmode=verify-full |
| Storage encryption | BitLocker 2.0, XTS-AES 128, 100% used-space encryption with protection on | Selected storage locations verified; complete unused-space and backup coverage unverified |
| Backup and restoration | Custom-format backup restored into separate database; 23,977 records and 23,977 unique students recovered | Record-by-record integrity and operational recovery objectives not established |
| Temporary data disposal | Recovery database absent, backup file absent and original modelling count preserved at 23,977 | Ordinary deletion, not forensic secure erasure or operational retention enforcement |
| Clean environment | Seven checksums matched, 96 pinned packages installed, pip check passed, nine tests passed | Database-to-results reproduction completed with corrective intervention and manual resumption; the subsequent integrated 15-stage reproduction passed with 143 evidence files independently verified |

### 8.2 Exploratory fairness and efficiency

| Metric | S01 matched neural network | S02 DP-SGD (epsilon = 1) |
|---|---:|---:|
| Training time (s) | 7.463460 | 17.687305 |
| Peak process working set (MiB) | 475.746094 | 487.171875 |
| Gender F1 gap | 0.060724 | 0.157010 |
| Age-band F1 gap | 0.045944 | 0.188022 |

Both supplementary runs used seed 42 and the fixed dataset split. Small age subgroups were suppressed using a minimum size of 30. One run per model does not establish general fairness effects. Subgroup metrics are not formally DP releases. S02 achieved epsilon 0.992908 at delta 0.000001 and adds privacy expenditure outside the 40 historical reconstructions. No cumulative guarantee is claimed. Peak process memory includes imports and preprocessing, excludes database server memory, and is not training-only memory. The FedAvg parameter payload estimate is 4.150772 MiB, excluding protocol overhead; it is not measured network traffic.

### 8.3 Exploratory statistical verification

The threshold analysis reported ROC-AUC retention of 96.074344% (95% criterion met), attack ROC-AUC of 0.505634 (0.55 criterion met), and training overhead of 141.303282% (30% criterion not met). The three two-sided Wilcoxon tests had raw p = 0.0625 and Holm-adjusted p = 0.1875. Nine direct paired comparisons had raw p = 0.0625 and Holm-adjusted p = 0.5625. None was significant at alpha = 0.05. The five-pair design has limited statistical power and a minimum attainable two-sided exact p-value of 0.0625; non-significance does not establish equivalence. These are research-specific criteria, not legal requirements.

### 8.4 Extended efficiency and scalability verification

| Verification activity | Recorded outcome |
|---|---|
| Representative computational efficiency profiling | 7/7 completed |
| FedAvg scalability configurations | 3/3 completed |
| Simulated client counts | 2, 5 and 10 |
| Peak process memory | Measured using psutil on Windows |
| Communication overhead | Estimated parameter payload only |
| Profiling script syntax | Passed |
| Profiling dry-run | 10/10 passed |
| Representative runtime tests | 2/2 passed |
| Original experimental results | Preserved |
| Full reusable profiling script execution | Unverified |

The supplementary results are exploratory and do not establish statistical significance or real-world distributed scalability. Additional DP-SGD profiling consumes privacy budget outside the historical accounting scope. No cumulative privacy guarantee is claimed.

Evidence: compliance/logs/efficiency_scalability_verification.md.

## 9. Preliminary Publication Verification

| Verification activity | Result |
|---|---|
| Membership inference JSON files | 35 available and numerically verified |
| Statistical summary JSON | Five expanded summaries available |
| Comparative analysis | Seven configurations compared; original and retraining results separated |
| Research figures | Eight PNG files generated at 300 DPI |
| Research tables | Nine original individual research tables and two supplementary CSV tables; 21 CSV/Markdown files including the earlier combined document |
| Supplementary and statistical outputs | Two supplementary JSON files, two statistical analysis JSON files and tables 08–09; disclosure review pending |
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
- Extend verified local TLS controls and trusted certificate validation to every application connection; verify complete storage and backup protection; extend basic recovery testing to full integrity and operational recovery requirements.
- Operational retention enforcement and secure erasure; ordinary temporary artefact deletion has been demonstrated.
- Operational identity verification, correction and remaining data-subject rights; synthetic access testing is complete within its limited scope.
- Broader fairness and subgroup assessment beyond the two exploratory supplementary runs.
- Direct logging of optimiser/accounting steps in future runs (historical accounting reconstructed successfully).
- Assessment of applicable breach notification and DPO obligations.
- Lawful processing and sensitive-data assessment.
- Final disclosure and international transfer review.
- Institutional risk acceptance and governance approval.

## 11. Overall Verification Outcome

The Case Study completed all 35 original model training experiments and all 35 membership inference evaluations.

The experimental evidence satisfies PR1, PR3 and PR5 within their defined research scopes. PR1 rejected ten of ten predefined operations using SET ROLE in an administrator session; the analyst was able to read the approved 17-column view containing 23,977 records.

PR2 technical checks and supplementary validation-only predictor ablation passed. Institutional predictor necessity and approval remain outstanding, especially for disability-related information. PR4 accounting reconstruction passed for 40 historical runs and 1,200 epoch values with maximum absolute error 0.0. Supplementary direct optimizer-step logging passed for two representative E07 runs, covering 60 epoch records and 3,960 directly observed steps. Historical direct step records remain unavailable. PR6 remains partially verified. PR7 is documented and temporary recovery artefact disposal was verified; operational retention enforcement, secure erasure and institutional approval remain outstanding. The analyst view retains student-level demographic and behavioural data and is not anonymous.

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
| `results/tables_35_runs/` | Nine individual research tables; earlier combined document retains seven |
| `results/privacy_accounting_verification_40_runs.json` | Expanded PR4 reconstruction evidence |
| `src/verify_privacy_accounting.py` | Retrospective accounting verification script |
| Phase9_01a and Phase9_01b screenshots | E07 and cross-experiment accounting reconstruction |
| Phase9_02a and Phase9_02b screenshots | Shared preprocessing and SQL integrity checks |
| Phase9_03a through Phase9_03g screenshots | Baseline permissions, role/view configuration and positive/negative access tests |
| Phase9_04a screenshot | Data folder ACL and Git exclusion evidence |
| `compliance/DPIA.md` | Privacy impact and residual risk assessment |
| `compliance/ROPA.md` | Processing activities and retention arrangements |
| `compliance/privacy_release_review.md` | Preliminary disclosure verification |

Additional evidence (paths relative to repository root):

| Evidence | Purpose |
|---|---|
| `tests/test_privacy_controls.py` | Privacy control unit tests |
| `compliance/logs/privacy_control_tests.xml` | Sanitised nine-test report (hostname removed) |
| `compliance/tests/verify_data_subject_access.sql` | Synthetic access demonstration |
| `compliance/logs/data_subject_access_verification.txt` | Five access scenarios and rollback evidence |
| `results/S01_efficiency_fairness.json`, `results/S02_efficiency_fairness.json` | Supplementary exploratory results |
| `results/hypothesis_analysis_35_runs.json`, `results/statistical_comparisons_35_runs.json` | Statistical evidence |
| `dataset_sha256.txt`, `requirements-case-study-pinned.txt` | Dataset manifest and pinned environment |
| `scripts/reproduce_case_study.ps1` | Reproduction workflow; VerifyOnly passed; all stages completed with corrective intervention and manual resumption on 17 December 2026; the subsequent integrated 15-stage reproduction passed with 143 evidence files independently verified |

TLS, storage, recovery and clean-environment terminal evidence should be retained locally or in the report after redaction. All newly generated candidate release files remain subject to disclosure review.

## 13. References

1. Malaysian Personal Data Protection Act 2010 (Act 709). https://www.pdp.gov.my/en/akta/pdp-act-2010-en/
2. Personal Data Protection (Amendment) Act 2024. https://www.pdp.gov.my/en/akta/personal-data-protection-amendment-act-2024/
3. General Data Protection Regulation (EU) 2016/679. https://eur-lex.europa.eu/eli/reg/2016/679/oj
4. National Institute of Standards and Technology (2025). Guidelines for Evaluating Differential Privacy Guarantees. NIST SP 800-226. https://doi.org/10.6028/NIST.SP.800-226
5. MAC5043 Assignment 2, Section 6.0 and Appendix 3.

## Supplementary Low-FPR Verification

| Verification item | Result |
|---|---|
| Supplementary MIA implementation | Completed |
| Synthetic low-FPR verification | Passed |
| Dry-run configuration verification | 35/35 passed |
| Representative functional test | Passed |
| Supplementary empirical evaluations | 35/35 passed |
| Configuration group verification | 7/7 passed |
| Five-seed consistency | Passed |
| Individual DP-SGD budget checks | 20/20 passed |
| Original repository file preservation | Passed |
| Aggregate summary generation | Passed |
| Comparative table generation | Passed |
| Comparative figure generation | Passed |

Evidence: compliance/logs/phase4_verification.md and results/mia_low_fpr_summary.json.

Limitations: empirical low-FPR operating points, no independent threshold calibration, limited resolution at 0.1% FPR, stochastic DP-SGD retraining, no cumulative privacy guarantee and no formal DP guarantee for released attack statistics. The original PR5 acceptance criterion remains unchanged.

## Supplementary Phase 6 Storage and TLS Evidence

Verification date: 20 December 2026.

Partially verified; BitLocker 100% used-space encryption with protection on; 14 dataset CSV and 49 supplementary JSON file permissions inspected; supplementary ownership verified; PostgreSQL directory permissions and service identity inspected. Complete recursive storage coverage, backup protection, strict least privilege and broader disclosure review remain outstanding.

On 20 December 2026, mandatory TLS enforcement and trusted server certificate verification passed for the local PostgreSQL TCP environment. TLS 1.3 with TLS_AES_256_GCM_SHA384 was verified using sslmode=verify-full and an explicitly trusted local self-signed certificate. Unencrypted IPv4 and IPv6 connections were rejected. Python connectivity and both research databases were verified. Existing experimental scripts retain sslmode=require; application-wide hostname verification and production certificate management remain outside the verified scope.

Updated storage and TLS verification evidence: compliance/logs/storage_tls_verification.md.

The targeted repository filename checks do not constitute an exhaustive historical content or credential disclosure audit.

No full operational legal compliance, cumulative privacy guarantee or production readiness is claimed.

## Supplementary PR2 and PR4 Technical Verification

### PR2: Supplementary Data Minimisation Evaluation

A validation-only Random Forest ablation study was completed
using three predictor configurations and five model seeds
per configuration (15 supplementary training runs).

| Predictor configuration | Predictors | Mean validation ROC-AUC | Sample SD | Utility retention |
|---|---:|---:|---:|---:|
| Original features | 16 | 0.775581 | 0.000844 | 100.00% |
| Without disability | 15 | 0.775299 | 0.001618 | 99.96% |
| Without demographic features | 10 | 0.745916 | 0.000958 | 96.18% |

Removing disability produced only a small descriptive
difference in validation ROC-AUC under the tested
Random Forest configuration.

These findings support further consideration of a reduced
predictor set, particularly exclusion of disability-related
information. They do not establish statistical equivalence,
necessity of retained predictors, fairness, lawful processing
or institutional approval.

The study used a fixed dataset partition and did not evaluate
the reserved test set. Its predictive findings are exploratory
and have not been established across all model families.

Original experimental configurations and results were preserved.

Evidence:
[Data minimisation verification](logs/data_minimisation_verification.md).

### PR4: Supplementary Direct Privacy Accounting Verification

Direct optimizer-step logging was implemented in
`src/train_dp_sgd.py` and `src/evaluate_mia_dp_sgd.py`
without replacing the original Opacus privacy accountant.

Two representative E07 executions at target epsilon = 1
were completed in an isolated private workspace.

| Verification | Result |
|---|---|
| Representative experiments | 2/2 passed |
| Directly recorded epoch entries | 60/60 passed |
| Observed steps per epoch | 66 |
| Observed steps per run | 1980 |
| Total observed optimizer steps | 3960 |
| Total observed RDP accountant steps | 3960 |
| Step-count discrepancies | 0 |
| Achieved epsilon per run | 0.9929081691799877 |
| Delta | 0.000001 |
| Target privacy budget checks | 2/2 passed |
| Independent result hash verification | 2/2 passed |

The previous 40 historical accounting reconstructions and
1,200 epoch-level numerical verifications remain valid within
their original documented scope.

The historical step counts remain reconstructed rather than
directly recorded. The new evaluations provide additional
direct step evidence for the two tested configurations.

The supplementary DP-SGD executions introduce additional
privacy expenditure. No cumulative differential privacy
guarantee across all experiments or releases is claimed.

The original experimental results were preserved.

The added logging may introduce measurement overhead in
future training-time measurements.

Detailed aggregate runtime evidence remains in restricted
local storage. Public disclosure remains subject to review.

Evidence:
[Direct privacy accounting verification](logs/direct_privacy_accounting_verification.md).

## PR6 Supplementary Verification Update - 21 December 2026

Restricted training authentication, 11 negative read tests, 10 modification privilege checks, three representative runs, trusted TLS, targeted reproduction integration and 336 selected storage ACL inspections passed with zero unresolved ACL exceptions. PR6 passed within the defined local technical verification scope. Comprehensive production security and institutional compliance remain outside the verified scope. The integrated 15-stage reproduction completed on 22 December 2026 with exit code 0 and independent verification of all 143 evidence files.

Evidence: compliance/logs/restricted_training_verification.md

## PR7 Supplementary Verification Update - 21 December 2026

Synthetic retention eligibility passed 7/7 scenarios, dry-run preservation passed 7/7 checks, controlled disposal passed 2/2 checks and protected file integrity passed 5/5 checks. Temporary synthetic workspace cleanup was verified. Existing research files and databases were not modified. PR7 passed within the defined supplementary synthetic technical scope. Institutional approval, operational retention enforcement, actual duplicate dataset disposal and secure erasure remain outstanding.

Evidence: compliance/logs/retention_disposal_verification.md

## Supplementary Database Verification Update

FR3 independent SQL retrieval verification passed 4/4 checks.
Representative NFR2 and NFR5 constraint and rollback tests passed.
NFR6 backup and recovery verification passed within the tested
data and schema scope. NFR7 recorded an import duration of
222.652 seconds and a query-suite duration of 1.270 seconds.

Evidence: compliance/logs/database_nonfunctional_verification.md.

The latest supplementary results supersede earlier incomplete
technical verification descriptions within their tested scopes.
Full operational and institutional compliance remains unestablished.
