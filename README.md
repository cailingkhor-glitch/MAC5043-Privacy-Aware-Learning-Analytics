# Privacy-Aware Learning Analytics Data Management Framework

## MAC5043 — Data Management and Privacy Engineering

Final Case Study — extension of Assignment 2: Tools, Roadmap and Compliance Plan

## 1\. Project Overview

This research evaluates a privacy-aware learning analytics framework for identifying students at risk of academic failure or withdrawal using information available by Day 60. It integrates relational data management, data minimisation, machine learning, differential privacy, simulated federated learning and empirical membership inference evaluation.

The objective is to examine predictive utility, privacy leakage and computational efficiency, rather than to maximise prediction accuracy alone. The prototype supports research and human decision-making; it is not a production student intervention system.

## 2\. Prerequisites

* Windows with Command Prompt (CMD) and PowerShell 5.1.
* Python 3.13.5 and PostgreSQL 17.12 (experimental environment).
* Git and a local Python virtual environment.
* Python dependencies used by the implementation: pandas, NumPy, psycopg, scikit-learn, PyTorch, Opacus, Flower, Matplotlib and joblib, as applicable.
* Matplotlib 3.11.2 and Flower 1.46.0 were reported in the completed experimental outputs.
* Internet access if dependencies or the dataset must be downloaded.

Consult `requirements.txt` for pinned dependencies. Verify that it covers the full case study before attempting a fresh installation; the original baseline setup alone is not evidence of complete end-to-end reproducibility.

## 3\. Dataset and Data Preparation

Open University Learning Analytics Dataset (OULAD), provided by The Open University, United Kingdom.

* Source: https://archive.ics.uci.edu/dataset/349/open+university+learning+analytics+dataset
* Licence: Creative Commons Attribution 4.0 International (CC BY 4.0).
* Dataset documentation: `data/README.md`.

The local database used for the final case study is `mac5043\\\\\\\_oulad\\\\\\\_case\\\\\\\_study`. SQL views select one eligible module-presentation record per student and aggregate VLE activity from Day 0 through Day 60. Fail and Withdrawn are mapped to the at-risk label; Pass and Distinction are mapped to the other class.

|Dataset characteristic|Value|
|-|-:|
|Selected unique students|23,977|
|Training records|16,783|
|Validation records|3,597|
|Testing records|3,597|
|Original predictors|16|
|Encoded neural network input dimensions|136|
|Fixed split seed|42|

Student identifiers and original final outcomes are excluded from predictors. SQL runtime checks reported zero duplicate students, missing or invalid labels, selected observation-window inconsistencies and relational integrity violations. Preprocessing reported no overlapping split records or missing/infinite features. Predictor necessity, including disability-related attributes, remains subject to separate assessment.

Raw data, credentials and local trained model artefacts are excluded from the proposed release.

## 4\. Setup and Reproduction

### 4.1 Original baseline reproduction

From the project root, the original Assignment 2 workflow is:

```cmd
powershell -ExecutionPolicy Bypass -File experiments\\\\\\\\run\\\\\\\_all.ps1
```

The original workflow prepares dependencies and data, creates a separate PostgreSQL reproduction database and runs the Random Forest baseline. It is designed not to overwrite an existing `mac5043\\\\\\\_oulad\\\\\\\_repro` database. The original reproduction script is `scripts/reproduce.ps1`.

Configuration inspection without running the baseline:

```cmd
powershell -ExecutionPolicy Bypass -File experiments\\\\\\\\run\\\\\\\_all.ps1 -CheckOnly
```

These commands are retained from the original README. They have not been verified as a complete final-case-study automation pipeline. Review their contents before execution.

### 4.2 Final case study workflow

Use the existing case study database, local dataset and compatible Python environment. In CMD, from the repository root, activate the virtual environment at its actual location. For a conventional repository-local environment:

```cmd
.venv\\\\\\\\Scripts\\\\\\\\activate.bat
```

If the environment is stored elsewhere, use its actual activation path. Enter PostgreSQL credentials through the runtime prompt or the supported environment configuration; never commit credentials.

Shared neural preprocessing verification:

```cmd
python -u src\\\\\\\\prepare\\\\\\\_neural\\\\\\\_data.py
```

