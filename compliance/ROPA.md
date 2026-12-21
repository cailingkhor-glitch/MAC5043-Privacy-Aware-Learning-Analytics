# Record of Processing Activities (ROPA)

Revision: 16 December 2026 — research-level record; institutional approval pending.

## 1. Scope

This record supports the Privacy-Aware Learning Analytics Data Management Framework developed for the MAC5043 Case Study. The compliance assessment considers a hypothetical Malaysian private higher education institution processing real student information. The research prototype uses the de-identified Open University Learning Analytics Dataset (OULAD) to evaluate academic risk prediction, differential privacy, federated learning and membership inference risks.

This document distinguishes completed experimental activities from proposed institutional arrangements. It does not constitute institutional approval.

## 2. Processing Responsibilities

| Component | Proposed arrangement or experimental status |
|---|---|
| Data subjects | University students |
| Data controller | Hypothetical Malaysian private higher education institution |
| Data processor | External service provider, if appointed |
| Research processing | Researcher operating the local experimental environment |
| Processing location | Local PostgreSQL database and Python environment; FedAvg is simulated locally |
| Data Protection Officer | To be established according to applicable institutional and legal requirements |
| International transfers | No transfer of identifiable student records is planned; external hosting and disclosure require review |
| Implemented security measures | Restricted database roles and analyst view, identifier exclusion, runtime credential handling and Git exclusion rules |
| Additional security measures | TLS 1.3, host used-space encryption, selected storage permission checks and basic backup recovery demonstrated; mandatory TLS enforcement and local trusted certificate verification passed; application-wide certificate validation, complete storage coverage and strict least privilege outstanding |
| Data disposal | Proposed controlled deletion of expired records, derived datasets and backups; temporary recovery artefact deletion demonstrated |

Controller contact details, processor arrangements, recipient authorisation and applicable Data Protection Officer responsibilities must be established before real-world deployment. The restricted roles were tested within an administrative session; independent user authentication and migration of the existing training scripts to least-privilege access have not been demonstrated.

## 3. Processing Purposes

- Early identification of academically at-risk students.
- Evaluation of predictive model performance.
- Assessment of differential privacy mechanisms.
- Evaluation of simulated federated learning.
- Empirical assessment of membership inference risks.
- Analysis of privacy–utility trade-offs.
- Research reporting and reproducibility.
- Verification of privacy engineering controls.
- Exploratory subgroup performance and computational efficiency assessment.
- Dataset integrity and isolated environment reproducibility verification.

Student predictions are intended to support academic intervention and human decision-making rather than automatically determine consequential student outcomes.

## 4. Data Categories

| Data category | Processing purpose |
|---|---|
| Student identifiers | Internal record linkage and integrity verification |
| Student demographics | Feature preparation and academic risk prediction |
| Registration records | Enrolment and withdrawal analysis |
| Assessment records | Educational outcome analysis; not included in the selected Day-60 predictors |
| VLE interaction records | Student engagement analysis |
| Processed Day-60 features | Model training and evaluation |
| Student risk labels | Supervised model training and performance evaluation |
| Model prediction probabilities | Predictive performance and membership inference evaluation |
| Individual prediction losses | Local membership inference calculations |
| Privacy accounting parameters | Differential privacy verification |
| Aggregate experimental results | Research analysis and reporting |
| Gender and age-band subgroup statistics | Exploratory fairness evaluation; conditional disclosure only |
| Synthetic access demonstration records | Test row-level access restrictions without real student records |
| Dataset checksums and dependency versions | Reproducibility and integrity verification |

Student identifiers and original academic outcomes are excluded from model predictors and the restricted analyst view. The binary at_risk label is retained in the view for supervised evaluation. Individual prediction probabilities and membership inference losses are processed locally and are not intended for publication.

Disability-related information and other potentially sensitive predictors require separate necessity, ethical and lawful processing assessment before institutional deployment. Identifier exclusion does not establish anonymity.

## 5. Implemented Processing Activities

