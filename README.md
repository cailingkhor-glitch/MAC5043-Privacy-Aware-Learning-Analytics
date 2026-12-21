# Privacy-Aware Learning Analytics Data Management Framework

## MAC5043 — Data Management and Privacy Engineering

Final Case Study — extension of Assignment 2: Tools, Roadmap and Compliance Plan

## 1. Project Overview

This research evaluates a privacy-aware learning analytics framework for identifying students at risk of academic failure or withdrawal using information available by Day 60. It integrates relational data management, data minimisation, machine learning, differential privacy, simulated federated learning and empirical membership inference evaluation.

The objective is to examine predictive utility, privacy leakage and computational efficiency, rather than to maximise prediction accuracy alone. The prototype supports research and human decision-making; it is not a production student intervention system.

## 2. Prerequisites

- Windows with Command Prompt (CMD) and PowerShell 5.1.
- Python 3.13.5 and PostgreSQL 17.12 (experimental environment).
- Git and a local Python virtual environment.
- Python dependencies used by the implementation: pandas, NumPy, psycopg, scikit-learn, PyTorch, Opacus, Flower, Matplotlib and joblib, as applicable.
- Matplotlib 3.11.2 and Flower 1.46.0 were reported in the completed experimental outputs.
- Internet access if dependencies or the dataset must be downloaded.

The final environment is recorded in `requirements-case-study-pinned.txt` (96 pinned packages), with `requirements-case-study.txt` providing the case study dependency specification. The pinned environment includes PyTorch 2.15.0+cpu, Opacus 1.6.0, Flower 1.46.0, psutil 7.2.2 and pytest 9.2.0. Fresh installation and dependency compatibility checks passed on Windows with Python 3.13.5 on 16 December 2026.

## 3. Dataset and Data Preparation

Open University Learning Analytics Dataset (OULAD), provided by The Open University, United Kingdom.

- Source: https://archive.ics.uci.edu/dataset/349/open+university+learning+analytics+dataset
- Licence: Creative Commons Attribution 4.0 International (CC BY 4.0).
- Dataset documentation: `data/README.md`.

The local database used for the final case study is `mac5043_oulad_case_study`. SQL views select one eligible module-presentation record per student and aggregate VLE activity from Day 0 through Day 60. Fail and Withdrawn are mapped to the at-risk label; Pass and Distinction are mapped to the other class.

| Dataset characteristic | Value |
|---|---:|
| Selected unique students | 23,977 |
| Training records | 16,783 |
| Validation records | 3,597 |
| Testing records | 3,597 |
| Original predictors | 16 |
| Encoded neural network input dimensions | 136 |
| Fixed split seed | 42 |

Student identifiers and original final outcomes are excluded from predictors. SQL runtime checks reported zero duplicate students, missing or invalid labels, selected observation-window inconsistencies and relational integrity violations. Preprocessing reported no overlapping split records or missing/infinite features. Supplementary validation-only predictor ablation has assessed the removal of disability and demographic attributes. Institutional predictor necessity, lawful processing and approval remain subject to separate assessment.

All seven local CSV files have SHA-256 digests recorded in `dataset_sha256.txt`. All seven matched during isolated environment verification. This establishes consistency with the recorded local files, not independent authentication of the original download. Raw data, credentials and local trained model artefacts are excluded from the proposed release.

## 4. Setup and Reproduction

Phase 2 baseline verification: Random Forest, matched Neural Network and FedAvg were evaluated over five seeds per method using the fixed Day-60 dataset partition. Configuration consistency verification passed for all 15 configurations. The literature comparison with Kovor et al. (2026), methodological differences and limitations, including supplementary validation-only hyperparameter optimisation across 12 candidate configurations and 60 completed training runs, are documented in [Phase 2 verification](compliance/logs/phase2_verification.md).

### 4.1 Original baseline reproduction

From the project root, the original Assignment 2 workflow is:

```cmd
powershell -ExecutionPolicy Bypass -File experiments\run_all.ps1
```

The original workflow prepares dependencies and data, creates a separate PostgreSQL reproduction database and runs the Random Forest baseline. It is designed not to overwrite an existing `mac5043_oulad_repro` database. The original reproduction script is `scripts/reproduce.ps1`.