The original training entry points are `train\\\\\\\_random\\\\\\\_forest.py`, `train\\\\\\\_neural\\\\\\\_network.py`, `train\\\\\\\_dp\\\\\\\_sgd.py` and `train\\\\\\\_fedavg.py` in `src/`. Inspect their arguments and configuration requirements before rerunning. The corresponding `summarise\\\\\\\_\\\\\\\*.py` scripts produce original training summaries. Preserve existing results before rerunning experiments, since output filenames may be reused.

Membership inference controlled retraining entry points include:

```cmd
python src\\\\\\\\evaluate\\\\\\\_mia\\\\\\\_random\\\\\\\_forest.py --help
python src\\\\\\\\evaluate\\\\\\\_mia\\\\\\\_neural\\\\\\\_network.py --help
python src\\\\\\\\evaluate\\\\\\\_mia\\\\\\\_dp\\\\\\\_sgd.py --help
python src\\\\\\\\evaluate\\\\\\\_mia\\\\\\\_fedavg.py --help
```

Use the appropriate experiment IDs in Section 5 with the supported command-line arguments. For example, the following commands were used in the final case study:

```cmd
python src\\\\\\\\evaluate\\\\\\\_mia\\\\\\\_dp\\\\\\\_sgd.py --run-id E15
python src\\\\\\\\evaluate\\\\\\\_mia\\\\\\\_fedavg.py --run-id E19
```

Do not rerun training merely to regenerate tables or figures. With the saved results available, run the following analysis scripts in sequence:

```cmd
python src\\\\\\\\summarise\\\\\\\_mia.py
python src\\\\\\\\compare\\\\\\\_results.py
python src\\\\\\\\generate\\\\\\\_figures.py
python src\\\\\\\\generate\\\\\\\_tables.py
```

These four analysis commands completed successfully in the existing case study environment. A fresh end-to-end reconstruction of the entire final pipeline has not been independently verified.

## 5\. Experiment Configurations

|Experiment IDs|Method|Privacy setting|Execution status|
|-|-|-|-|
|E01–E03|Random Forest|Non-private|Completed|
|E04–E06|Matched Neural Network|Non-private|Completed|
|E07–E09|DP-SGD|Epsilon = 1|Completed|
|E10–E12|DP-SGD|Epsilon = 3|Completed|
|E13–E15|DP-SGD|Epsilon = 5|Completed|
|E16–E18|DP-SGD|Epsilon = 10|Completed|
|E19–E21|FedAvg|No formal differential privacy|Completed|

There are 21 original training runs and 21 membership inference evaluations using controlled retraining, covering seven configurations and three model seeds (42, 43 and 44). Split and attack sampling seeds are fixed at 42. Execution status is based on recorded results; some configuration metadata may still say `Planned` and should be reconciled separately.

Matched neural architectures use 136–64–32–1 units, Adam, learning rate 0.001 and batch size 256. Central neural training uses 30 epochs. DP-SGD uses RDP accounting, Poisson sampling, maximum gradient norm 1.0 and delta = 0.000001. FedAvg uses five simulated clients, ten communication rounds, three local epochs per round, full participation and sample-weighted aggregation with a balanced IID-approximation partition.

## 6\. Experimental Results

### 6.1 Original training performance

Mean test results across three model seeds. Training times refer to the original local experiments.

|Configuration|Accuracy|ROC-AUC|F1|Recall|Training (s)|
|-|-:|-:|-:|-:|-:|
|Random Forest|0.711148|0.762608|0.616843|0.573224|3.870|
|Matched Neural Network|0.697526|0.746825|0.595001|0.547864|7.314|
|DP-SGD (epsilon = 1)|0.670744|0.716536|0.451858|0.335390|18.324|
|DP-SGD (epsilon = 3)|0.688537|0.734488|0.562398|0.493489|17.435|
|DP-SGD (epsilon = 5)|0.691873|0.735222|0.571345|0.506283|18.054|
|DP-SGD (epsilon = 10)|0.692336|0.736531|0.572294|0.507882|17.721|
|FedAvg|0.696692|0.742170|0.580915|0.518849|7.558|

### 6.2 Privacy–utility comparison from controlled retraining

Predictive and attack metrics in this table come from the same Phase 7 controlled retraining runs, not a mixture of original and retraining results.

