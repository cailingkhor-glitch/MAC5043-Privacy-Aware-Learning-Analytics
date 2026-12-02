\# Privacy-Aware Learning Analytics Data Management Framework



\## MAC5043 – Data Management and Privacy Engineering



Assignment 2: Tools, Roadmap and Compliance Plan



\## 1. Project Overview



This research investigates a privacy-aware learning analytics framework for identifying students at risk of academic failure or withdrawal.



The framework integrates relational data management, privacy-aware feature preparation, machine learning and privacy-enhancing technologies. Evaluation focuses on predictive utility, empirical privacy leakage and computational efficiency.



\## 2. Prerequisites



\- Windows PowerShell 5.1

\- Python 3.13.5

\- PostgreSQL 17.12

\- Git

\- Internet access if the dataset or Python dependencies need to be downloaded



Python dependencies for the implemented baseline are pinned in requirements.txt.



\## 3. Dataset



Open University Learning Analytics Dataset (OULAD).



Original provider: The Open University, United Kingdom.



Source: https://archive.ics.uci.edu/dataset/349/open+university+learning+analytics+dataset



Licence: Creative Commons Attribution 4.0 International (CC BY 4.0).



Dataset documentation is available in data/README.md.



Raw student-level data is excluded from version control as a privacy precaution.



\## 4. Setup and Baseline Reproduction



From the project root, run:



`powershell -ExecutionPolicy Bypass -File experiments\\run\_all.ps1`



The workflow prepares the dataset, creates the Python virtual environment if necessary, installs pinned dependencies, creates a separate PostgreSQL reproduction database, imports the dataset, prepares Day-60 features and trains the non-private Random Forest baseline.



Enter the PostgreSQL password when prompted.



The reproduction database, mac5043\_oulad\_repro, must not already exist. The script refuses to overwrite an existing reproduction database. The original mac5043\_oulad database is not modified.



The original reproduction script is available at scripts/reproduce.ps1.



\## 5. Experiment Configurations



The configs/ directory contains 21 configuration files corresponding to the experiment matrix in Assignment 2.



| Experiment IDs | Method | Privacy setting | Status |

|---|---|---|---|

| E01–E03 | Random Forest | Non-private | E01 baseline completed; remaining runs planned |

| E04–E06 | Matched neural network | Non-private | Planned |

| E07–E09 | DP-SGD | Epsilon = 1 | Planned |

| E10–E12 | DP-SGD | Epsilon = 3 | Planned |

| E13–E15 | DP-SGD | Epsilon = 5 | Planned |

| E16–E18 | DP-SGD | Epsilon = 10 | Planned |

| E19–E21 | FedAvg | No formal differential privacy | Planned |



Experimental seeds are 42, 43 and 44. The dataset partition seed is fixed at 42. Delta is fixed at 0.000001 for the planned DP-SGD experiments.



FedAvg client counts, aggregation rounds and local epochs will be finalised before implementation.



To inspect the experiment configurations without executing experiments, run:



`powershell -ExecutionPolicy Bypass -File experiments\\run\_all.ps1 -CheckOnly`



The current reproduction workflow executes the implemented Random Forest baseline only. The configuration files document planned experiments and are not yet consumed automatically by the training code.



\## 6. Initial Baseline Results



| Metric | Result |

|---|---:|

| Modelling records | 23,977 |

| Training records | 16,783 |

| Validation records | 3,597 |

| Testing records | 3,597 |

| Random seed | 42 |

| Test accuracy | 0.7123 |

| Test ROC-AUC | 0.7650 |

| Test F1-score | 0.6182 |



The saved original and reproduced baseline metrics match exactly.



Expected output files:



\- results/oulad\_profile.json

\- results/random\_forest\_baseline.json

\- results/random\_forest\_reproduction.json



\## 7. Repository Structure



| Path | Content |

|---|---|

| README.md | Project documentation |

| requirements.txt | Pinned baseline dependencies |

| data/ | Dataset documentation and excluded local CSV files |

| src/ | Profiling, validation and baseline training |

| sql/ | Database creation, integration and feature preparation |

| scripts/ | Dataset download and baseline reproduction |

| configs/ | Experiment configurations |

| experiments/ | Windows experiment execution entry point |

| results/ | Saved dataset profiles and baseline metrics |

| compliance/ | ROPA, DPIA, verification checklist, tests and logs |

| .gitignore | Excluded secrets, raw data and local artefacts |



\## 8. Compliance and Initial Setup Verification



Run:



`powershell -ExecutionPolicy Bypass -File compliance\\tests\\verify\_setup.ps1`



The initial setup verification conducted on 2 December 2026 recorded 39 passed checks and zero failures.



Evidence is available in compliance/logs/setup\_verification.txt.



The checks cover documentation availability, dataset availability, configuration readability, saved baseline reproducibility, selected feature exclusions and specified restricted Git filenames.



These checks do not establish full legal compliance.



\## 9. Current Limitations and Remaining Work



The following activities remain planned for the Case Study:



\- Matched non-private neural network.

\- DP-SGD implementation and privacy accounting.

\- Federated learning simulation.

\- Membership inference attacks.

\- Computational efficiency evaluation.

\- Full RBAC verification.

\- TLS and storage encryption.

\- Retention and deletion testing.

\- Fairness and governance verification.

\- Automated reproduction of all experimental tables and figures.



The fresh-download path of the dataset script and the complete new experiment wrapper have not yet been tested end to end.



\## 10. Dataset Citation



J. Kuzilek, M. Hlosta, and Z. Zdrahal, “Open University Learning Analytics dataset,” Scientific Data, vol. 4, Art. no. 170171, 2017, doi: 10.1038/sdata.2017.171.

