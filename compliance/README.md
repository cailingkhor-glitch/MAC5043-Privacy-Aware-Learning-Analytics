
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
| ROPA.md | Record of Processing Activities |
| DPIA.md | Data Protection Impact Assessment |
| verification_checklist.md | Compliance requirements, acceptance criteria and verification evidence |
| privacy_release_review.md | Disclosure risk assessment and conditional release decisions |
| tests/ | Technical compliance verification scripts |
| logs/ | Sanitised verification results and historical supporting evidence |

## Implementation Status

The original compliance assessment and verification plan are documented in Section 6.0 and Appendix 3 of the Assignment 2 report.

The final case study extends the original plan through completed experimental implementation and technical verification.

### Completed Experimental Activities

- 35 original model training experiments.
- 35 membership inference evaluations using controlled retraining.
- Seven model configurations with five model seeds (42, 43, 44, 45 and 46).
- Verification of 70 individual experimental result files.
- Differential privacy experiments with epsilon targets of 1, 3, 5 and 10.
- Retrospective RDP accounting verification of 40 DP-SGD result files and 1,200 epoch-level epsilon values, with maximum absolute error of 0.0.
- Simulated federated learning using five clients and ten communication rounds.
- Generation of five statistical summaries, seven research tables and eight research figures.

## Technical Privacy Acceptance Criteria

| ID | Requirement | Verification status |
|---|---|---|
| PR1 | Database access control | Passed within simulated role-testing scope; 10/10 unauthorised operations rejected |
| PR2 | Data minimisation | Technical checks passed; predictor necessity and approval pending |
| PR3 | Privacy budget | Passed; designated achieved epsilon = 0.992908 at delta = 0.000001 |
| PR4 | Privacy accounting | 40/40 retrospective reconstructions passed; direct historical step logging absent |
| PR5 | Membership inference | All 35 evaluations completed; all five epsilon = 1 experiments satisfied the research-specific attack ROC-AUC threshold of 0.55 or below |
| PR6 | Restricted storage | Partially verified |
| PR7 | Retention and disposal | Documented; operational verification and approval pending |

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

Historical setup verification evidence is retained in `logs/setup_verification.txt`.

## Outstanding Verification Activities

The following requirements remain outstanding or partially verified:

- Independent authentication and least-privilege integration.
- Complete TLS and storage encryption verification.
- File-level permissions and database storage security.
- Backup restoration and recovery testing.
- Operational retention and secure disposal verification.
- Fairness and subgroup performance assessment.
- Lawful processing and sensitive predictor necessity assessment.
- Cumulative privacy accounting where applicable.
- Final disclosure and repository history review.
- Institutional governance and deployment approval.

## Privacy Guarantee Boundaries

DP-SGD privacy accounting applies to individual training mechanisms under the stated student-level and fixed training partition assumptions.

Retrospective accounting reconstructs historical privacy expenditure but does not establish direct historical optimiser-step logging.

Membership inference results are empirical privacy measurements and are not themselves formally differentially private releases.

FedAvg is implemented as a local simulation without formal differential privacy or secure aggregation.

Secure randomness was disabled during experimental DP-SGD training.

The implemented controls and experimental findings do not establish complete legal compliance, institutional approval or production readiness.

## Data Protection and Release Status

Raw student records, student identifiers, individual predictions, individual membership scores, passwords, private keys, trained model weights, individual federated client updates and sensitive verification outputs must not be committed to a public repository.

Source code, experimental configurations, aggregate results, research tables and figures remain subject to final disclosure review, applicable licensing requirements and institutional approval.

Public release remains conditional. Successful experimental verification does not independently authorise publication.

## References

1. Malaysian Personal Data Protection Act 2010 (Act 709).
2. Personal Data Protection (Amendment) Act 2024.
3. General Data Protection Regulation (EU) 2016/679.
4. National Institute of Standards and Technology (2025). Guidelines for Evaluating Differential Privacy Guarantees. NIST SP 800-226. https://doi.org/10.6028/NIST.SP.800-226
5. MAC5043 Assignment 2, Section 6.0 and Appendix 3.
