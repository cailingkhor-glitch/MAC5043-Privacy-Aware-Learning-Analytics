# Privacy Release Review

## 1. Purpose and Scope

This review evaluates the proposed limited release of source code and aggregate experimental results generated during the MAC5043 Privacy-Aware Learning Analytics Case Study using the de-identified Open University Learning Analytics Dataset (OULAD).

The preliminary Phase 7 review covered 21 membership inference evaluation files, one statistical summary and six Python implementation scripts. The expanded review scope covers all 70 individual experimental result files (35 original training and 35 controlled retraining evaluations), five expanded statistical summaries, the comparative JSON and CSV outputs, eight PNG research figures, nine individual research tables (nine CSV files, nine individual Markdown files and the earlier seven-table combined Markdown document), updated implementation and analysis scripts, 35 experiment configurations, the expanded PR4 accounting evidence and verification script, and revised project and compliance documentation. Generation and consistency checks are complete. On 16 December 2026, targeted current-file and historical keyword checks, dataset profile inspection, and visual and metadata inspection of the eight expanded figures were reviewed. Full candidate-file content review and staged-file verification remain pending. The original Phase 7 scans have not been treated as evidence of a completed review of the expanded outputs. The candidate scope now also includes S01 and S02 supplementary results, two statistical analysis JSON files, tables 08–09, privacy unit tests and sanitised evidence, synthetic data-subject access tests and logs, dataset checksums, pinned dependencies and the final reproduction script. Targeted review and subgroup disclosure mitigation have been completed for the supplementary outputs; final disclosure review of the candidate release remains pending.

## 2. Technical Verification

| Verification | Result |
| --- | --- |
| Original training experiments | 35 completed |
| Controlled retraining and membership inference evaluations | 35 completed |
| Expanded statistical summaries | Five available; all 70 individual result files parsed and training and MIA verification checks passed |
| Model seeds | 42, 43, 44, 45 and 46; five repetitions per configuration |
| Preliminary sensitive JSON field scan | No specified sensitive fields detected within reviewed Phase 7 scope |
| Source code keyword scan | Six matches identified and reviewed in Phase 7 |
| Hardcoded credentials in reviewed matches | None detected |
| Student identifier exclusion | Verified in reviewed preprocessing and analyst view |
| Comparative analysis | Seven configurations compared; five input summaries loaded and consistency checks passed |
| Research figures | Eight PNG files generated at approximately 300 DPI; generation, visual and reported metadata checks passed |
| Research tables | Nine individual tables in 19 files including the earlier combined document; final content review pending |
| Database access control (PR1) | Authorised read of 23,977 records; 10/10 predefined unauthorised operations rejected under simulated roles |
| Data minimisation (PR2) | 23,977 unique students; technical checks and supplementary predictor ablation passed; institutional necessity and approval remain outstanding |
| Privacy accounting (PR4) | 40/40 files (20 original and 20 controlled retraining) and 1,200 epoch values reconstructed; maximum absolute error 0.0 at tolerance 1e-8; 1,980 reconstructed steps per run; supplementary direct step logging verified for 2/2 representative runs |
| Local storage (PR6) | Partially verified; BitLocker 100% used-space encryption with protection on; 14 dataset CSV and 49 supplementary JSON file permissions inspected; supplementary ownership verified; PostgreSQL directory permissions and service identity inspected. Complete recursive storage coverage, backup protection, strict least privilege and broader disclosure review remain outstanding. |
| Git exclusions | Dataset, credential and model exclusion rules configured; only data/README.md tracked under data/ at inspection |
| Retention and disposal (PR7) | Documented; temporary recovery database and backup deletion verified; operational enforcement, secure erasure and approval pending |
| Expanded results keyword scan | 12 matches, all in oulad_profile.json; confirmed as schema names, data types and missing-value counts; no actual student identifiers in the inspected profile |
| Current credential keyword scan | Earlier scan: 16 matching lines across five scripts; subsequent staged-index keyword review: 13 matching files; no hardcoded credentials identified in reviewed matches; not exhaustive |
| Historical credential inspection | Five matching commits reviewed; no hardcoded credentials identified in supplied patches; not an exhaustive history audit |
| Historical sensitive filename inspection | Eight expected research CSV paths returned by selected extension search; no raw dataset, credential, model or database filenames identified within that search |
| Figure visual inspection | Eight of eight figures reviewed; no visible student identifiers, individual predictions or credentials identified |
| Figure metadata inspection | Eight of eight original PNGs reported only Software (Matplotlib 3.11.2) and dpi (299.9994 on each axis); no personal information identified in reported metadata |
| Commit author metadata | Personal email address present in historical commits; publication decision pending |
| Expanded results, scripts and documentation disclosure review | Targeted screening and staged filename review completed; all 25 staged paths reviewed by filename; full candidate-file content review pending |
| Current tracked-file ignore-rule check | No matches reported; targeted historical checks completed, exhaustive history review not performed |