Configuration inspection without running the baseline:

```cmd
powershell -ExecutionPolicy Bypass -File experiments\run_all.ps1 -CheckOnly
```

These commands are retained from the original README. They have not been verified as a complete final-case-study automation pipeline. Review their contents before execution.

### 4.2 Automated final case study workflow

Place the seven OULAD CSV files in `data/` before running the workflow. `scripts/download_data.ps1` is available for dataset acquisition; downloaded files must match the recorded checksums. PostgreSQL 17 with TLS enabled and a working local administrator login is required for full reproduction. Python 3.13 must be available through the Windows `py` launcher.

From the repository root in CMD, verify the environment without retraining:

```cmd
powershell -NoProfile -ExecutionPolicy Bypass -File scripts\reproduce_case_study.ps1 -VerifyOnly
```

On 16 December 2026 this command verified all seven checksums, installed 96 pinned dependencies in a fresh isolated workspace, reported no broken requirements and passed all nine privacy control tests (seven warnings). No database was created and the full experimental pipeline was not run.

The intended full workflow is:

```cmd
powershell -NoProfile -ExecutionPolicy Bypass -File scripts\reproduce_case_study.ps1
```

The script is designed to copy inputs into a separate workspace, create `mac5043_final_reproduction` (refusing an existing database), require TLS, import data, execute training and membership inference, regenerate analyses and run supplementary evaluations and unit tests. It does not overwrite the original result directory by design. On 17 December 2026, all reproduction stages were completed following database-configuration corrections, selective Random Forest reruns and manual resumption. All 70 experimental result files, two supplementary evaluations and nine privacy control tests were verified. On 20 December 2026, the expanded 15-stage reproduction workflow completed successfully in an isolated environment, with 140 evidence files independently verified by file size and SHA-256 hash. Subsequent computational profiling table integration passed configuration-only dry-run and targeted runtime verification. The integrated 15-stage reproduction completed on 22 December 2026 with exit code 0 and independent verification of all 143 evidence files. See [reproduction verification evidence](compliance/logs/reproduction_verification.md) for numerical comparisons and limitations. It does not reproduce host-level security settings or guarantee identical stochastic DP-SGD results. The isolated workspace contains copies of student-level data and must remain local and be disposed of according to the retention plan.

### 4.3 Manual final case study workflow

Use the existing case study database, local dataset and compatible Python environment. In CMD, from the repository root, activate the virtual environment at its actual location. For a conventional repository-local environment:

```cmd
.venv\Scripts\activate.bat
```

If the environment is stored elsewhere, use its actual activation path. Enter PostgreSQL credentials through the runtime prompt or the supported environment configuration; never commit credentials.

Shared neural preprocessing verification:

```cmd
python -u src\prepare_neural_data.py
```

The original training entry points are `train_random_forest.py`, `train_neural_network.py`, `train_dp_sgd.py` and `train_fedavg.py` in `src/`. Inspect their arguments and configuration requirements before rerunning. The corresponding `summarise_*.py` scripts produce original training summaries. Preserve existing results before rerunning experiments, since output filenames may be reused.

Membership inference controlled retraining entry points include:

```cmd
python src\evaluate_mia_random_forest.py --help
python src\evaluate_mia_neural_network.py --help
python src\evaluate_mia_dp_sgd.py --help
python src\evaluate_mia_fedavg.py --help
```

Use the appropriate experiment IDs in Section 5 with the supported command-line arguments. For example, the following commands were used in the final case study:

```cmd
python src\evaluate_mia_dp_sgd.py --run-id E15
python src\evaluate_mia_fedavg.py --run-id E19
```

Do not rerun training merely to regenerate tables or figures. With the saved results available, run the following analysis scripts in sequence:

```cmd
python src\summarise_random_forest.py
python src\summarise_neural_network.py
python src\summarise_dp_sgd.py
python src\summarise_fedavg.py
python src\summarise_mia.py
python src\compare_results.py
python src\generate_tables.py
python src\generate_figures.py
python src\verify_privacy_accounting.py
```

These nine analysis and accounting verification commands completed successfully in the existing case study environment. Additional statistical analysis commands, also executed successfully, are:

