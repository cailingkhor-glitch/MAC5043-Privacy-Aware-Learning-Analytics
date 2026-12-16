# Privacy Release Review

## 1. Purpose and Scope

This review evaluates the proposed limited release of source code and aggregate experimental results generated during the MAC5043 Privacy-Aware Learning Analytics Case Study using the de-identified Open University Learning Analytics Dataset (OULAD).

The preliminary Phase 7 review covered 21 membership inference evaluation files, one statistical summary and six Python implementation scripts. The expanded review scope covers all 70 individual experimental result files (35 original training and 35 controlled retraining evaluations), five expanded statistical summaries, the comparative JSON and CSV outputs, eight PNG research figures, seven research tables (seven CSV files, seven individual Markdown files and one combined Markdown document), updated implementation and analysis scripts, 35 experiment configurations, the expanded PR4 accounting evidence and verification script, and revised project and compliance documentation. Generation and consistency checks are complete. On 16 December 2026, targeted current-file and historical keyword checks, dataset profile inspection, and visual and metadata inspection of the eight expanded figures were reviewed. Full candidate-file content review and staged-file verification remain pending. The original Phase 7 scans have not been treated as evidence of a completed review of the expanded outputs.

## 2. Technical Verification

| Verification | Result |
|---|---|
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
| Research tables | Seven tables generated in 15 files; generation checks passed |
| Database access control (PR1) | Authorised read of 23,977 records; 10/10 predefined unauthorised operations rejected under simulated roles |
| Data minimisation (PR2) | 23,977 unique students; technical checks passed; predictor necessity and approval pending |
| Privacy accounting (PR4) | 40/40 files (20 original and 20 controlled retraining) and 1,200 epoch values reconstructed; maximum absolute error 0.0 at tolerance 1e-8; 1,980 reconstructed steps per run |
| Local storage (PR6) | Data directory ACL reviewed; file-level, model and database storage checks incomplete |
| Git exclusions | Dataset, credential and model exclusion rules configured; only data/README.md tracked under data/ at inspection |
| Retention and disposal (PR7) | Documented; operational verification and approval pending |
| Expanded results keyword scan | 12 matches, all in oulad_profile.json; confirmed as schema names, data types and missing-value counts; no actual student identifiers in the inspected profile |
| Current credential keyword scan | 16 matching lines across five scripts; runtime prompts, environment variables and credential handling only; no hardcoded credentials identified in reviewed matches |
| Historical credential inspection | Five matching commits reviewed; no hardcoded credentials identified in supplied patches; not an exhaustive history audit |
| Historical sensitive filename inspection | Eight expected research CSV paths returned by selected extension search; no raw dataset, credential, model or database filenames identified within that search |
| Figure visual inspection | Eight of eight figures reviewed; no visible student identifiers, individual predictions or credentials identified |
| Figure metadata inspection | Eight of eight original PNGs reported only Software (Matplotlib 3.11.2) and dpi (299.9994 on each axis); no personal information identified in reported metadata |
| Commit author metadata | Personal email address present in historical commits; publication decision pending |
| Expanded results, scripts and documentation disclosure review | Targeted screening completed; full candidate-file and staged-file review pending |
| Current tracked-file ignore-rule check | No matches reported; targeted historical checks completed, exhaustive history review not performed |

The preliminary keyword scans do not constitute an exhaustive security or disclosure audit. Generation and consistency checks do not establish that outputs are safe for public release. Git exclusions do not establish that sensitive files were never committed in repository history. Historical training steps were reconstructed rather than directly logged.

## 3. Experimental Privacy Findings

All 35 membership inference evaluations were completed using controlled retraining and a consistent loss-based evaluation methodology, with five model seeds per configuration. Each evaluation uses 3,597 member and 3,597 non-member records.

| Model configuration | Mean attack ROC-AUC | Achieved epsilon |
|---|---:|---:|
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

## 4. Proposed Information Release Decisions

| Information category | Release decision |
|---|---|
| Python implementation scripts | Eligible after final source review |
| Experimental configurations | Eligible after final review |
| Aggregate predictive metrics | Conditional release |
| Aggregate membership inference metrics | Conditional release |
| Differential privacy accounting parameters | Conditional release |
| Aggregate statistical summaries | Conditional release |
| Comparative JSON and CSV outputs | Conditional release after file-level review |
| Eight research figures | Visual and reported metadata checks completed; release remains conditional on final approval and residual risk review |
| Seven research tables and combined Markdown document | Conditional release after content review |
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

