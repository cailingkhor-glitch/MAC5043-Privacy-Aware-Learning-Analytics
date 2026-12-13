# Privacy Release Review

## 1. Purpose and Scope

This review evaluates the proposed limited release of source code and aggregate experimental results generated during the MAC5043 Privacy-Aware Learning Analytics Case Study using the de-identified Open University Learning Analytics Dataset (OULAD).

The preliminary Phase 7 review covered 21 membership inference evaluation files, one statistical summary and six Python implementation scripts. The expanded review scope includes Phase 8 comparative JSON and CSV outputs, eight PNG research figures, seven research tables (seven CSV files, seven individual Markdown files and one combined Markdown document), three comparative analysis and generation scripts, and updated Phase 9 compliance documentation. Generation and consistency checks are complete; final disclosure inspection of these additional files remains pending.

## 2. Technical Verification

| Verification | Result |
|---|---|
| Original training experiments | 21 completed |
| Controlled retraining and membership inference evaluations | 21 completed |
| Phase 7 statistical summary | Available; all 21 result files verified |
| Preliminary sensitive JSON field scan | No specified sensitive fields detected within reviewed Phase 7 scope |
| Source code keyword scan | Six matches identified and reviewed in Phase 7 |
| Hardcoded credentials in reviewed matches | None detected |
| Student identifier exclusion | Verified in reviewed preprocessing and analyst view |
| Comparative analysis | Seven configurations compared; five input summaries loaded and consistency checks passed |
| Research figures | Eight PNG files generated at 300 DPI; generation checks passed |
| Research tables | Seven tables generated in 15 files; generation checks passed |
| Database access control (PR1) | Authorised read of 23,977 records; 10/10 predefined unauthorised operations rejected under simulated roles |
| Data minimisation (PR2) | 23,977 unique students; technical checks passed; predictor necessity and approval pending |
| Privacy accounting (PR4) | 24/24 original and retraining files and 720 epoch values reconstructed; 1,980 reconstructed steps per run |
| Local storage (PR6) | Data directory ACL reviewed; file-level, model and database storage checks incomplete |
| Git exclusions | Dataset, credential and model exclusion rules configured; only data/README.md tracked under data/ at inspection |
| Retention and disposal (PR7) | Documented; operational verification and approval pending |
| Phase 8 and updated documentation disclosure review | Pending final file-level review |

The preliminary keyword scans do not constitute an exhaustive security or disclosure audit. Generation and consistency checks do not establish that outputs are safe for public release. Git exclusions do not establish that sensitive files were never committed in repository history. Historical training steps were reconstructed rather than directly logged.

## 3. Experimental Privacy Findings

All 21 membership inference evaluations were completed using controlled retraining and a consistent loss-based evaluation methodology.

| Model configuration | Mean attack ROC-AUC | Achieved epsilon |
|---|---:|---:|
| Random Forest | 0.872826 | N/A |
| Matched Neural Network | 0.519821 | N/A |
| DP-SGD (epsilon = 1) | 0.505601 | 0.992908 |
| DP-SGD (epsilon = 3) | 0.505427 | 2.994534 |
| DP-SGD (epsilon = 5) | 0.505120 | 4.996318 |
| DP-SGD (epsilon = 10) | 0.505612 | 9.998779 |
| FedAvg | 0.506901 | N/A |

All twelve original DP-SGD runs and twelve DP-SGD retraining runs met their recorded target budgets at delta = 0.000001, with retrospective accounting reconstruction confirming the recorded epoch histories. All three epsilon = 1 membership inference evaluations satisfied the research-specific attack ROC-AUC threshold of 0.55 or below.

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
| Eight research figures | Conditional release after visual and metadata review |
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
| Credential exposure | Runtime password entry and environment variables; final source and staged-file review pending |
| Student identifier exposure | Exclude identifiers from predictors and analyst view; inspect proposed outputs |
| Demographic linkage and sensitive attributes | Restrict student-level access; predictor necessity and approval pending |
| Federated model-update leakage | Exclude individual client updates; secure aggregation not implemented |
| Accidental dataset publication | Git ignore rules and explicit staging; historical repository review remains incomplete |
| Unauthorised database access | Restricted roles and analyst view; ten negative tests passed within simulated scope |
| Storage or backup exposure | Directory ACL reviewed; encryption, file-level permissions and backup recovery not fully verified |
| Excessive retention | Proposed ROPA retention and disposal procedures; actual disposal pending |

## 7. Review Outcome

The preliminary technical review supports consideration of a limited research release of reviewed source code and aggregate experimental results. Phase 8 comparative analysis, figure generation and table generation have completed successfully, but the additional files have not yet undergone final disclosure inspection.

Before any public release:

- Review comparative JSON, CSV and Markdown outputs for identifiers, individual predictions, individual losses and sensitive fields.
- Inspect the eight figures for unintended disclosure, including embedded metadata where relevant.
- Review new source scripts, configurations, compliance documents and any evidence intended for publication for credentials and personal information.
- Verify the explicit staged-file list and inspect repository history for accidentally tracked sensitive files.
- Confirm appropriate dataset attribution, institutional requirements and residual disclosure risk decisions.
- Keep raw datasets, model weights, individual client updates, local database files and credentials excluded.

Current release decision: conditional; final disclosure review and applicable approval pending. Local version control is distinct from public publication. Do not push unreviewed outputs to a public repository.

This assessment does not constitute institutional approval, legal certification or proof of complete privacy protection. Supporting evidence includes results/mia_summary.json, results/comparative_summary.json, results/comparative_results.csv, results/figures/, results/tables/, compliance/verification_checklist.md, compliance/DPIA.md and compliance/ROPA.md.

## 8. References

1. National Institute of Standards and Technology (2025). Guidelines for Evaluating Differential Privacy Guarantees. NIST Special Publication 800-226. https://doi.org/10.6028/NIST.SP.800-226
2. Kuzilek, J., Hlosta, M., and Zdrahal, Z. (2017). Open University Learning Analytics dataset. Scientific Data, 4, 170171. https://doi.org/10.1038/sdata.2017.171
3. UCI Machine Learning Repository. Open University Learning Analytics Dataset (CC BY 4.0). https://archive.ics.uci.edu/dataset/349/open+university+learning+analytics+dataset