```cmd
python src\analyse_hypotheses.py
python src\compare_statistical_significance.py
```

Supplementary runs S01 and S02 were executed with `src/evaluate_efficiency_fairness.py --run-id S01` and `--run-id S02` respectively (prefix each invocation with `python`). They are separate from the 35 original experiments and should not be repeated merely to regenerate documentation. The script refuses to overwrite its existing supplementary results. A fresh end-to-end reconstruction of the entire pipeline remains unverified.

## 5. Experiment Configurations

| Experiment IDs | Method | Privacy setting | Execution status |
|---|---|---|---|
| E01–E03, E22–E23 | Random Forest | Non-private | Completed |
| E04–E06, E24–E25 | Matched Neural Network | Non-private | Completed |
| E07–E09, E26–E27 | DP-SGD | Epsilon = 1 | Completed |
| E10–E12, E28–E29 | DP-SGD | Epsilon = 3 | Completed |
| E13–E15, E30–E31 | DP-SGD | Epsilon = 5 | Completed |
| E16–E18, E32–E33 | DP-SGD | Epsilon = 10 | Completed |
| E19–E21, E34–E35 | FedAvg | No formal differential privacy | Completed |

There are 35 original training runs and 35 membership inference evaluations using controlled retraining, covering seven configurations and five model seeds (42, 43, 44, 45 and 46). Split and attack sampling seeds are fixed at 42. All 35 configuration files were verified as `Completed` on 16 December 2026. Supplementary runs S01 and S02 are reported separately.

Matched neural architectures use 136–64–32–1 units, Adam, learning rate 0.001 and batch size 256. Central neural training uses 30 epochs. DP-SGD uses RDP accounting, Poisson sampling, maximum gradient norm 1.0 and delta = 0.000001. FedAvg uses five simulated clients, ten communication rounds, three local epochs per round, full participation and sample-weighted aggregation with a balanced IID-approximation partition.

## 6. Experimental Results

### 6.1 Original training performance

Mean test results across five model seeds. Training times refer to the original local experiments.

| Configuration | Accuracy | ROC-AUC | F1 | Recall | Training (s) |
|---|---:|---:|---:|---:|---:|
| Random Forest | 0.712483 | 0.762940 | 0.619401 | 0.576833 | 3.925 |
| Matched Neural Network | 0.698304 | 0.745572 | 0.590658 | 0.536943 | 7.144 |
| DP-SGD (epsilon = 1) | 0.671059 | 0.716304 | 0.458938 | 0.345168 | 17.238 |
| DP-SGD (epsilon = 3) | 0.687851 | 0.733480 | 0.564447 | 0.498835 | 17.306 |
| DP-SGD (epsilon = 5) | 0.692688 | 0.735458 | 0.574899 | 0.512406 | 18.040 |
| DP-SGD (epsilon = 10) | 0.692410 | 0.736261 | 0.575418 | 0.514188 | 17.647 |
| FedAvg | 0.696136 | 0.741949 | 0.584403 | 0.527210 | 7.578 |

### 6.2 Privacy–utility comparison from controlled retraining

Predictive and attack metrics in this table come from the same Phase 7 controlled retraining runs, not a mixture of original and retraining results.

| Configuration | Predictive ROC-AUC | F1 | Attack ROC-AUC | Attack SD |
|---|---:|---:|---:|---:|
| Random Forest | 0.762940 | 0.619401 | 0.872367 | 0.001019 |
| Matched Neural Network | 0.745572 | 0.590658 | 0.520349 | 0.002633 |
| DP-SGD (epsilon = 1) | 0.716109 | 0.471432 | 0.505634 | 0.000285 |
| DP-SGD (epsilon = 3) | 0.733832 | 0.567460 | 0.505368 | 0.000345 |
| DP-SGD (epsilon = 5) | 0.735916 | 0.577009 | 0.505320 | 0.000588 |
| DP-SGD (epsilon = 10) | 0.736429 | 0.562428 | 0.505687 | 0.000230 |
| FedAvg | 0.741949 | 0.584403 | 0.506931 | 0.000722 |