|Configuration|Predictive ROC-AUC|F1|Attack ROC-AUC|Attack SD|
|-|-:|-:|-:|-:|
|Random Forest|0.762608|0.616843|0.872826|0.001012|
|Matched Neural Network|0.746825|0.595001|0.519821|0.003535|
|DP-SGD (epsilon = 1)|0.716007|0.488769|0.505601|0.000267|
|DP-SGD (epsilon = 3)|0.734074|0.570709|0.505427|0.000440|
|DP-SGD (epsilon = 5)|0.735577|0.576627|0.505120|0.000638|
|DP-SGD (epsilon = 10)|0.736644|0.571738|0.505612|0.000290|
|FedAvg|0.742170|0.580915|0.506901|0.000894|

The loss-based attack uses 3,597 member and 3,597 non-member records per evaluation. Random Forest has the highest predictive ROC-AUC but also the highest observed attack ROC-AUC. DP-SGD and FedAvg produce near-chance attack discrimination under this particular attack. This does not establish immunity against other attacks or a formal DP guarantee for FedAvg.

### 6.3 Differential privacy accounting

|Target epsilon|Achieved epsilon|Noise multiplier|
|-:|-:|-:|
|1|0.992908|3.203125|
|3|2.994534|1.347656|
|5|4.996318|1.003418|
|10|9.998779|0.746155|

All 24 original and retraining DP-SGD accounting files were retrospectively checked, reproducing 720 recorded epoch accounting values and 1,980 reconstructed steps per run. Steps were reconstructed from recorded settings, not directly logged during historical training. These budgets apply per mechanism under the stated assumptions, not cumulatively to all experiments or releases.

### 6.4 Research outputs

* `results/comparative\\\\\\\_summary.json` and `results/comparative\\\\\\\_results.csv`.
* Eight PNG figures in `results/figures/` (300 DPI): predictive performance, membership inference, epsilon versus utility, privacy–utility trade-off, training time, FedAvg convergence, privacy budget and utility retention.
* Seven comparative research tables in CSV and Markdown, plus `results/tables/final\\\\\\\_research\\\\\\\_tables.md` (15 files total).

Original training and controlled retraining results are preserved separately. Original summary files contain additional metrics and variability information.

## 7\. Repository Structure

|Path|Content|
|-|-|
|`README.md`|Project overview and reproduction guidance|
|`requirements.txt`|Dependency specification|
|`data/`|Dataset documentation and excluded local CSV files|
|`src/`|Data preparation, training, membership evaluation and comparative analysis|
|`sql/`|Database creation, imports, feature views and integrity checks|
|`scripts/`|Dataset download and original baseline reproduction|
|`configs/`|21 experiment configurations|
|`experiments/`|Original Windows reproduction entry point|
|`results/`|Experiment results, summaries, figures and tables|
|`compliance/`|DPIA, ROPA, verification checklist, release review, tests and logs|
|`.gitignore`|Exclusion rules for secrets, data and local artefacts|

## 8\. Privacy Engineering and Compliance Verification

|Requirement|Recorded outcome|
|-|-|
|PR1 — Access control|Analyst read of 23,977 records; 10/10 predefined unauthorised operations rejected using simulated restricted roles|
|PR2 — Data minimisation|Technical checks passed; predictor necessity and approval pending|
|PR3 — Privacy budget|Epsilon = 0.992908 at delta = 0.000001; designated criterion passed|
|PR4 — Privacy accounting|24/24 reconstructions verified; direct historical step logging absent|
|PR5 — Membership inference|21 evaluations completed; all three epsilon = 1 runs met attack AUC <= 0.55|
|PR6 — Restricted storage|Partially verified; directory ACL and Git exclusions reviewed|
|PR7 — Retention and disposal|Documented; operational verification and approval pending|

PostgreSQL restricted roles `mac5043\\\\\\\_analyst` and `mac5043\\\\\\\_unauthorised` were created in the local case study environment. The analyst was granted SELECT access to `public.day60\\\\\\\_analyst\\\\\\\_view`, which excludes student identifiers and original outcome categories. Permission tests used SET ROLE within an administrative session. These controls were demonstrated locally; this README does not establish that the role setup is automated or that training scripts authenticate with least privilege.

The original setup verification on 2 December 2026 reported 39 passed checks and zero failures. Its historical evidence is in `compliance/logs/setup\\\\\\\_verification.txt`. The original check can be invoked with:

```cmd
powershell -ExecutionPolicy Bypass -File compliance\\\\\\\\tests\\\\\\\\verify\\\\\\\_setup.ps1
```

This historical check is not a substitute for the final privacy acceptance criteria.