### 2.1 Additional verification on 16 December 2026

| Verification | Result and boundary |
| --- | --- |
| Privacy unit tests | 9/9 passed in original and isolated environments; seven warnings; XML hostname removed and test counts rechecked |
| Data-subject access | 5/5 synthetic scenarios passed using simulated roles and row-level security; rollback and original record count verified |
| TLS | On 20 December 2026, mandatory TLS enforcement and trusted server certificate verification passed for the local PostgreSQL TCP environment. TLS 1.3 with TLS_AES_256_GCM_SHA384 was verified using sslmode=verify-full and an explicitly trusted local self-signed certificate. Unencrypted IPv4 and IPv6 connections were rejected. Python connectivity and both research databases were verified. Existing experimental scripts retain sslmode=require; application-wide hostname verification and production certificate management remain outside the verified scope. |
| Backup and recovery | Separate database restored with 23,977 records and 23,977 unique students; full record-level integrity not established |
| Temporary disposal | Recovery database and backup file removed; original modelling count preserved; ordinary deletion only |
| Dataset and environment | Seven checksums matched; 96 pinned packages installed; pip check and nine unit tests passed in isolated environment |
| Full reproduction | VerifyOnly passed; database-to-results reproduction completed with corrective intervention and manual resumption on 17 December 2026; the subsequent integrated 15-stage reproduction passed with 143 evidence files independently verified |
| Statistical analysis | Three threshold tests and nine direct paired comparisons completed; no significant results at alpha = 0.05 |
| Supplementary evaluation | S01 and S02 completed; peak memory, training time and gender/age-band F1 gaps recorded; no individual predictions or weights saved by the script |

The isolated reproduction workspace contains copies of student-level data and must remain local. Its disposal has not been verified. New logs, scripts and results require separate disclosure inspection even where technical tests passed.

The preliminary keyword scans do not constitute an exhaustive security or disclosure audit. Generation and consistency checks do not establish that outputs are safe for public release. Git exclusions do not establish that sensitive files were never committed in repository history. Historical training steps were reconstructed rather than directly logged.

## 3. Experimental Privacy Findings

All 35 membership inference evaluations were completed using controlled retraining and a consistent loss-based evaluation methodology, with five model seeds per configuration. Each evaluation uses 3,597 member and 3,597 non-member records.

| Model configuration | Mean attack ROC-AUC | Achieved epsilon |
| --- | --- | --- |
| Random Forest | 0.872367 | N/A |
| Matched Neural Network | 0.520349 | N/A |
| DP-SGD (epsilon = 1) | 0.505634 | 0.992908 |
| DP-SGD (epsilon = 3) | 0.505368 | 2.994534 |
| DP-SGD (epsilon = 5) | 0.505320 | 4.996318 |
| DP-SGD (epsilon = 10) | 0.505687 | 9.998779 |
| FedAvg | 0.506931 | N/A |

All 20 original DP-SGD runs and 20 DP-SGD retraining runs met their recorded target budgets at delta = 0.000001. Retrospective RDP accounting with Opacus 1.6.0 reproduced all 1,200 recorded epoch values with maximum absolute error 0.0 at tolerance 1e-8. The reconstruction used 66 steps per epoch and 1,980 steps per run, without retraining; direct historical step logging remains unavailable. All five epsilon = 1 membership inference evaluations (E07, E08, E09, E26 and E27) satisfied the research-specific attack ROC-AUC threshold of 0.55 or below.

