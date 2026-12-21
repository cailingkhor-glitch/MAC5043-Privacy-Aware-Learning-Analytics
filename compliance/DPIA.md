# Data Protection Impact Assessment (DPIA)

Revision: 16 December 2026 — research-level assessment; institutional approval pending.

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
| Retention and disposal | ROPA schedules documented; temporary recovery database and backup deletion verified |
| Encryption in transit | PostgreSQL TLS 1.3 demonstrated using sslmode=require |
| Backup and recovery | Separate recovery database restored; record and unique-student counts verified |
| Privacy control testing | Nine unit and integration tests passed in original and fresh environments |
| Data-subject access | Five synthetic access scenarios passed using simulated roles and row-level security |
| Reproducibility | Seven dataset checksums matched; pinned environment and nine tests verified |
| Fairness evaluation | Two exploratory supplementary runs; gender and age-band F1 gaps recorded |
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

The data directory and individual dataset files listed restricted access for SYSTEM, Administrators and the local account. All 14 dataset CSV files and 49 supplementary JSON files were inspected without reported file-processing failures. Supplementary file ownership was verified. PostgreSQL root and selected storage subdirectories were inspected, and the NetworkService service identity was confirmed. The local account retains full control on the inspected database storage subdirectories. BitLocker 2.0, XTS-AES 128, 100% used-space encryption with protection on. PostgreSQL storage is located on the protected C drive. Current and targeted historical repository filename checks found no selected raw dataset, trained model or backup artifacts. On 20 December 2026, mandatory TLS enforcement and trusted server certificate verification passed for the local PostgreSQL TCP environment. TLS 1.3 with TLS_AES_256_GCM_SHA384 was verified using sslmode=verify-full and an explicitly trusted local self-signed certificate. Unencrypted IPv4 and IPv6 connections were rejected. Python connectivity and both research databases were verified. Existing experimental scripts retain sslmode=require; application-wide hostname verification and production certificate management remain outside the verified scope. PR6 remains partially verified. Complete recursive permissions, backup protection, least privilege and broader disclosure coverage remain outstanding. Updated storage and TLS verification evidence: compliance/logs/storage_tls_verification.md.

The ROPA documents processing purposes, proposed retention periods and controlled disposal arrangements. A custom-format backup was successfully restored into a separate database with 23,977 records and 23,977 unique students. The recovery database and temporary backup were then deleted; the original modelling count remained 23,977. This verifies basic recovery and ordinary disposal, not full record-level recovery integrity or secure erasure. PR7 is documented with a limited disposal demonstration; operational retention enforcement and institutional approval remain pending. The isolated reproduction workspace contains duplicate student-level data and its disposal has not been verified.

### 5.5 Additional technical verification

| Control | Result and limitation |
|---|---|
| Privacy tests | 9/9 passed in original and isolated environments; seven warnings, including disabled secure randomness and RDP order range |
| Data-subject access | 5/5 synthetic scenarios passed; row-level security and cross-student access rejection demonstrated; objects rolled back and original count preserved; independent authentication, correction and other rights remain unverified |
| Clean environment | Seven SHA-256 checksums matched, 96 pinned packages installed, pip check passed and nine tests passed; database-to-results reproduction completed with corrective intervention and manual resumption; the subsequent integrated 15-stage reproduction passed with 143 evidence files independently verified |

### 5.6 Exploratory fairness and efficiency evidence

| Metric | S01 matched neural network | S02 DP-SGD (epsilon = 1) |
|---|---:|---:|
| Training time (s) | 7.463460 | 17.687305 |
| Peak process working set (MiB) | 475.746094 | 487.171875 |
| Gender F1 gap | 0.060724 | 0.157010 |
| Age-band F1 gap | 0.045944 | 0.188022 |

Both supplementary runs used model seed 42 and the fixed dataset split. S02 showed larger observed subgroup disparities. One run per model does not establish general fairness effects or discrimination. Small subgroups were suppressed using a minimum size of 30; suppression does not eliminate inferential disclosure risks. Peak memory includes imports and preprocessing and excludes database server memory. FedAvg parameter traffic was estimated at 4.150772 MiB, not measured.

The original five-seed threshold analysis reported 96.074344% ROC-AUC retention and 0.505634 attack ROC-AUC, meeting the respective descriptive criteria of 95% and 0.55. Training overhead of 141.303282% did not meet the 30% criterion. Three threshold tests and nine direct paired comparisons were not statistically significant at alpha = 0.05 after Holm correction. Limited power and a fixed dataset split restrict inference; non-significance does not establish equivalence.

### 5.7 Extended computational efficiency and scalability evidence