See [DPIA](compliance/DPIA.md), [ROPA](compliance/ROPA.md), [verification checklist](compliance/verification_checklist.md) and [privacy release review](compliance/privacy_release_review.md). The Malaysian PDPA and its 2024 amendment provide the local assessment context; GDPR is a comparative framework subject to applicability. The research prototype does not establish legal compliance or institutional approval.

## 9\. Current Limitations and Release Status

* DP accounting is per training mechanism under the fixed-partition and student-level assumptions. Cumulative release accounting and preprocessing assumptions require separate assessment. Secure randomness was disabled for experimentation.
* Empirical membership inference covers one loss-based attack and three model seeds. Aggregate attack metrics are not themselves formally DP releases.
* FedAvg is a local simulation without formal DP or secure aggregation; timings exclude real network costs.
* Restricted-role tests do not establish independent authentication or production security. File-level, model storage, database storage, encryption and backup recovery checks remain incomplete.
* Retention and disposal procedures are proposed; actual disposal and institutional approval are pending.
* Predictor necessity, fairness, subgroup evaluation, lawful processing and human oversight require additional assessment before deployment.
* Full fresh-environment reproduction, dependency completeness and configuration status metadata require final review.
* Raw student data, individual predictions, membership scores, credentials, trained weights and individual client updates are excluded from the proposed public release. Source code, figures, tables and aggregate results remain conditional on final disclosure review and applicable institutional requirements.

**Public release is not authorised by this README.** Review the candidate files and applicable requirements before pushing or distributing them. No production deployment or institutional approval is claimed.

## 10\. References

1. Kuzilek, J., Hlosta, M., and Zdrahal, Z. (2017). Open University Learning Analytics dataset. *Scientific Data*, 4, 170171. https://doi.org/10.1038/sdata.2017.171
2. UCI Machine Learning Repository. Open University Learning Analytics dataset. https://archive.ics.uci.edu/dataset/349/open+university+learning+analytics+dataset
3. National Institute of Standards and Technology (2025). *Guidelines for Evaluating Differential Privacy Guarantees*. NIST SP 800-226. https://doi.org/10.6028/NIST.SP.800-226

# Privacy-Aware Learning Analytics Data Management Framework

## MAC5043 — Data Management and Privacy Engineering

Final Case Study — extension of Assignment 2: Tools, Roadmap and Compliance Plan

## 1\. Project Overview

This research evaluates a privacy-aware learning analytics framework for identifying students at risk of academic failure or withdrawal using information available by Day 60. It integrates relational data management, data minimisation, machine learning, differential privacy, simulated federated learning and empirical membership inference evaluation.

The objective is to examine predictive utility, privacy leakage and computational efficiency, rather than to maximise prediction accuracy alone. The prototype supports research and human decision-making; it is not a production student intervention system.

## 2\. Prerequisites

* Windows with Command Prompt (CMD) and PowerShell 5.1.
* Python 3.13.5 and PostgreSQL 17.12 (experimental environment).
* Git and a local Python virtual environment.
* Python dependencies used by the implementation: pandas, NumPy, psycopg, scikit-learn, PyTorch, Opacus, Flower, Matplotlib and joblib, as applicable.
* Matplotlib 3.11.2 and Flower 1.46.0 were reported in the completed experimental outputs.
* Internet access if dependencies or the dataset must be downloaded.

Consult `requirements.txt` for pinned dependencies. Verify that it covers the full case study before attempting a fresh installation; the original baseline setup alone is not evidence of complete end-to-end reproducibility.

## 3\. Dataset and Data Preparation

Open University Learning Analytics Dataset (OULAD), provided by The Open University, United Kingdom.

* Source: https://archive.ics.uci.edu/dataset/349/open+university+learning+analytics+dataset
* Licence: Creative Commons Attribution 4.0 International (CC BY 4.0).
* Dataset documentation: `data/README.md`.

The local database used for the final case study is `mac5043\\\\\\\_oulad\\\\\\\_case\\\\\\\_study`. SQL views select one eligible module-presentation record per student and aggregate VLE activity from Day 0 through Day 60. Fail and Withdrawn are mapped to the at-risk label; Pass and Distinction are mapped to the other class.

|Dataset characteristic|Value|
|-|-:|
|Selected unique students|23,977|
|Training records|16,783|
|Validation records|3,597|
|Testing records|3,597|
|Original predictors|16|
|Encoded neural network input dimensions|136|
|Fixed split seed|42|

