# Record of Processing Activities (ROPA)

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
| Additional security measures | File-level and database storage restrictions, encryption and backup recovery require further verification |
| Data disposal | Proposed controlled deletion of expired records, derived datasets and backups |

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
| Statistical analysis | Mean and sample standard deviation across five model seeds (42, 43, 44, 45 and 46) |
| Comparative analysis | Seven configurations; original and controlled retraining metrics kept separate |
| Research outputs | Eight PNG figures and seven comparative tables, with 15 table output files |
| Restricted analyst view | 23,977 records; 16 predictors and one binary label; no student identifier or original outcome columns |
| Database permission tests | Authorised read succeeded; 10/10 predefined unauthorised operations rejected |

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

The retention periods remain proposed and require institutional approval. They are research policy choices, not statutory durations. The recipient designations do not independently grant database or file access; the analyst role is limited to the restricted modelling view.

Expired records, derived datasets, model artefacts and associated backups must be handled through controlled disposal procedures. The proposed procedure is to identify expired artefacts, confirm applicable retention obligations and approval, remove authorised copies and address backups according to their retention schedule, then document and verify disposal. Actual disposal has not been demonstrated. Data must not be deleted prematurely while assessment and legitimate research retention requirements remain outstanding.

## 7. Technical and Organisational Security Measures

| Security measure | Implementation or verification status |
|---|---|
| Student identifier exclusion | Implemented in model preparation and restricted analyst view |
| Dataset integrity checks | SQL runtime and Python preprocessing checks passed within scope |
| Runtime credential handling | Environment variables and hidden runtime password entry; no hardcoded credentials detected in reviewed keyword matches |
| Differential privacy accounting | Per-run target budgets met; 40 accounting reconstructions and 1,200 epoch values verified with maximum absolute error 0.0; historical step logs absent |
| Membership inference evaluation | All 35 evaluations completed; all five designated epsilon = 1 runs met the research-specific attack ROC-AUC threshold of 0.55 or below |
| Federated learning | Local simulation; no formal DP or secure aggregation |
| Database access restrictions (PR1) | Restricted roles and analyst view implemented; authorised read of 23,977 records; 10/10 unauthorised operations rejected (100%) using simulated roles |
| Local data directory permissions (PR6) | Windows directory ACL reviewed; full control displayed for SYSTEM, Administrators and local user; individual files, model and database storage not fully verified |
| Git ignore rules | Dataset, credential and model exclusions configured; only data/README.md tracked under data/ at inspection; current tracked-file ignore-rule check returned no matches; historical commits not exhaustively audited |
| Preliminary disclosure review | Completed for original Phase 7 scope; expanded outputs, source code and documentation require final disclosure review |
| Encryption and backup recovery | Not verified |
| Retention and secure disposal (PR7) | Documented; operational verification pending |
| Institutional governance approval | Pending |

The implemented experimental measures do not establish complete operational or legal compliance. Secure randomness was disabled during DP-SGD experimentation. Accounting applies per training mechanism under stated assumptions, not cumulatively to all experimental releases.

## 8. Data Disclosure and Publication

The proposed research release excludes raw student-level datasets, student identifiers, individual prediction probabilities, individual membership scores and losses, database credentials, local database files, trained model weights and individual federated client updates.

Source code, experimental configurations and aggregate results may be considered for release following appropriate disclosure review. The expanded study produced comparative JSON and CSV outputs, eight research figures and seven comparative tables (15 table files). The candidate release scope also includes 70 individual experimental result files, five expanded statistical summaries, 35 configurations, updated source scripts, PR4 accounting evidence and revised documentation. These outputs are candidates for review, not approved public releases. Final file-level disclosure inspection, figure and metadata inspection, and repository history review remain pending.

Aggregate membership inference statistics are not themselves formally differentially private. Publication remains conditional on applicable dataset licensing, institutional requirements and residual disclosure risk assessment. Any use of external repositories or international hosting services must be assessed against applicable disclosure and transfer requirements before release.

Further details are documented in `privacy_release_review.md`.

## 9. Lawful Processing and Governance

Applicable lawful processing conditions must be established before real-world deployment. Sensitive personal data, including disability-related information where applicable, requires separate necessity and legal assessment.

GDPR is used as a comparative compliance framework, subject to its territorial applicability. Institutional requirements concerning transparency, student rights, data security, retention, human oversight and breach response must be assessed before production deployment. The proposed ROPA must be reviewed whenever processing purposes, data categories, recipients, retention or deployment arrangements change.

## 10. Verification Status

| Verification activity | Status |
|---|---|
| Dataset preparation and model training | Completed |
| PR1 — Database access control | Passed within simulated role-testing scope; 10/10 rejected |
| PR2 — Data minimisation | Technical checks passed; predictor necessity and approval pending |
| PR3 — Differential privacy budget | Passed within experimental scope; designated achieved epsilon = 0.992908 |
| PR4 — Privacy accounting | 40/40 reconstructions verified; 1,200 epoch values reproduced with zero numerical error; direct historical step logging absent |
| PR5 — Membership inference | Passed within defined attack and threshold scope; 35 evaluations completed and all five epsilon = 1 runs met the acceptance threshold |
| PR6 — Restricted storage | Partially verified |
| PR7 — Retention and disposal | Documented; operational verification and approval pending |
| Comparative analysis, research figures and tables | Completed |
| Preliminary privacy release review | Completed for original Phase 7 scope; expanded disclosure review pending |
| Full organisational compliance assessment | Pending |
| Institutional approval | Not obtained |
| Production deployment approval | Not obtained |

This ROPA represents a research-level processing record. Proposed institutional responsibilities, retention periods and security measures remain subject to formal approval and implementation verification.

## 11. Regulatory References

1. GDPR, Article 30: Records of Processing Activities. https://eur-lex.europa.eu/eli/reg/2016/679/oj
2. Malaysian Personal Data Protection Act 2010, particularly Section 10: Retention Principle.
3. Personal Data Protection (Amendment) Act 2024.
4. MAC5043 Assignment 2, Section 6.1, Tables 6.1 and 6.2.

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