Seven representative computational efficiency runs and three FedAvg scalability runs were completed on 17 December 2026. DP-SGD required 17.22-18.94 seconds of training and 480.89-482.79 MiB of peak process memory. FedAvg was evaluated with 2, 5 and 10 simulated clients, producing estimated communication volumes of 1.66, 4.15 and 8.30 MiB respectively.

These findings are exploratory and do not establish statistical significance or real-world distributed scalability. Additional DP-SGD profiling consumes privacy budget outside the historical accounting scope. No cumulative privacy guarantee is claimed. Broader fairness assessment and mitigation remain pending.

Evidence: compliance/logs/efficiency_scalability_verification.md and compliance/logs/efficiency_environment.md.

## 6. Privacy Risk Assessment

| Privacy risk | Initial risk | Mitigation and available evidence | Estimated residual risk |
|---|---|---|---|
| Unauthorised access | High | Restricted analyst view, role permissions, successful authorised read, 10/10 negative tests, inspected storage permissions and TLS encryption | Medium; independent authentication and strict least privilege remain outstanding; mandatory TLS and local trusted certificate verification passed; application-wide certificate validation remains outstanding |
| Re-identification | High | De-identified source data, identifier exclusion and minimised view | Medium; demographic linkage risk remains |
| Membership inference | High | DP-SGD accounting and completed empirical evaluation; Random Forest leakage observed | Medium for evaluated DP mechanisms; high for unrestricted Random Forest release |
| Federated model-update leakage | High | Local simulation and exclusion of individual client updates from proposed publication | High for deployment without additional safeguards |
| Algorithmic bias | High | Exploratory gender and age-band F1 evaluation found larger disparities for S02; human oversight proposed | High; broader fairness assessment and mitigation pending |
| Incorrect predictions | Medium | Predictive performance evaluation and proposed human review | Medium |
| Excessive retention | Medium | Documented retention procedures and verified temporary recovery artefact deletion | Medium; operational enforcement, duplicate workspace disposal and secure erasure pending |
| Aggregate information leakage | High | Preliminary information review, subgroup suppression and conditional publication | Medium pending final disclosure review, including differencing risks |
| Storage or backup exposure | High | Data directory ACL and Git exclusions reviewed; TLS and basic backup recovery demonstrated | Medium to high; storage encryption completion, file-level controls and full recovery integrity pending |

Additional risk considerations include synthetic access tests not establishing real request handling and the risk of inferring small subgroup counts from published totals. No residual risk rating has been lowered solely because a limited technical demonstration passed.

Residual ratings are provisional qualitative research assessments, not measured probabilities or institutional risk acceptance decisions. No unresolved risk is deemed accepted for production deployment.

## 7. Privacy Guarantee Boundaries

The DP-SGD accounting results apply to individual training mechanisms under the stated fixed training partition and student-level privacy assumptions. They do not establish an end-to-end guarantee for all data preparation, selection or publication activities. The individual epsilon values do not represent cumulative privacy expenditure across all runs. Composition must be considered where multiple outputs concerning the same protected data are released. Supplementary S02 achieved epsilon = 0.992908 at delta = 0.000001 and represents an additional training mechanism outside the 40 historical reconstructions. No cumulative release guarantee is claimed.

Membership inference statistics, predictive metrics and subgroup statistics calculated directly from student records are not established as formally differentially private releases. Upstream selection and label-stratified splitting are outside the fixed-partition accounting guarantee. FedAvg is a local simulation without formal differential privacy or secure aggregation; the attack targets the final global model, not intermediate updates or client models. Cryptographically secure randomness remains disabled during DP-SGD experimentation.

Additional privacy, security and governance measures are required before production deployment.

## 8. Publication and Disclosure Review

The preliminary privacy release review covered 21 membership inference JSON files, one aggregate statistical summary and six Python implementation scripts. This historical review does not establish disclosure safety for the expanded study. The current candidate release scope includes 70 individual experimental result files, five expanded statistical summaries, two comparative result files, eight PNG figures and nine individual research tables (19 CSV/Markdown files including the earlier seven-table combined document), 35 experiment configurations, updated source scripts, PR4 accounting evidence and revised documentation. The candidate scope also includes supplementary results S01 and S02, two statistical analysis JSON files, new scripts and sanitised test evidence, dataset checksums and pinned dependencies. Targeted current-file and historical keyword checks and visual and reported metadata inspection of all eight figures were completed; final candidate-file, staged-file and broader repository history review remain pending. Historical author email disclosure requires a decision. Subgroup outputs must be reviewed jointly with other totals for differencing risks.