| Activity | Case study implementation |
|---|---|
| Dataset preparation | PostgreSQL and Python-based processing |
| Observation window | Day 0–60 for VLE activity |
| Selected modelling records | 23,977 unique students |
| Training records | 16,783 |
| Validation records | 3,597 |
| Testing records | 3,597 |
| Model predictors | 16 original predictors; 136 encoded neural network features |
| Dataset integrity | Zero duplicate students, missing or invalid labels, overlapping split records and observed SQL consistency violations; five relational integrity checks returned zero invalid records |
| Original model training experiments | 35 |
| Membership inference evaluations | 35 controlled retraining runs |
| Individual experimental result files | 70 |
| Model configurations | Seven |
| Differential privacy configurations | Epsilon targets of 1, 3, 5 and 10; delta = 0.000001 |
| Accounting reconstruction | 40/40 DP-SGD result files (20 original and 20 controlled retraining) and 1,200 epoch accounting values reproduced; maximum absolute error 0.0 at tolerance 1e-8; 1,980 reconstructed steps per run |
| Federated learning | Five simulated clients and ten communication rounds |
| Membership evaluation | Loss-based membership inference |
| Attack records per evaluation | 7,194 |
| Statistical analysis | Mean and sample standard deviation across five model seeds (42, 43, 44, 45 and 46); three exploratory threshold tests and nine direct paired Wilcoxon comparisons with Holm correction |
| Comparative analysis | Seven configurations; original and controlled retraining metrics kept separate |
| Research outputs | Eight PNG figures and nine individual research tables, with 19 CSV/Markdown files including the earlier seven-table combined document |
| Restricted analyst view | 23,977 records; 16 predictors and one binary label; no student identifier or original outcome columns |
| Database permission tests | Authorised read succeeded; 10/10 predefined unauthorised operations rejected |
| Supplementary evaluations | S01 and S02, seed 42; training time, peak process working set and gender/age-band F1 gaps; separate from original experiments |
| Privacy control tests | 9/9 passed in original and fresh environments |
| Synthetic access verification | 5/5 scenarios passed; simulated roles and row-level security; demonstration rolled back |
| Reproducibility | Seven SHA-256 checksums matched; 96 pinned packages installed; pip check and nine tests passed; full workflow not run |

All 35 original training experiments and 35 membership inference evaluations have been completed, with five repetitions per configuration. Accounting reconstruction using Opacus 1.6.0 used saved parameters and epoch histories, with 66 reconstructed steps per epoch and 30 epochs per run, not direct historical step logs. No additional model training was performed for that reconstruction.

## 6. Retention and Disposal

| Data category | Authorised recipient (proposed) | Proposed retention |
|---|---|---|
| Student demographics | Researcher | Until research completion |
| Registration records | Researcher | Until research completion |
| Assessment records | Researcher | Until research completion |
| VLE interaction records | Researcher | Until research completion |
| Student identifiers | Authorised researcher | Only while required for record linkage and verification |
| Processed Day-60 features | Researcher | 30 days after final evaluation |
| Trained models, where retained | Researcher | Up to 12 months, subject to privacy review |
| Individual prediction probabilities | Researcher | During local evaluation only |
| Individual membership scores and losses | Researcher | During local evaluation only |
| Audit and experiment logs | Researcher and administrator | 12 months |
| Aggregate experimental results | Researcher and supervisor | According to institutional research policy |
| Temporary recovery databases and backups | Authorised researcher and administrator | Only for the recovery demonstration; deletion verified |
| Isolated reproduction workspace containing duplicate dataset files | Authorised researcher | Only as necessary for reproducibility and approved research retention; disposal pending |

The retention periods remain proposed and require institutional approval. They are research policy choices, not statutory durations. The recipient designations do not independently grant database or file access; the analyst role is limited to the restricted modelling view.

Expired records, derived datasets, model artefacts and associated backups must be handled through controlled disposal procedures. The proposed procedure is to identify expired artefacts, confirm applicable retention obligations and approval, remove authorised copies and address backups according to their retention schedule, then document and verify disposal. On 16 December 2026, a custom-format backup was restored into a separate database containing 23,977 records and 23,977 unique students. The recovery database and temporary backup file were subsequently deleted; the original modelling count remained 23,977. This demonstrates ordinary temporary artefact disposal, not secure erasure, full record-level recovery integrity or institutional retention enforcement. The isolated reproduction workspace contains duplicate student-level data and its disposal has not been verified. Data must not be deleted prematurely while assessment and legitimate research retention requirements remain outstanding.

## 7. Technical and Organisational Security Measures