The loss-based attack uses 3,597 member and 3,597 non-member records per evaluation. Random Forest has the highest predictive ROC-AUC but also the highest observed attack ROC-AUC. DP-SGD and FedAvg produce near-chance attack discrimination under this particular attack. This does not establish immunity against other attacks or a formal DP guarantee for FedAvg.

Phase 3 implementation verification: all 20 DP-SGD configurations and individual privacy budgets passed verification, nine privacy control unit tests passed, and synthetic private training integration was verified. The implemented algorithms, parameter sweep, accounting evidence and limitations are documented in [Phase 3 verification](compliance/logs/phase3_verification.md).

### 6.3 Differential privacy accounting

| Target epsilon | Achieved epsilon | Noise multiplier |
|---:|---:|---:|
| 1 | 0.992908 | 3.203125 |
| 3 | 2.994534 | 1.347656 |
| 5 | 4.996318 | 1.003418 |
| 10 | 9.998779 | 0.746155 |

All 40 DP-SGD accounting files (20 original training and 20 controlled retraining) were retrospectively checked using Opacus 1.6.0, reproducing 1,200 recorded epoch accounting values with maximum absolute error 0.0 at a tolerance of 1e-8. All recorded target budgets passed at delta = 0.000001. Accounting used 66 reconstructed steps per epoch and 1,980 per run. No model retraining was performed for this verification. Evidence: `results/privacy_accounting_verification_40_runs.json`. Steps were reconstructed from recorded settings, not directly logged during historical training. These budgets apply per mechanism under the stated assumptions, not cumulatively to all experiments or releases.

### 6.4 Research outputs

- `results/comparative_summary_35_runs.json` and `results/comparative_results_35_runs.csv`.
- Eight PNG figures in `results/figures_35_runs/` (300 DPI): predictive performance, membership inference, epsilon versus utility, privacy–utility trade-off, training time, FedAvg convergence, privacy budget and utility retention.
- Seven comparative research tables in CSV and Markdown, plus `results/tables_35_runs/final_research_tables.md` (15 files total).

Original training and controlled retraining results are preserved separately. The expanded summaries contain mean and sample standard deviation across five repetitions per configuration. These are descriptive statistics, not evidence of statistical significance. The original 21-run summaries remain preserved.

- `results/random_forest_summary_5_runs.json`
- `results/neural_network_summary_5_runs.json`
- `results/dp_sgd_summary_20_runs.json`
- `results/fedavg_summary_5_runs.json`
- `results/mia_summary_35_runs.json`
- `results/privacy_accounting_verification_40_runs.json`

### 6.5 Exploratory statistical hypothesis analysis

The threshold analysis used five seed-matched observations for the designated epsilon = 1 configuration and the matched neural baseline where applicable. Two-sided exact Wilcoxon signed-rank tests and Holm adjustment were used at alpha = 0.05.

| Research question | Criterion | Observed | Descriptive outcome | Raw p | Holm p |
|---|---|---:|---|---:|---:|
| RQ2: Predictive utility | ROC-AUC retention >= 95% | 96.074344% | Met | 0.0625 | 0.1875 |
| RQ3: Privacy protection | Attack ROC-AUC <= 0.55 | 0.505634 | Met | 0.0625 | 0.1875 |
| RQ4: Computational efficiency | Training overhead <= 30% | 141.303282% | Not met | 0.0625 | 0.1875 |

Nine additional paired comparisons assessed epsilon = 1 DP-SGD against Random Forest, matched neural network and FedAvg for predictive ROC-AUC, attack ROC-AUC and training time. All nine had raw p = 0.0625 and Holm-adjusted p = 0.5625; none was statistically significant. With five nonzero pairs, the minimum attainable two-sided exact p-value is 0.0625. The analyses are exploratory, conditional on a shared fixed split, and do not establish equivalence or statistical confirmation of threshold attainment. Threshold tests and direct model comparisons are distinct.

Evidence: `results/hypothesis_analysis_35_runs.json`, `results/statistical_comparisons_35_runs.json`, and individual tables 08 and 09 in `results/tables_35_runs/`. The original combined Markdown table document contains the earlier seven tables; the two new tables are separate (nine individual tables, 19 CSV/Markdown files including the earlier combined document).