Raw student records, individual predictions, membership scores, database credentials, local database files and backups, private keys, isolated reproduction workspaces, trained model weights and individual client updates are excluded from the proposed public release. Source code and aggregate results may be considered for publication only following licensing, institutional and residual disclosure risk assessment. Preliminary keyword scans are not an exhaustive security audit. Detailed release decisions are documented in `privacy_release_review.md`.

## 9. Review and Approval

The experimental findings support the feasibility of the proposed privacy engineering measures but do not establish full compliance with the Malaysian PDPA or GDPR. Before real-world deployment, the institution must establish applicable lawful processing conditions, justify sensitive predictors, complete security and fairness assessments beyond the limited demonstrations, provide applicable student rights procedures including correction, verify operational retention and secure disposal and obtain governance approval.

Unresolved high risks must be escalated before deployment. Regulatory consultation should be considered where legally applicable. The DPIA must be reviewed following significant changes to processing purposes, data categories, risks or deployment environment.

## 10. Verification Status

| Requirement | Status |
|---|---|
| PR1 — Database access control | Passed within simulated role-testing scope |
| PR2 — Data minimisation | Technical checks and supplementary predictor ablation passed; institutional necessity and approval remain outstanding |
| PR3 — Privacy budget | Passed within stated assumptions |
| PR4 — Privacy accounting | 40/40 historical reconstructions verified; 1,200 epoch values reproduced with zero numerical error; supplementary direct step logging verified for 2/2 representative runs; historical direct step records remain unavailable |
| PR5 — Membership inference | Passed within defined experimental scope; 35 evaluations completed and all five epsilon = 1 runs met the acceptance threshold |
| PR6 — Restricted storage | Partially verified; BitLocker 100% used-space encryption with protection on; 14 dataset CSV and 49 supplementary JSON file permissions inspected; supplementary ownership verified; PostgreSQL directory permissions and service identity inspected. Complete recursive storage coverage, backup protection, strict least privilege and broader disclosure review remain outstanding. |
| PR7 — Retention and disposal | Documented; temporary recovery artefact deletion verified; operational enforcement, secure erasure and approval pending |
| Privacy control tests | 9/9 passed |
| Data-subject access | 5/5 synthetic scenarios passed; operational rights procedures pending |
| TLS and recovery | TLS 1.3 and basic restoration demonstrated; full security verification pending |
| Fairness | Exploratory subgroup evaluation completed; high residual risk retained |
| Reproducibility | VerifyOnly passed; full workflow unverified |
| Preliminary publication review | Targeted screening and eight figure inspections completed; final candidate review pending |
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

Additional evidence (repository-relative paths):

- `tests/test_privacy_controls.py`
- `compliance/logs/privacy_control_tests.xml` (hostname removed)
- `compliance/tests/verify_data_subject_access.sql`
- `compliance/logs/data_subject_access_verification.txt`
- `results/S01_efficiency_fairness.json`
- `results/S02_efficiency_fairness.json`
- `src/evaluate_efficiency_fairness.py`
- `results/hypothesis_analysis_35_runs.json`
- `results/statistical_comparisons_35_runs.json`
- `results/tables_35_runs/08_hypothesis_outcomes.md`
- `results/tables_35_runs/09_statistical_comparisons.md`
- `dataset_sha256.txt`
- `requirements-case-study-pinned.txt`
- `scripts/reproduce_case_study.ps1`

TLS, storage, recovery and clean-environment evidence should be retained locally or in the report after redaction; saved screenshot locations have not been independently confirmed.

Supporting local evidence screenshots: Phase9_02a_Data_Minimisation_Verification.png; Phase9_02b_SQL_Data_Minimisation_and_Integrity.png; Phase9_03f_Authorised_Analyst_Access.png; Phase9_03g_Unauthorised_Access_Verification.png; Phase9_04a_Restricted_Data_Storage.png (proposed evidence filenames; actual saved locations to be confirmed by researcher).

## Supplementary Low-FPR Privacy Risk Assessment

On 19 December 2026, 35 supplementary membership inference evaluations were completed across seven configurations and five model seeds. Random Forest showed higher mean attack effectiveness at the 1% FPR limit than the other evaluated configurations. DP-SGD and FedAvg remained close to the nominal random ROC diagonal at that limit. These findings support the existing empirical privacy-risk assessment but do not establish immunity against alternative attacks.

The 0.1% FPR evaluation has limited statistical resolution and the supplementary thresholds were not independently calibrated. FedAvg remains a local simulation without formal DP or secure aggregation. The supplementary DP-SGD retraining introduces additional privacy expenditure outside the earlier 40-run reconstruction. Per-run budget verification does not establish cumulative privacy or formal privacy of released attack statistics.

Evidence: compliance/logs/phase4_verification.md and results/mia_low_fpr_summary.json. Existing residual-risk assessments and institutional approval requirements remain applicable.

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
