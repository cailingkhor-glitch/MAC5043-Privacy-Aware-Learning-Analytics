# Legal, Regulatory and Ethical Compliance

## Purpose

This directory supports the compliance assessment and verification of the Privacy-Aware Learning Analytics Data Management Framework developed for the MAC5043 Final Case Study.

The assessment considers a hypothetical Malaysian private higher education institution processing real student records. The experimental prototype uses the de-identified Open University Learning Analytics Dataset (OULAD).

## Regulatory Framework

- General Data Protection Regulation (GDPR), subject to its territorial applicability.
- Malaysian Personal Data Protection Act 2010 (Act 709).
- Personal Data Protection (Amendment) Act 2024.
- Applicable university data governance and research ethics policies.
- NIST SP 800-226: Guidelines for Evaluating Differential Privacy Guarantees (2025).

## Compliance Documentation

| File | Purpose |
|---|---|
| [ROPA.md](ROPA.md) | Record of Processing Activities |
| [DPIA.md](DPIA.md) | Data Protection Impact Assessment |
| [verification_checklist.md](verification_checklist.md) | Compliance requirements, acceptance criteria and verification evidence |
| [privacy_release_review.md](privacy_release_review.md) | Disclosure risk assessment and conditional release decisions |
| tests/ | Technical compliance verification scripts |
| logs/ | Sanitised verification results and historical supporting evidence |
| ../tests/ | Privacy control unit and integration tests |

## Implementation Status

The original compliance assessment and verification plan are documented in Section 6.0 and Appendix 3 of the Assignment 2 report.

The final case study extends the original plan through completed experimental implementation and technical verification. The following status reflects evidence available on 16 December 2026.

### Completed Experimental Activities

- 35 original model training experiments and 35 membership inference evaluations using controlled retraining.
- Seven model configurations with five model seeds (42, 43, 44, 45 and 46); 70 individual experimental result files verified.
- Differential privacy experiments with epsilon targets of 1, 3, 5 and 10.
- Retrospective RDP accounting verification of 40 DP-SGD result files and 1,200 epoch-level epsilon values, with maximum absolute error of 0.0 at tolerance 1e-8.
- Simulated federated learning using five clients and ten communication rounds.
- Five expanded statistical summaries, eight research figures and nine individual research tables (19 CSV/Markdown files including the earlier seven-table combined document).
- Three exploratory threshold tests and nine direct paired comparisons using two-sided Wilcoxon signed-rank tests and Holm correction. No comparison was significant at alpha = 0.05; five pairs provide limited power and non-significance does not establish equivalence.
- Two separate supplementary efficiency and subgroup performance runs (S01 and S02), including training time, peak process working set and gender/age-band F1 gaps. FedAvg parameter traffic was estimated, not measured.

### Additional Technical Verification

| Control | Recorded evidence | Scope and limitations |
|---|---|---|
| Privacy control tests | 9/9 passed in original and fresh environments | Seven warnings; not production certification |
| Data-subject access | 5/5 synthetic scenarios passed; row-level security demonstrated; objects rolled back | Simulated roles only; correction, other rights and operational identity verification pending |
| Encryption in transit | PostgreSQL TLS 1.3 with TLS_AES_256_GCM_SHA384 | Mandatory TLS enforced for local TCP connections; trusted certificate identity verified using sslmode=verify-full; application-wide verification remains outstanding |
| Storage encryption | BitLocker 2.0, XTS-AES 128, 100% used-space encryption with protection on | Complete storage coverage and backup protection remain unverified |
| Backup and recovery | Separate database restored with 23,977 records and 23,977 unique students | Basic recovery only; full content integrity and operational recovery objectives unverified |
| Temporary disposal | Recovery database and backup file removed; original modelling count preserved at 23,977 | Ordinary deletion, not secure erasure |
| Dataset integrity | All seven SHA-256 checksums matched the local manifest | Not independent authentication of dataset origin |
| Reproducibility | Fresh installation of 96 pinned packages, pip check and nine tests passed | VerifyOnly passed; full database-to-results workflow not run |