### 6.6 Supplementary efficiency and subgroup performance

S01 (matched neural network) and S02 (DP-SGD, epsilon = 1) used model seed 42 and the fixed split seed 42. These are separate exploratory runs, not additions to the five-seed original summaries.

| Metric | S01 | S02 |
|---|---:|---:|
| Training time (s) | 7.463460 | 17.687305 |
| Peak process working set (MiB) | 475.746094 | 487.171875 |
| Parameter storage (bytes) | 43,524 | 43,524 |
| Achieved epsilon | N/A | 0.992908 |
| Gender F1 gap | 0.060724 | 0.157010 |
| Age-band F1 gap | 0.045944 | 0.188022 |

Peak memory includes imports and data preparation and excludes database server memory. Parameter storage excludes optimiser states and serialisation overhead. For five FedAvg clients and ten rounds, assuming one full parameter upload and download per client per round, estimated parameter traffic is 4,352,400 bytes (4.150772 MiB); actual network traffic and protocol overhead were not measured.

Detailed subgroup counts and subgroup-level F1 scores are withheld following disclosure review. Original aggregate F1 gaps are preserved.

The minimum subgroup size was 30. S02 exhibited larger observed F1 disparities; one run per model is insufficient to establish general fairness effects or discrimination. Subgroup metrics are not formally DP and require disclosure review, including consideration of small groups and differencing risks. S02 is an additional privacy-consuming training mechanism and is not included in the 40 historical accounting reconstructions. No individual predictions or weights were saved by the supplementary script.

Evidence: `results/S01_efficiency_fairness.json`, `results/S02_efficiency_fairness.json` and `src/evaluate_efficiency_fairness.py`.

### 6.7 Extended computational efficiency and scalability evaluation

On 17 December 2026, seven representative efficiency configurations and three FedAvg scalability configurations were completed in isolated private workspaces using the reproduction database.

| Model | Training time (s) | Peak process memory (MiB) |
|---|---:|---:|
| Random Forest | 3.93 | 356.00 |
| Matched neural network | 7.49 | 473.89 |
| DP-SGD | 17.22-18.94 | 480.89-482.79 |
| FedAvg (5 clients) | 7.69 | 479.71 |

| Clients | Training time (s) | Peak memory (MiB) | Test accuracy | ROC-AUC | Estimated communication (MiB) |
|---|---:|---:|---:|---:|---:|
| 2 | 8.42 | 485.02 | 0.7084 | 0.7458 | 1.66 |
| 5 | 9.12 | 480.28 | 0.6981 | 0.7420 | 4.15 |
| 10 | 8.95 | 485.33 | 0.6783 | 0.7245 | 8.30 |

### Supplementary model storage verification

All seven representative model configurations completed isolated storage profiling. The Random Forest serialized fitted pipeline occupied 127,385,149 bytes (121.48 MiB), whereas each matched neural, DP-SGD and FedAvg model state dictionary occupied 46,293 bytes (45.21 KiB). Neural parameter storage was 43,524 bytes. Serialization was performed in memory without exporting trained weights. The serialization scopes differ and exclude optimizer state, database storage and total deployment storage. Original experiments were preserved. These additional DP-SGD runs fall outside the earlier historical accounting scope.

Evidence: [Model storage comparison](results/tables_35_runs/13_model_storage_comparison.md), [Storage comparison figure](results/figures_35_runs/10_model_storage_comparison.png) and [Phase 5 verification](compliance/logs/phase5_verification.md).

DP-SGD introduced additional computational overhead. Increasing simulated FedAvg client counts increased estimated communication requirements and reduced observed predictive performance. These single-run findings are exploratory.

The reusable profiling script passed syntax verification, ten dry-run checks and two representative runtime tests. Full execution through the reusable script remains unverified. Peak process memory excludes database server memory. Communication estimates exclude protocol overhead and are not measured network traffic. Local simulation does not establish real-world distributed scalability.

The original 35 training experiments and 35 membership inference evaluations remain unchanged. Additional DP-SGD profiling consumes privacy budget outside the original historical accounting scope. No cumulative privacy guarantee is claimed.