The DP-SGD accounting results apply to individual training mechanisms under the specified fixed training partition and student-level privacy assumptions. The reported epsilon values do not represent cumulative privacy expenditure across all experimental runs or all released outputs.

Membership inference statistics and predictive metrics calculated directly using training or testing records are not established as formally differentially private releases. Aggregation, conversion to tables or plotting does not independently establish differential privacy. The privacy of upstream preprocessing and dataset selection must also be considered when assessing an end-to-end guarantee.

Near-chance attack ROC-AUC does not demonstrate immunity against alternative attacks. FedAvg is implemented as a local simulation without formal differential privacy or secure aggregation; its membership inference evaluation targets the final global model rather than individual client models or intermediate updates.

Secure randomness remains disabled in the experimental DP-SGD implementation. Production deployment requires additional privacy, security and governance verification. Restricted-role tests used SET ROLE within an administrative session and do not verify independent user authentication or least-privilege operation of existing training scripts.

## 6. Residual Risk and Mitigation

| Residual risk | Mitigation and remaining limitation |
|---|---|
| Membership inference | Empirical evaluation and DP-SGD accounting; exclude trained weights from proposed release |
| Aggregate information leakage | Review all comparative files, figures and tables; aggregate outputs are not automatically DP |
| Cumulative privacy expenditure | Assess composition of mechanisms and releases where applicable |
| Credential exposure | Runtime password entry and environment variables; current and historical keyword matches reviewed; full source and staged-file review pending |
| Author identity disclosure | Personal email present in historical commit metadata; decide whether disclosure is acceptable before publication; a private commit email can be used for future commits |
| Student identifier exposure | Exclude identifiers from predictors and analyst view; inspect proposed outputs |
| Demographic linkage and sensitive attributes | Restrict student-level access; predictor necessity and approval pending |
| Federated model-update leakage | Exclude individual client updates; secure aggregation not implemented |
| Accidental dataset publication | Git ignore rules and explicit staging; selected historical filename checks completed; exhaustive history review not performed |
| Unauthorised database access | Restricted roles and analyst view; ten negative tests passed within simulated scope |
| Storage or backup exposure | Directory ACL reviewed; encryption, file-level permissions and backup recovery not fully verified |
| Excessive retention | Proposed ROPA retention and disposal procedures; actual disposal pending |

## 7. Review Outcome

The preliminary technical review supports consideration of a limited research release of reviewed source code and aggregate experimental results. Expanded analysis and retrospective accounting verification are complete. Targeted disclosure screening and figure inspection on 16 December 2026 did not identify hardcoded credentials in the reviewed code matches or individual student information in the inspected dataset profile and visible figures. Historical commit metadata contains a personal email address. These findings do not establish that all candidate files or historical commits are free of sensitive information. The release decision remains conditional.

Before any public release:

- Review individual experiment JSON files, accounting evidence, statistical summaries and comparative JSON, CSV and Markdown outputs for identifiers, individual predictions, individual losses and sensitive fields.
- Retain the completed visual and reported metadata review evidence for all eight figures; recheck if any figure is regenerated.
- Review new source scripts, configurations, compliance documents and any evidence intended for publication for credentials and personal information.
- Verify the explicit staged-file list, including newly created files; extend historical inspection where necessary and decide whether historical author email disclosure is acceptable.
- Confirm appropriate dataset attribution, institutional requirements and residual disclosure risk decisions.
- Keep raw datasets, model weights, individual client updates, local database files and credentials excluded.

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

## 8. References

1. National Institute of Standards and Technology (2025). Guidelines for Evaluating Differential Privacy Guarantees. NIST Special Publication 800-226. https://doi.org/10.6028/NIST.SP.800-226
2. Kuzilek, J., Hlosta, M., and Zdrahal, Z. (2017). Open University Learning Analytics dataset. Scientific Data, 4, 170171. https://doi.org/10.1038/sdata.2017.171
3. UCI Machine Learning Repository. Open University Learning Analytics Dataset (CC BY 4.0). https://archive.ics.uci.edu/dataset/349/open+university+learning+analytics+dataset