Student identifiers and original final outcomes are excluded from predictors. SQL runtime checks reported zero duplicate students, missing or invalid labels, selected observation-window inconsistencies and relational integrity violations. Preprocessing reported no overlapping split records or missing/infinite features. Predictor necessity, including disability-related attributes, remains subject to separate assessment.

Raw data, credentials and local trained model artefacts are excluded from the proposed release.

## 4\. Setup and Reproduction

### 4.1 Original baseline reproduction

From the project root, the original Assignment 2 workflow is:

```cmd
powershell -ExecutionPolicy Bypass -File experiments\\\\\\\\run\\\\\\\_all.ps1
```

The original workflow prepares dependencies and data, creates a separate PostgreSQL reproduction database and runs the Random Forest baseline. It is designed not to overwrite an existing `mac5043\\\\\\\_oulad\\\\\\\_repro` database. The original reproduction script is `scripts/reproduce.ps1`.

Configuration inspection without running the baseline:

```cmd
powershell -ExecutionPolicy Bypass -File experiments\\\\\\\\run\\\\\\\_all.ps1 -CheckOnly
```

These commands are retained from the original README. They have not been verified as a complete final-case-study automation pipeline. Review their contents before execution.

### 4.2 Final case study workflow

Use the existing case study database, local dataset and compatible Python environment. In CMD, from the repository root, activate the virtual environment at its actual location. For a conventional repository-local environment:

```cmd
.venv\\\\\\\\Scripts\\\\\\\\activate.bat
```

If the environment is stored elsewhere, use its actual activation path. Enter PostgreSQL credentials through the runtime prompt or the supported environment configuration; never commit credentials.

Shared neural preprocessing verification:

```cmd
python -u src\\\\\\\\prepare\\\\\\\_neural\\\\\\\_data.py
```

The original training entry points are `train\\\\\\\_random\\\\\\\_forest.py`, `train\\\\\\\_neural\\\\\\\_network.py`, `train\\\\\\\_dp\\\\\\\_sgd.py` and `train\\\\\\\_fedavg.py` in `src/`. Inspect their arguments and configuration requirements before rerunning. The corresponding `summarise\\\\\\\_\\\\\\\*.py` scripts produce original training summaries. Preserve existing results before rerunning experiments, since output filenames may be reused.

Membership inference controlled retraining entry points include:

```cmd
python src\\\\\\\\evaluate\\\\\\\_mia\\\\\\\_random\\\\\\\_forest.py --help
python src\\\\\\\\evaluate\\\\\\\_mia\\\\\\\_neural\\\\\\\_network.py --help
python src\\\\\\\\evaluate\\\\\\\_mia\\\\\\\_dp\\\\\\\_sgd.py --help
python src\\\\\\\\evaluate\\\\\\\_mia\\\\\\\_fedavg.py --help
```

Use the appropriate experiment IDs in Section 5 with the supported command-line arguments. For example, the following commands were used in the final case study:

```cmd
python src\\\\\\\\evaluate\\\\\\\_mia\\\\\\\_dp\\\\\\\_sgd.py --run-id E15
python src\\\\\\\\evaluate\\\\\\\_mia\\\\\\\_fedavg.py --run-id E19
```

Do not rerun training merely to regenerate tables or figures. With the saved results available, run the following analysis scripts in sequence:

```cmd
python src\\\\\\\\summarise\\\\\\\_mia.py
python src\\\\\\\\compare\\\\\\\_results.py
python src\\\\\\\\generate\\\\\\\_figures.py
python src\\\\\\\\generate\\\\\\\_tables.py
```

These four analysis commands completed successfully in the existing case study environment. A fresh end-to-end reconstruction of the entire final pipeline has not been independently verified.

## 5\. Experiment Configurations

|Experiment IDs|Method|Privacy setting|Execution status|
|-|-|-|-|
|E01–E03|Random Forest|Non-private|Completed|
|E04–E06|Matched Neural Network|Non-private|Completed|
|E07–E09|DP-SGD|Epsilon = 1|Completed|
|E10–E12|DP-SGD|Epsilon = 3|Completed|
|E13–E15|DP-SGD|Epsilon = 5|Completed|
|E16–E18|DP-SGD|Epsilon = 10|Completed|
|E19–E21|FedAvg|No formal differential privacy|Completed|