Evidence: results/tables_35_runs/10_peak_memory_comparison.csv, results/tables_35_runs/11_fedavg_scalability.csv, scripts/profile_case_study.py, src/train_fedavg_scalability.py, compliance/logs/efficiency_environment.md and compliance/logs/efficiency_scalability_verification.md.

## 7. Repository Structure

| Path | Content |
|---|---|
| `README.md` | Project overview and reproduction guidance |
| `requirements.txt` | Dependency specification |
| `data/` | Dataset documentation and excluded local CSV files |
| `src/` | Data preparation, training, membership evaluation and comparative analysis |
| `sql/` | Database creation, imports, feature views and integrity checks |
| `scripts/` | Dataset download, original baseline and final case study reproduction |
| `tests/` | Nine privacy control tests |
| `dataset_sha256.txt` | Seven dataset file checksums |
| `requirements-case-study-pinned.txt` | Verified Windows environment snapshot |
| `configs/` | 35 original experiment configurations and 3 supplementary scalability configurations |
| `experiments/` | Original Windows reproduction entry point |
| `results/` | Experiment results, summaries, figures and tables |
| `compliance/` | DPIA, ROPA, verification checklist, release review, tests and logs |
| `.gitignore` | Exclusion rules for secrets, data and local artefacts |

## 8. Privacy Engineering and Compliance Verification

| Requirement | Recorded outcome |
|---|---|
| PR1 — Access control | Analyst read of 23,977 records; 10/10 predefined unauthorised operations rejected using simulated restricted roles |
| PR2 — Data minimisation | Technical checks and supplementary predictor ablation passed; institutional necessity and approval remain outstanding |
| PR3 — Privacy budget | Epsilon = 0.992908 at delta = 0.000001; designated criterion passed |
| PR4 — Privacy accounting | 40/40 historical reconstructions verified; 1,200 epoch values reproduced with zero numerical error; supplementary direct step logging verified for 2/2 representative runs; historical direct step records remain unavailable |
| PR5 — Membership inference | 35 evaluations completed; all five epsilon = 1 runs met attack AUC <= 0.55 |
| PR6 — Restricted storage | Partially verified; BitLocker 100% used-space encryption with protection on; 14 dataset CSV and 49 supplementary JSON file permissions inspected; supplementary ownership verified; PostgreSQL directory permissions and service identity inspected. Complete recursive storage coverage, backup protection, strict least privilege and broader disclosure review remain outstanding. |
| PR7 — Retention and disposal | Documented; temporary recovery database and backup deletion demonstrated; secure erasure and institutional approval pending |

PostgreSQL restricted roles `mac5043_analyst` and `mac5043_unauthorised` were created in the local case study environment. The analyst was granted SELECT access to `public.day60_analyst_view`, which excludes student identifiers and original outcome categories. Permission tests used SET ROLE within an administrative session. These controls were demonstrated locally; this README does not establish that the role setup is automated or that training scripts authenticate with least privilege.

Additional technical demonstrations completed on 16 December 2026:

| Control | Verified outcome and scope |
|---|---|
| Privacy unit tests | 9/9 passed, including clipping, noise calibration, accounting progression and private training integration; also passed in a fresh environment |
| Data-subject access | 5/5 synthetic-record scenarios passed using simulated roles and row-level security; demonstration rolled back and original count preserved |
| Encryption in transit | On 20 December 2026, mandatory TLS enforcement and trusted server certificate verification passed for the local PostgreSQL TCP environment. TLS 1.3 with TLS_AES_256_GCM_SHA384 was verified using sslmode=verify-full and an explicitly trusted local self-signed certificate. Unencrypted IPv4 and IPv6 connections were rejected. Python connectivity and both research databases were verified. Existing experimental scripts retain sslmode=require; application-wide hostname verification and production certificate management remain outside the verified scope. |
| Storage encryption | BitLocker 2.0, XTS-AES 128, 100% used-space encryption with protection on; full unused-space and backup coverage not established |
| Backup and recovery | Custom-format backup restored into a separate database; 23,977 records and 23,977 unique students recovered |
| Temporary data disposal | Recovery database removed and backup file deleted; original modelling count remained 23,977; ordinary deletion, not secure erasure |