## Technical Privacy Acceptance Criteria

| ID | Requirement | Verification status |
|---|---|---|
| PR1 | Database access control | Passed within simulated role-testing scope; 10/10 unauthorised operations rejected |
| PR2 | Data minimisation | Technical checks and supplementary predictor ablation passed; institutional necessity and approval remain outstanding |
| PR3 | Privacy budget | Passed; designated achieved epsilon = 0.992908 at delta = 0.000001 |
| PR4 | Privacy accounting | 40/40 retrospective reconstructions passed; supplementary direct step logging verified for 2/2 representative runs; historical direct step records remain unavailable |
| PR5 | Membership inference | All 35 evaluations completed; all five epsilon = 1 experiments satisfied the research-specific attack ROC-AUC threshold of 0.55 or below |
| PR6 | Restricted storage | Partially verified; BitLocker 100% used-space encryption with protection on; 14 dataset CSV and 49 supplementary JSON file permissions inspected; supplementary ownership verified; PostgreSQL directory permissions and service identity inspected. Complete recursive storage coverage, backup protection, strict least privilege and broader disclosure review remain outstanding. |
| PR7 | Retention and disposal | Documented; temporary recovery artefact disposal demonstrated; operational enforcement, secure erasure and approval pending |

## Supporting Experimental Evidence

- `../results/random_forest_summary_5_runs.json`
- `../results/neural_network_summary_5_runs.json`
- `../results/dp_sgd_summary_20_runs.json`
- `../results/fedavg_summary_5_runs.json`
- `../results/mia_summary_35_runs.json`
- `../results/privacy_accounting_verification_40_runs.json`
- `../results/comparative_summary_35_runs.json`
- `../results/comparative_results_35_runs.csv`
- `../results/tables_35_runs/`
- `../results/figures_35_runs/`
- `../src/verify_privacy_accounting.py`

Additional evidence:

| Evidence | Purpose |
|---|---|
| `../results/hypothesis_analysis_35_runs.json` | Exploratory threshold analysis |
| `../results/statistical_comparisons_35_runs.json` | Nine direct paired comparisons |
| `../results/S01_efficiency_fairness.json`, `../results/S02_efficiency_fairness.json` | Supplementary efficiency and fairness results |
| `../src/evaluate_efficiency_fairness.py` | Supplementary evaluation implementation |
| `../tests/test_privacy_controls.py` | Privacy control tests |
| `logs/privacy_control_tests.xml` | Nine-test evidence with hostname removed |
| `tests/verify_data_subject_access.sql` | Synthetic access demonstration |
| `logs/data_subject_access_verification.txt` | Five access scenarios and rollback evidence |
| `../dataset_sha256.txt` | Seven dataset checksums |
| `../requirements-case-study-pinned.txt` | Pinned Windows Python environment |
| `../scripts/reproduce_case_study.ps1` | Reproduction workflow; VerifyOnly passed |

Historical setup verification evidence is retained in `logs/setup_verification.txt`. TLS, storage, recovery and clean-environment terminal or screenshot evidence should be retained locally or in the report after redaction. Candidate evidence remains subject to disclosure review.

## Outstanding Verification Activities

The following requirements remain outstanding or partially verified:

- Independent authentication and least-privilege integration into training scripts.
- Extend locally verified mandatory TLS and trusted certificate identity controls to all application connections; establish production certificate management and complete storage and backup protection before institutional deployment.
- File-level permissions and database storage security; full recovery integrity and operational recovery objectives.
- Operational retention enforcement, secure erasure and disposal of the isolated reproduction workspace containing duplicate dataset files.
- Operational data-subject identity verification, correction and other applicable rights.
- Broader fairness and subgroup performance assessment beyond the two exploratory runs, transparency and human oversight.
- Lawful processing and sensitive predictor necessity assessment; applicable breach notification, DPO and other governance obligations.
- Cumulative privacy accounting where applicable and continued direct optimiser-step logging in future runs. Representative runtime verification has passed for both DP-SGD entry points.
- Full database-to-results reproduction verification.
- Final candidate-file disclosure, staged-file and repository history review.
- Institutional governance and deployment approval.