| Security measure | Implementation or verification status |
|---|---|
| Student identifier exclusion | Implemented in model preparation and restricted analyst view |
| Dataset integrity checks | SQL runtime and Python preprocessing checks passed within scope |
| Runtime credential handling | Environment variables and hidden runtime password entry; no hardcoded credentials detected in reviewed keyword matches |
| Differential privacy accounting | Per-run target budgets met; 40 historical accounting reconstructions and 1,200 epoch values verified with maximum absolute error 0.0; supplementary direct step logging verified for two representative runs; historical direct step records unavailable |
| Membership inference evaluation | All 35 evaluations completed; all five designated epsilon = 1 runs met the research-specific attack ROC-AUC threshold of 0.55 or below |
| Federated learning | Local simulation; no formal DP or secure aggregation |
| Database access restrictions (PR1) | Restricted roles and analyst view implemented; authorised read of 23,977 records; 10/10 unauthorised operations rejected (100%) using simulated roles |
| Local data directory permissions (PR6) | Partially verified; BitLocker 100% used-space encryption with protection on; 14 dataset CSV and 49 supplementary JSON file permissions inspected; supplementary ownership verified; PostgreSQL directory permissions and service identity inspected. Complete recursive storage coverage, backup protection, strict least privilege and broader disclosure review remain outstanding. |
| Git ignore rules | Dataset, credential and model exclusions configured; only data/README.md tracked under data/ at inspection; current tracked-file ignore-rule check returned no matches; historical commits not exhaustively audited |
| Preliminary disclosure review | Completed for original Phase 7 scope; expanded outputs, source code and documentation require final disclosure review |
| Encryption in transit | On 20 December 2026, mandatory TLS enforcement and trusted server certificate verification passed for the local PostgreSQL TCP environment. TLS 1.3 with TLS_AES_256_GCM_SHA384 was verified using sslmode=verify-full and an explicitly trusted local self-signed certificate. Unencrypted IPv4 and IPv6 connections were rejected. Python connectivity and both research databases were verified. Existing experimental scripts retain sslmode=require; application-wide hostname verification and production certificate management remain outside the verified scope. |
| Storage encryption | BitLocker 2.0, XTS-AES 128, 100% used-space encryption with protection on; PostgreSQL storage on the protected C drive; complete backup and unused-space coverage not established |
| Backup recovery | Separate database restored; 23,977 records and 23,977 unique students recovered; full content integrity and operational recovery objectives unverified |
| Privacy control tests | 9/9 passed; seven warnings, including disabled secure randomness and RDP order range |
| Data-subject access | 5/5 synthetic scenarios passed; independent authentication, correction and other rights unverified |
| Retention and secure disposal (PR7) | Documented; temporary recovery artefact deletion verified; operational enforcement and secure erasure pending |
| Institutional governance approval | Pending |

The implemented experimental measures do not establish complete operational or legal compliance. Secure randomness was disabled during DP-SGD experimentation. Accounting applies per training mechanism under stated student-level and fixed-partition assumptions, not cumulatively to all experimental releases. S02 achieved epsilon = 0.992908 at delta = 0.000001 and adds a mechanism outside the 40 historical reconstructions. Upstream selection and label-stratified splitting are outside the fixed-partition accounting guarantee.

## 8. Data Disclosure and Publication

The proposed research release excludes raw student-level datasets, student identifiers, individual prediction probabilities, individual membership scores and losses, database credentials, local database files and backups, private keys, isolated reproduction workspaces, trained model weights and individual federated client updates.

Source code, experimental configurations and aggregate results may be considered for release following appropriate disclosure review. The expanded study produced comparative JSON and CSV outputs, eight research figures and nine individual research tables (19 CSV/Markdown files including the earlier seven-table combined document). The candidate release scope also includes 70 individual experimental result files, five expanded statistical summaries, 35 configurations, updated source scripts, PR4 accounting evidence and revised documentation. These outputs are candidates for review, not approved public releases. Targeted current-file and historical keyword screening and visual and reported metadata inspection of all eight figures were completed. Candidate scope also includes supplementary S01/S02 results, statistical analysis files, sanitised test evidence, checksum manifest, pinned dependencies and the reproduction script. Final candidate-file, staged-file and broader history review remain pending; historical author email disclosure requires a decision.

Aggregate membership inference, predictive and subgroup statistics are not established as formally differentially private. S01 and S02 showed gender F1 gaps of 0.060724 and 0.157010 and age-band gaps of 0.045944 and 0.188022 respectively. These single-run comparisons are exploratory. Minimum subgroup size 30 was used; suppression alone does not prevent disclosure through differencing with other totals. Review jointly and redact or withhold where needed. Publication remains conditional on applicable dataset licensing, institutional requirements and residual disclosure risk assessment. Any use of external repositories or international hosting services must be assessed against applicable disclosure and transfer requirements before release.

Further details are documented in `privacy_release_review.md`.

## 9. Lawful Processing and Governance

Applicable lawful processing conditions must be established before real-world deployment. Sensitive personal data, including disability-related information where applicable, requires separate necessity and legal assessment.

GDPR is used as a comparative compliance framework, subject to its territorial applicability. Institutional requirements concerning transparency, student rights, data security, retention, human oversight and breach response must be assessed before production deployment. Five synthetic access scenarios demonstrated technical access restrictions, not real request handling or full rights compliance. Controller and DPO contact details, approved recipient categories, transfer safeguards where applicable, and formal retention approval remain to be established. The proposed ROPA must be reviewed whenever processing purposes, data categories, recipients, retention or deployment arrangements change.