Evidence includes `tests/test_privacy_controls.py`, `compliance/logs/privacy_control_tests.xml` (hostname removed), `compliance/tests/verify_data_subject_access.sql`, and `compliance/logs/data_subject_access_verification.txt`. TLS, storage and recovery terminal or screenshot evidence should be retained locally or in the report after redaction. These demonstrations are not evidence of full operational legal compliance.

The original setup verification on 2 December 2026 reported 39 passed checks and zero failures. Its historical evidence is in `compliance/logs/setup_verification.txt`. The original check can be invoked with:

```cmd
powershell -ExecutionPolicy Bypass -File compliance\tests\verify_setup.ps1
```

This historical check is not a substitute for the final privacy acceptance criteria.

See [DPIA](compliance/DPIA.md), [ROPA](compliance/ROPA.md), [verification checklist](compliance/verification_checklist.md) and [privacy release review](compliance/privacy_release_review.md). The Malaysian PDPA and its 2024 amendment provide the local assessment context; GDPR is a comparative framework subject to applicability. The research prototype does not establish legal compliance or institutional approval.

## 9. Current Limitations and Release Status

- DP accounting is per training mechanism under the fixed-partition and student-level assumptions. Cumulative release accounting and preprocessing assumptions require separate assessment. Secure randomness was disabled for experimentation.
- Empirical membership inference covers one loss-based attack and five model seeds. Aggregate attack metrics are not themselves formally DP releases.
- FedAvg is a local simulation without formal DP or secure aggregation; timings exclude real network costs.
- Restricted-role tests do not establish independent authentication or least-privilege training. TLS encryption and basic backup recovery were demonstrated. Mandatory TLS enforcement and local trusted certificate verification passed. Application-wide certificate validation, complete storage protection and production recovery coverage remain outstanding.
- Retention procedures are documented and temporary recovery artefacts were deleted. Secure erasure, operational retention enforcement and institutional approval remain pending.
- Predictor necessity, lawful processing and human oversight require assessment before deployment. Synthetic access tests do not cover all data-subject rights. Exploratory subgroup evaluation revealed larger F1 gaps for S02; broader fairness assessment remains pending.
- Clean-environment installation and nine unit tests passed; database-to-results reproduction was completed with corrective intervention and manual resumption on 17 December 2026. The expanded 15-stage workflow subsequently completed on 20 December 2026. Later computational profiling table integration passed targeted runtime verification, and the integrated 15-stage reproduction subsequently completed successfully. Exact DP-SGD results may vary because independent sampling and noise seeds were not recorded. The supplementary DP run adds privacy expenditure; no cumulative release guarantee is claimed.
- Raw student data, individual predictions, membership scores, credentials, trained weights and individual client updates are excluded from the proposed public release. Source code, figures, tables and aggregate results remain conditional on final disclosure review and applicable institutional requirements.

**Public release is not authorised by this README.** Review the candidate files and applicable requirements before pushing or distributing them. No production deployment or institutional approval is claimed.

## 10. References

1. Kuzilek, J., Hlosta, M., and Zdrahal, Z. (2017). Open University Learning Analytics dataset. *Scientific Data*, 4, 170171. https://doi.org/10.1038/sdata.2017.171
2. UCI Machine Learning Repository. Open University Learning Analytics dataset. https://archive.ics.uci.edu/dataset/349/open+university+learning+analytics+dataset
3. National Institute of Standards and Technology (2025). *Guidelines for Evaluating Differential Privacy Guarantees*. NIST SP 800-226. https://doi.org/10.6028/NIST.SP.800-226

## Supplementary Low-FPR Membership Inference Evaluation

On 19 December 2026, 35 supplementary controlled-retraining evaluations were completed across seven configurations and five model seeds. The evaluation recorded attack ROC-AUC, TPR at 1% FPR and TPR at 0.1% FPR. Random Forest recorded the highest mean TPR at 1% FPR (4.303586%), compared with 1.095357% for the matched Neural Network, 0.922991-1.073116% for DP-SGD and 1.023075% for FedAvg.

The supplementary implementation preserves the original shared membership inference module and executes experiments in an isolated private workspace using the reproduction database. The original 35 training and 35 membership inference results remain unchanged.