## Privacy Guarantee Boundaries

DP-SGD privacy accounting applies to individual training mechanisms under the stated student-level and fixed training partition assumptions. It does not establish end-to-end privacy for upstream dataset selection or label-stratified splitting, nor a cumulative privacy guarantee for all experiments and releases.

Retrospective accounting reconstructs historical privacy expenditure but does not establish direct historical optimiser-step logging. S02 achieved epsilon = 0.992908 at delta = 0.000001 and is an additional privacy-consuming mechanism outside the 40 historical reconstructions.

Membership inference results, predictive metrics and subgroup statistics are not themselves established as formally differentially private releases. Small subgroup suppression (minimum size 30) does not eliminate disclosure or differencing risks. S02 showed larger gender and age-band F1 gaps than S01; one run per model does not establish general fairness effects or discrimination.

FedAvg is implemented as a local simulation without formal differential privacy or secure aggregation. Secure randomness was disabled during experimental DP-SGD training.

The implemented controls and experimental findings do not establish complete legal compliance, institutional approval or production readiness.

## Data Protection and Release Status

Raw student records, student identifiers, individual predictions, individual membership scores, passwords, private keys, trained model weights, individual federated client updates, database backups, isolated reproduction workspaces and sensitive verification outputs must not be committed to a public repository.

Source code, experimental configurations, aggregate results, research tables and figures remain subject to final disclosure review, applicable licensing requirements and institutional approval. Review supplementary subgroup outputs jointly with other totals for inferable small-group information, inspect new logs and metadata, and resolve historical author email disclosure before public release.

Public release remains conditional. Successful experimental verification does not independently authorise publication. Local version control is distinct from public publication.

## References

1. Malaysian Personal Data Protection Act 2010 (Act 709).
2. Personal Data Protection (Amendment) Act 2024.
3. General Data Protection Regulation (EU) 2016/679.
4. National Institute of Standards and Technology (2025). Guidelines for Evaluating Differential Privacy Guarantees. NIST SP 800-226. https://doi.org/10.6028/NIST.SP.800-226
5. MAC5043 Assignment 2, Section 6.0 and Appendix 3.

## Extended Computational Efficiency and Scalability Evidence

On 17 December 2026, seven representative efficiency profiling configurations and three FedAvg scalability configurations were completed in isolated private workspaces. The reusable profiling script passed ten dry-run checks and two representative runtime tests. Original experimental results were preserved.

Evidence:

- logs/efficiency_environment.md
- logs/efficiency_scalability_verification.md
- ../results/tables_35_runs/10_peak_memory_comparison.csv
- ../results/tables_35_runs/11_fedavg_scalability.csv
- ../scripts/profile_case_study.py
- ../src/train_fedavg_scalability.py

Measurements are exploratory. Communication overhead is estimated rather than measured. Full reusable profiling script execution remains unverified. Additional DP-SGD profiling consumes privacy budget; no cumulative privacy guarantee is claimed.

## Supplementary Low-FPR Verification Evidence

- Supplementary membership inference evaluations: 35/35 completed.
- Configuration groups: 7/7 verified.
- Seed consistency: passed.
- Synthetic low-FPR tests: passed.
- Supplementary execution and result verification: passed.
- Original source and experimental results: preserved.
- Attack metrics: ROC-AUC, TPR at 1% FPR and TPR at 0.1% FPR.
- Evidence: logs/phase4_verification.md and ../results/mia_low_fpr_summary.json.

The supplementary evaluation strengthens empirical PR5 evidence without changing the original acceptance criterion. The additional results do not establish formal privacy or cumulative privacy accounting.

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