Random Forest showed substantial empirical membership discrimination. The other configurations showed relatively low discrimination under the selected loss-based attack. These findings do not establish immunity to alternative attacks. The thresholds are research-specific acceptance criteria rather than statutory requirements.

Original training results and controlled retraining results are distinguished in the comparative outputs. Privacy-utility comparisons use predictive and attack metrics from the same controlled retraining runs.

### 3.1 Additional statistical and subgroup findings

The threshold analysis recorded ROC-AUC retention of 96.074344%, attack ROC-AUC of 0.505634 and training overhead of 141.303282%. The first two descriptive thresholds were met; the 30% overhead threshold was not met. The three Wilcoxon tests had raw p = 0.0625 and Holm-adjusted p = 0.1875. Nine direct comparisons had raw p = 0.0625 and Holm-adjusted p = 0.5625. None was statistically significant. Five paired observations provide limited power and non-significance does not establish equivalence.

S01 and S02 are separate exploratory runs using seed 42. Gender F1 gaps were 0.060724 and 0.157010; age-band gaps were 0.045944 and 0.188022, respectively. A minimum subgroup size of 30 was used. Suppression alone does not eliminate disclosure or differencing risks, particularly when subgroup counts can be inferred from totals. Subgroup statistics are not formally DP. S02 achieved epsilon 0.992908 at delta 0.000001 and is additional to the 40 historical accounting reconstructions. No cumulative privacy guarantee is claimed.

## 4. Proposed Information Release Decisions

| Information category | Release decision |
| --- | --- |
| Python implementation scripts | Eligible after final source review |
| Experimental configurations | Eligible after final review |
| Aggregate predictive metrics | Conditional release |
| Aggregate membership inference metrics | Conditional release |
| Differential privacy accounting parameters | Conditional release |
| Aggregate statistical summaries | Conditional release |
| Comparative JSON and CSV outputs | Conditional release after file-level review |
| Eight research figures | Visual and reported metadata checks completed; release remains conditional on final approval and residual risk review |
| Nine individual research tables and earlier combined Markdown document | Conditional release after content review |
| Statistical analysis JSON and tables 08–09 | Conditional release after review of per-run values and disclosure risk |
| S01 and S02 supplementary results | Detailed subgroup counts and subgroup-level F1 scores withheld; original F1 gaps preserved; conditional release subject to residual disclosure review |
| Privacy unit test and synthetic access evidence | Conditional release after verifying sanitisation, synthetic content and absence of personal paths, hostnames or credentials |
| Dataset checksum manifest and pinned requirements | Conditional release after content review; no raw CSV files included |
| Reproduction script | Conditional release after source review; reproduction completed with corrective intervention; the subsequent integrated 15-stage reproduction passed with 143 evidence files independently verified |
| Reproduction workspace and local virtual environments | Excluded |
| DPIA, ROPA and verification checklist | Conditional release after governance and disclosure review |
| Raw OULAD records and derived student-level datasets | Excluded |
| Student identifiers | Excluded |
| Individual prediction probabilities | Excluded |
| Individual membership scores and losses | Excluded |
| Database credentials and local configuration secrets | Excluded |
| Trained model weights | Retained locally; excluded from proposed release |
| Individual federated client updates | Excluded |
| Local database files and backups | Excluded |
| Screenshots or logs containing personal details or credentials | Excluded unless appropriately redacted and reviewed |

The OULAD dataset is available under CC BY 4.0. Appropriate attribution must be retained where applicable. The licence does not replace an assessment of residual disclosure risks or applicable institutional requirements. Conditional release is not authorisation to publish.

## 5. Privacy Guarantee Boundaries

The DP-SGD accounting results apply to individual training mechanisms under the specified fixed training partition and student-level privacy assumptions. The reported epsilon values do not represent cumulative privacy expenditure across all experimental runs or all released outputs. S02 introduces an additional training mechanism; composition must be assessed for any applicable jointly released mechanisms. Non-DP metrics require separate disclosure assessment.