Execution: python scripts/evaluate_low_fpr.py

Verification: python src/membership_inference_low_fpr.py

Summary generation: python src/summarise_mia_low_fpr.py --results-dir followed by the private supplementary results directory.

Evidence: compliance/logs/phase4_verification.md, results/mia_low_fpr_summary.json, results/tables_35_runs/12_membership_inference_low_fpr.md and results/figures_35_runs/09_membership_inference_low_fpr.png.

Low-FPR results are empirical and do not establish formal privacy. The additional DP-SGD retraining is outside the earlier 40-run accounting reconstruction. No cumulative privacy guarantee is claimed.

## Supplementary Phase 6 Storage and TLS Evidence

Verification date: 20 December 2026.

Partially verified; BitLocker 100% used-space encryption with protection on; 14 dataset CSV and 49 supplementary JSON file permissions inspected; supplementary ownership verified; PostgreSQL directory permissions and service identity inspected. Complete recursive storage coverage, backup protection, strict least privilege and broader disclosure review remain outstanding.

On 20 December 2026, mandatory TLS enforcement and trusted server certificate verification passed for the local PostgreSQL TCP environment. TLS 1.3 with TLS_AES_256_GCM_SHA384 was verified using sslmode=verify-full and an explicitly trusted local self-signed certificate. Unencrypted IPv4 and IPv6 connections were rejected. Python connectivity and both research databases were verified. Existing experimental scripts retain sslmode=require; application-wide hostname verification and production certificate management remain outside the verified scope.

Updated storage and TLS verification evidence: compliance/logs/storage_tls_verification.md.

The targeted repository filename checks do not constitute an exhaustive historical content or credential disclosure audit.

No full operational legal compliance, cumulative privacy guarantee or production readiness is claimed.

Phase 6 privacy compliance and security verification evidence, including mandatory local TCP TLS enforcement, trusted certificate verification and remaining limitations, is documented in [Phase 6 verification](compliance/logs/phase6_verification.md).

Phase 7 reproduction and final supplementary verification evidence, including the 140-file historical integrity manifest and targeted verification of computational profiling Tables 10 and 11, is documented in [Phase 7 verification](compliance/logs/phase7_verification.md).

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
[Data minimisation verification](compliance/logs/data_minimisation_verification.md).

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
[Direct privacy accounting verification](compliance/logs/direct_privacy_accounting_verification.md).

## PR6 Supplementary Verification Update - 21 December 2026

Restricted training authentication, 11 negative read tests, 10 modification privilege checks, three representative runs, trusted TLS, targeted reproduction integration and 336 selected storage ACL inspections passed with zero unresolved ACL exceptions. PR6 passed within the defined local technical verification scope. Comprehensive production security and institutional compliance remain outside the verified scope. The integrated 15-stage reproduction completed on 22 December 2026 with exit code 0 and independent verification of all 143 evidence files.

Evidence: compliance/logs/restricted_training_verification.md

## PR7 Supplementary Verification Update - 21 December 2026

Synthetic retention eligibility passed 7/7 scenarios, dry-run preservation passed 7/7 checks, controlled disposal passed 2/2 checks and protected file integrity passed 5/5 checks. Temporary synthetic workspace cleanup was verified. Existing research files and databases were not modified. PR7 passed within the defined supplementary synthetic technical scope. Institutional approval, operational retention enforcement, actual duplicate dataset disposal and secure erasure remain outstanding.

Evidence: compliance/logs/retention_disposal_verification.md

## Final Database and Reproduction Verification

The integrated 15-stage reproduction completed on 22 December 2026 with exit code 0 and independent verification of all 143 evidence files.

FR3 independent SQL retrieval, NFR5 transaction reliability, NFR6 backup recovery and NFR7 database performance were verified separately. See [database verification evidence](compliance/logs/database_nonfunctional_verification.md) and [reproduction verification](compliance/logs/reproduction_verification.md). Original experimental results remain preserved. Full operational legal compliance is not established.

## Generative AI Declaration

ChatGPT was used for brainstorming, code assistance, debugging, verification procedures and language refinement. The student remains responsible for the implementation, verification of experimental results, interpretation of findings and academic integrity of the submitted work.