There are 21 original training runs and 21 membership inference evaluations using controlled retraining, covering seven configurations and three model seeds (42, 43 and 44). Split and attack sampling seeds are fixed at 42. Execution status is based on recorded results; some configuration metadata may still say `Planned` and should be reconciled separately.

Matched neural architectures use 136–64–32–1 units, Adam, learning rate 0.001 and batch size 256. Central neural training uses 30 epochs. DP-SGD uses RDP accounting, Poisson sampling, maximum gradient norm 1.0 and delta = 0.000001. FedAvg uses five simulated clients, ten communication rounds, three local epochs per round, full participation and sample-weighted aggregation with a balanced IID-approximation partition.

## 6\. Experimental Results

### 6.1 Original training performance

Mean test results across three model seeds. Training times refer to the original local experiments.

|Configuration|Accuracy|ROC-AUC|F1|Recall|Training (s)|
|-|-:|-:|-:|-:|-:|
|Random Forest|0.711148|0.762608|0.616843|0.573224|3.870|
|Matched Neural Network|0.697526|0.746825|0.595001|0.547864|7.314|
|DP-SGD (epsilon = 1)|0.670744|0.716536|0.451858|0.335390|18.324|
|DP-SGD (epsilon = 3)|0.688537|0.734488|0.562398|0.493489|17.435|
|DP-SGD (epsilon = 5)|0.691873|0.735222|0.571345|0.506283|18.054|
|DP-SGD (epsilon = 10)|0.692336|0.736531|0.572294|0.507882|17.721|
|FedAvg|0.696692|0.742170|0.580915|0.518849|7.558|

### 6.2 Privacy–utility comparison from controlled retraining

Predictive and attack metrics in this table come from the same Phase 7 controlled retraining runs, not a mixture of original and retraining results.

|Configuration|Predictive ROC-AUC|F1|Attack ROC-AUC|Attack SD|
|-|-:|-:|-:|-:|
|Random Forest|0.762608|0.616843|0.872826|0.001012|
|Matched Neural Network|0.746825|0.595001|0.519821|0.003535|
|DP-SGD (epsilon = 1)|0.716007|0.488769|0.505601|0.000267|
|DP-SGD (epsilon = 3)|0.734074|0.570709|0.505427|0.000440|
|DP-SGD (epsilon = 5)|0.735577|0.576627|0.505120|0.000638|
|DP-SGD (epsilon = 10)|0.736644|0.571738|0.505612|0.000290|
|FedAvg|0.742170|0.580915|0.506901|0.000894|

The loss-based attack uses 3,597 member and 3,597 non-member records per evaluation. Random Forest has the highest predictive ROC-AUC but also the highest observed attack ROC-AUC. DP-SGD and FedAvg produce near-chance attack discrimination under this particular attack. This does not establish immunity against other attacks or a formal DP guarantee for FedAvg.

### 6.3 Differential privacy accounting

|Target epsilon|Achieved epsilon|Noise multiplier|
|-:|-:|-:|
|1|0.992908|3.203125|
|3|2.994534|1.347656|
|5|4.996318|1.003418|
|10|9.998779|0.746155|

All 24 original and retraining DP-SGD accounting files were retrospectively checked, reproducing 720 recorded epoch accounting values and 1,980 reconstructed steps per run. Steps were reconstructed from recorded settings, not directly logged during historical training. These budgets apply per mechanism under the stated assumptions, not cumulatively to all experiments or releases.

### 6.4 Research outputs

* `results/comparative\\\\\\\_summary.json` and `results/comparative\\\\\\\_results.csv`.
* Eight PNG figures in `results/figures/` (300 DPI): predictive performance, membership inference, epsilon versus utility, privacy–utility trade-off, training time, FedAvg convergence, privacy budget and utility retention.
* Seven comparative research tables in CSV and Markdown, plus `results/tables/final\\\\\\\_research\\\\\\\_tables.md` (15 files total).

Original training and controlled retraining results are preserved separately. Original summary files contain additional metrics and variability information.

## 7\. Repository Structure

|Path|Content|
|-|-|
|`README.md`|Project overview and reproduction guidance|
|`requirements.txt`|Dependency specification|
|`data/`|Dataset documentation and excluded local CSV files|
|`src/`|Data preparation, training, membership evaluation and comparative analysis|
|`sql/`|Database creation, imports, feature views and integrity checks|
|`scripts/`|Dataset download and original baseline reproduction|
|`configs/`|21 experiment configurations|
|`experiments/`|Original Windows reproduction entry point|
|`results/`|Experiment results, summaries, figures and tables|
|`compliance/`|DPIA, ROPA, verification checklist, release review, tests and logs|
|`.gitignore`|Exclusion rules for secrets, data and local artefacts|