Membership inference statistics and predictive metrics calculated directly using training or testing records are not established as formally differentially private releases. Aggregation, conversion to tables or plotting does not independently establish differential privacy. The privacy of upstream preprocessing and dataset selection must also be considered when assessing an end-to-end guarantee.

Near-chance attack ROC-AUC does not demonstrate immunity against alternative attacks. FedAvg is implemented as a local simulation without formal differential privacy or secure aggregation; its membership inference evaluation targets the final global model rather than individual client models or intermediate updates.

Secure randomness remains disabled in the experimental DP-SGD implementation. Production deployment requires additional privacy, security and governance verification. Restricted-role tests used SET ROLE within an administrative session and do not verify independent user authentication or least-privilege operation of existing training scripts.

## 6. Residual Risk and Mitigation

| Residual risk | Mitigation and remaining limitation |
| --- | --- |
| Membership inference | Empirical evaluation and DP-SGD accounting; exclude trained weights from proposed release |
| Aggregate information leakage | Review all comparative files, figures and tables; aggregate outputs are not automatically DP |
| Cumulative privacy expenditure | Assess composition of mechanisms and releases where applicable |
| Credential exposure | Runtime password entry and environment variables; current and historical keyword matches reviewed; full source and staged-file review pending |
| Author identity disclosure | Personal email present in historical commit metadata; decide whether disclosure is acceptable before publication; a private commit email can be used for future commits |
| Student identifier exposure | Exclude identifiers from predictors and analyst view; inspect proposed outputs |
| Demographic linkage and sensitive attributes | Restrict student-level access; supplementary predictor ablation completed; institutional necessity and approval remain outstanding |
| Federated model-update leakage | Exclude individual client updates; secure aggregation not implemented |
| Accidental dataset publication | Git ignore rules and explicit staging; selected historical filename checks completed; exhaustive history review not performed |
| Unauthorised database access | Restricted roles and analyst view; ten negative tests passed within simulated scope |
| Storage or backup exposure | Selected directory and individual file permissions inspected; BitLocker used-space encryption and basic backup recovery demonstrated; mandatory TLS and local trusted certificate verification passed; complete backup protection, application-wide certificate validation and strict least privilege remain outstanding |
| Excessive retention | Proposed ROPA procedures; temporary recovery artefacts deleted; isolated workspace disposal, operational retention and secure erasure remain unverified |
| Subgroup disclosure and differencing | Detailed subgroup counts and subgroup-level F1 scores removed from S01 and S02; synthetic functional verification and original result comparison passed; residual cross-output disclosure risks remain subject to review |
| Evidence metadata | Unit-test XML hostname removed; inspect all new logs, screenshots and source files before release |

## 7. Review Outcome

The preliminary technical review supports consideration of a limited research release of reviewed source code and aggregate experimental results. Expanded analysis and retrospective accounting verification are complete. Targeted disclosure screening and figure inspection on 16 December 2026 did not identify hardcoded credentials in the reviewed code matches or individual student information in the inspected dataset profile and visible figures. Historical commit metadata contains a personal email address. These findings do not establish that all candidate files or historical commits are free of sensitive information. The release decision remains conditional.

Before any public release:

- Review individual experiment JSON files, accounting evidence, statistical summaries and comparative JSON, CSV and Markdown outputs for identifiers, individual predictions, individual losses and sensitive fields.
- Retain the completed visual and reported metadata review evidence for all eight figures; recheck if any figure is regenerated.
- Review new source scripts, configurations, compliance documents and any evidence intended for publication for credentials and personal information. Inspect the sanitised XML and synthetic SQL log, statistical results, supplementary subgroup outputs, checksum manifest and reproduction script. Assess inferable small-group counts across outputs; redact or withhold where needed.
- Verify the explicit staged-file list, including newly created files; extend historical inspection where necessary and decide whether historical author email disclosure is acceptable.
- Confirm appropriate dataset attribution, institutional requirements and residual disclosure risk decisions.
- Keep raw datasets, model weights, individual client updates, local database files, credentials and isolated reproduction workspaces excluded. Confirm local retention and disposal arrangements for duplicate datasets.

Current release decision: conditional; final disclosure review and applicable approval pending. Local version control is distinct from public publication. Do not push unreviewed outputs to a public repository.