## 10. Verification Status

| Verification activity | Status |
|---|---|
| Dataset preparation and model training | Completed |
| PR1 — Database access control | Passed within simulated role-testing scope; 10/10 rejected |
| PR2 — Data minimisation | Technical checks and supplementary predictor ablation passed; institutional necessity and approval remain outstanding |
| PR3 — Differential privacy budget | Passed within experimental scope; designated achieved epsilon = 0.992908 |
| PR4 — Privacy accounting | 40/40 historical reconstructions verified; 1,200 epoch values reproduced with zero numerical error; supplementary direct step logging verified for 2/2 representative runs; historical direct step records remain unavailable |
| PR5 — Membership inference | Passed within defined attack and threshold scope; 35 evaluations completed and all five epsilon = 1 runs met the acceptance threshold |
| PR6 — Restricted storage | Partially verified |
| PR7 — Retention and disposal | Documented; limited temporary disposal demonstration passed; operational enforcement, secure erasure and approval pending |
| Comparative analysis, research figures and tables | Completed |
| Preliminary privacy release review | Targeted screening and eight figure inspections completed; final candidate review pending |
| Privacy control tests | 9/9 passed |
| Data-subject access | 5/5 synthetic scenarios passed; operational rights procedures pending |
| TLS and backup recovery | Demonstrated within test scope; full security verification pending |
| Fairness and efficiency | Two exploratory fairness and efficiency runs, seven representative efficiency profiling runs and three FedAvg scalability runs completed; broader fairness assessment and operational scalability validation remain pending |
| Reproducibility | VerifyOnly passed; database-to-results reproduction completed with corrective intervention and manual resumption; the subsequent integrated 15-stage reproduction passed with 143 evidence files independently verified |
| Full organisational compliance assessment | Pending |
| Institutional approval | Not obtained |
| Production deployment approval | Not obtained |

This ROPA represents a research-level processing record. Proposed institutional responsibilities, retention periods and security measures remain subject to formal approval and implementation verification.

## 11. Regulatory References

1. GDPR, Article 30: Records of Processing Activities. https://eur-lex.europa.eu/eli/reg/2016/679/oj
2. Malaysian Personal Data Protection Act 2010, particularly Section 10: Retention Principle.
3. Personal Data Protection (Amendment) Act 2024.
4. MAC5043 Assignment 2, Section 6.1, Tables 6.1 and 6.2.
5. National Institute of Standards and Technology (2025). Guidelines for Evaluating Differential Privacy Guarantees. NIST SP 800-226. https://doi.org/10.6028/NIST.SP.800-226

## 12. Supporting Evidence

Paths are relative to the repository root.

- `results/random_forest_summary_5_runs.json`
- `results/neural_network_summary_5_runs.json`
- `results/dp_sgd_summary_20_runs.json`
- `results/fedavg_summary_5_runs.json`
- `results/mia_summary_35_runs.json`
- `results/privacy_accounting_verification_40_runs.json`
- `src/verify_privacy_accounting.py`
- `results/comparative_summary_35_runs.json`
- `results/comparative_results_35_runs.csv`
- `results/figures_35_runs/`
- `results/tables_35_runs/final_research_tables.md`
- `compliance/DPIA.md`
- `compliance/privacy_release_review.md`
- `compliance/verification_checklist.md`
- Phase 9 SQL access control, data minimisation, accounting reconstruction and local storage verification outputs retained as research evidence; screenshot locations are not assumed to be tracked in Git.

Additional evidence (repository-relative paths):

- `tests/test_privacy_controls.py`
- `compliance/logs/privacy_control_tests.xml`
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

TLS, storage, recovery and clean-environment evidence should be retained locally or in the report after redaction; saved screenshot locations remain unverified.

## Supplementary Low-FPR Processing Activity

Date: 19 December 2026.

Purpose: supplementary empirical assessment of membership inference risks at restrictive false-positive rates.

Processing: 35 controlled-retraining evaluations across seven configurations and five model seeds, using 3597 sampled members and 3597 non-members per evaluation.

Environment: isolated private workspace and the PostgreSQL reproduction database.

Outputs: aggregate attack ROC-AUC, TPR at 1% FPR and TPR at 0.1% FPR, grouped statistical summaries, tables and comparison figure.

Individual probabilities, losses and membership scores are processed locally by the attack module and are not exported by that module. Detailed supplementary experimental results remain in private storage. Existing retention, access-control and conditional disclosure requirements apply.

Additional DP-SGD runs are outside the original 40-run accounting reconstruction. No cumulative privacy guarantee is established.

Evidence: compliance/logs/phase4_verification.md.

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