## 8\. Privacy Engineering and Compliance Verification

|Requirement|Recorded outcome|
|-|-|
|PR1 — Access control|Analyst read of 23,977 records; 10/10 predefined unauthorised operations rejected using simulated restricted roles|
|PR2 — Data minimisation|Technical checks passed; predictor necessity and approval pending|
|PR3 — Privacy budget|Epsilon = 0.992908 at delta = 0.000001; designated criterion passed|
|PR4 — Privacy accounting|24/24 reconstructions verified; direct historical step logging absent|
|PR5 — Membership inference|21 evaluations completed; all three epsilon = 1 runs met attack AUC <= 0.55|
|PR6 — Restricted storage|Partially verified; directory ACL and Git exclusions reviewed|
|PR7 — Retention and disposal|Documented; operational verification and approval pending|

PostgreSQL restricted roles `mac5043\\\\\\\_analyst` and `mac5043\\\\\\\_unauthorised` were created in the local case study environment. The analyst was granted SELECT access to `public.day60\\\\\\\_analyst\\\\\\\_view`, which excludes student identifiers and original outcome categories. Permission tests used SET ROLE within an administrative session. These controls were demonstrated locally; this README does not establish that the role setup is automated or that training scripts authenticate with least privilege.

The original setup verification on 2 December 2026 reported 39 passed checks and zero failures. Its historical evidence is in `compliance/logs/setup\\\\\\\_verification.txt`. The original check can be invoked with:

```cmd
powershell -ExecutionPolicy Bypass -File compliance\\\\\\\\tests\\\\\\\\verify\\\\\\\_setup.ps1
```

This historical check is not a substitute for the final privacy acceptance criteria.

See [DPIA](compliance/DPIA.md), [ROPA](compliance/ROPA.md), [verification checklist](compliance/verification_checklist.md) and [privacy release review](compliance/privacy_release_review.md). The Malaysian PDPA and its 2024 amendment provide the local assessment context; GDPR is a comparative framework subject to applicability. The research prototype does not establish legal compliance or institutional approval.

## 9\. Current Limitations and Release Status

* DP accounting is per training mechanism under the fixed-partition and student-level assumptions. Cumulative release accounting and preprocessing assumptions require separate assessment. Secure randomness was disabled for experimentation.
* Empirical membership inference covers one loss-based attack and three model seeds. Aggregate attack metrics are not themselves formally DP releases.
* FedAvg is a local simulation without formal DP or secure aggregation; timings exclude real network costs.
* Restricted-role tests do not establish independent authentication or production security. File-level, model storage, database storage, encryption and backup recovery checks remain incomplete.
* Retention and disposal procedures are proposed; actual disposal and institutional approval are pending.
* Predictor necessity, fairness, subgroup evaluation, lawful processing and human oversight require additional assessment before deployment.
* Full fresh-environment reproduction, dependency completeness and configuration status metadata require final review.
* Raw student data, individual predictions, membership scores, credentials, trained weights and individual client updates are excluded from the proposed public release. Source code, figures, tables and aggregate results remain conditional on final disclosure review and applicable institutional requirements.

**Public release is not authorised by this README.** Review the candidate files and applicable requirements before pushing or distributing them. No production deployment or institutional approval is claimed.

## 10\. References

1. Kuzilek, J., Hlosta, M., and Zdrahal, Z. (2017). Open University Learning Analytics dataset. *Scientific Data*, 4, 170171. https://doi.org/10.1038/sdata.2017.171
2. UCI Machine Learning Repository. Open University Learning Analytics dataset. https://archive.ics.uci.edu/dataset/349/open+university+learning+analytics+dataset
3. National Institute of Standards and Technology (2025). *Guidelines for Evaluating Differential Privacy Guarantees*. NIST SP 800-226. https://doi.org/10.6028/NIST.SP.800-226



\## Generative AI Declaration



ChatGPT was used for brainstorming, code assistance, debugging,

verification procedures and language refinement. The student

remains responsible for the implementation, verification of

experimental results, interpretation of findings and academic

integrity of the submitted work.