This assessment does not constitute institutional approval, legal certification or proof of complete privacy protection. Supporting evidence (paths relative to the repository root):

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
- `results/tables_35_runs/`
- `compliance/verification_checklist.md`
- `compliance/DPIA.md`
- `compliance/ROPA.md`

Additional evidence (paths relative to repository root):

- `results/hypothesis_analysis_35_runs.json`
- `results/statistical_comparisons_35_runs.json`
- `results/tables_35_runs/08_hypothesis_outcomes.md`
- `results/tables_35_runs/09_statistical_comparisons.md`
- `results/S01_efficiency_fairness.json`
- `results/S02_efficiency_fairness.json`
- `src/evaluate_efficiency_fairness.py`
- `tests/test_privacy_controls.py`
- `compliance/logs/privacy_control_tests.xml`
- `compliance/tests/verify_data_subject_access.sql`
- `compliance/logs/data_subject_access_verification.txt`
- `dataset_sha256.txt`
- `requirements-case-study-pinned.txt`
- `scripts/reproduce_case_study.ps1`

### 7.1 Subgroup Disclosure Mitigation — 16 December 2026

The supplementary fairness results initially contained subgroup counts that allowed suppressed age-band counts to be reconstructed through differencing.

To mitigate this risk, detailed subgroup counts and subgroup-level F1 scores were removed from the candidate release versions of S01 and S02. The evaluation script was also updated to withhold these details from its JSON and terminal outputs.

Verification results:

- Original experimental files retained in a private local backup.
- Original experimental values and F1 gaps preserved.
- Python syntax verification passed.
- Synthetic subgroup evaluation passed.
- Small subgroup exclusion test passed.
- F1 gap calculation test passed.
- Detailed subgroup disclosure control test passed.

The identified disclosure issue has been mitigated within the supplementary outputs. Residual cross-output disclosure risks, broader repository history review and applicable publication approvals remain outstanding.

## 8. References

- National Institute of Standards and Technology (2025). Guidelines for Evaluating Differential Privacy Guarantees. NIST Special Publication 800-226. https://doi.org/10.6028/NIST.SP.800-226
- Kuzilek, J., Hlosta, M., and Zdrahal, Z. (2017). Open University Learning Analytics dataset. Scientific Data, 4, 170171. https://doi.org/10.1038/sdata.2017.171
- UCI Machine Learning Repository. Open University Learning Analytics Dataset (CC BY 4.0). https://archive.ics.uci.edu/dataset/349/open+university+learning+analytics+dataset

## Extended Efficiency and Scalability Candidate Release

The supplementary candidate release scope includes two aggregate CSV tables, two verification documents, three scalability configurations, the reusable profiling script and the supplementary FedAvg training implementation.

The supplementary experiments were completed in isolated private workspaces. Raw student data, individual predictions, trained weights, credentials and private workspace contents remain excluded from the proposed release.

Candidate-file inspection and staged-file verification were performed on 17 December 2026. The reviewed supplementary source code contained no identified hardcoded credentials, individual student identifiers or model-weight serialization. Passwords are requested at runtime. Client model updates are used internally for aggregation. The proposed supplementary CSV outputs contain aggregate metrics only. Detailed runtime outputs remain excluded from the candidate release. These checks are limited to the reviewed scope and do not constitute institutional or legal approval for public release.

Additional DP-SGD profiling consumes privacy budget outside the historical accounting scope. No cumulative differential privacy guarantee is claimed.

## Supplementary Low-FPR Candidate Release

The supplementary candidate release includes the aggregate low-FPR JSON summary, one CSV table, one Markdown table, one PNG comparison figure, three supplementary implementation and analysis scripts, and the Phase 4 verification document.

The 35 detailed supplementary retraining result files remain in the isolated private workspace and are excluded from the candidate release. Individual membership scores, probabilities, losses, student identifiers and model weights are not intended for publication.

The supplementary outputs are not formally differentially private releases. Additional DP-SGD training is outside the historical 40-run accounting reconstruction. Cumulative privacy and residual disclosure risks remain subject to review.

Candidate-file content inspection and staged-file verification are required before public release. Successful generation and execution alone do not constitute institutional or legal disclosure approval.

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
