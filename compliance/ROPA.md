# Record of Processing Activities (ROPA)

## 1. Scope

This record supports the Privacy-Aware Learning Analytics Data Management Framework developed for the MAC5043 Case Study.

The compliance assessment considers a hypothetical Malaysian private higher education institution processing real student information.

The current research prototype uses the de-identified Open University Learning Analytics Dataset (OULAD) to evaluate academic risk prediction, differential privacy, federated learning and membership inference risks.

This document records the completed experimental activities and proposed institutional processing arrangements. It does not constitute institutional approval.

## 2. Processing Responsibilities

| Component | Proposed arrangement |
|---|---|
| Data subjects | University students |
| Data controller | Malaysian private higher education institution |
| Data processor | External service provider, if appointed |
| Research processing | Researcher operating the local experimental environment |
| Processing location | Local PostgreSQL database and Python environment |
| Data Protection Officer | To be established according to applicable institutional and legal requirements |
| International transfers | No transfer of identifiable student records is planned |
| Security measures | Access control, data minimisation, identifier exclusion, restricted storage and appropriate encryption |
| Data disposal | Controlled deletion of expired records, derived datasets and backups |

Controller contact details, processor arrangements and applicable Data Protection Officer responsibilities must be established before real-world deployment.

## 3. Processing Purposes

The framework supports the following processing purposes:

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
| Assessment records | Educational outcome analysis |
| VLE interaction records | Student engagement analysis |
| Processed Day-60 features | Model training and evaluation |
| Student risk labels | Supervised model training and performance evaluation |
| Model prediction probabilities | Predictive performance and membership inference evaluation |
| Individual prediction losses | Local membership inference calculations |
| Privacy accounting parameters | Differential privacy verification |
| Aggregate experimental results | Research analysis and reporting |

Student identifiers are excluded from model predictors. Individual prediction probabilities and membership inference losses are processed locally and are not intended for publication.

Disability-related information requires separate necessity, ethical and lawful processing assessment before institutional deployment.

## 5. Implemented Processing Activities

| Activity | Case study implementation |
|---|---|
| Dataset preparation | PostgreSQL and Python-based processing |
| Observation window | Day 0–60 |
| Selected modelling records | 23,977 |
| Training records | 16,783 |
| Validation records | 3,597 |
| Testing records | 3,597 |
| Original model training experiments | 21 |
| Membership inference evaluations | 21 |
| Model configurations | Seven |
| Differential privacy configurations | Epsilon targets of 1, 3, 5 and 10 |
| Federated learning | Five simulated clients and ten communication rounds |
| Membership evaluation | Loss-based membership inference |
| Attack records per evaluation | 7,194 |
| Statistical analysis | Mean and sample standard deviation across three model seeds |

All planned original training and membership inference evaluations have been completed.

## 6. Retention and Disposal

| Data category | Authorised recipient | Proposed retention |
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

The retention periods remain proposed and require institutional approval.

Expired records, derived datasets, model artefacts and associated backups must be handled through controlled disposal procedures.

The current case study does not establish that all proposed retention and deletion procedures have been operationally verified.

## 7. Technical and Organisational Security Measures

| Security measure | Implementation or verification status |
|---|---|
| Student identifier exclusion | Implemented in model preparation |
| Dataset integrity checks | Implemented |
| Runtime credential handling | Implemented |
| Differential privacy accounting | Experimentally verified |
| Membership inference evaluation | Completed |
| Federated learning | Implemented as a local simulation |
| Git ignore rules | Configured |
| Preliminary disclosure review | Completed |
| Database access restrictions | Subject to final evidence review |
| Encryption and backup recovery | Subject to implementation and evidence review |
| Retention and secure disposal | Proposed; verification pending |
| Institutional governance approval | Pending |

The implemented experimental measures do not establish complete operational or legal compliance.

## 8. Data Disclosure and Publication

The proposed research release excludes:

- Raw student-level datasets.
- Student identifiers.
- Individual prediction probabilities.
- Individual membership scores and losses.
- Database credentials.
- Local database files.
- Trained model weights and individual federated client updates.

Source code, experimental configurations and aggregate results may be considered for release following appropriate disclosure review.

Aggregate membership inference statistics are not themselves formally differentially private.

Publication remains conditional on applicable dataset licensing, institutional requirements and residual disclosure risk assessment.

Any use of external repositories or international hosting services must be assessed against applicable disclosure and transfer requirements before release.

Further details are documented in `privacy_release_review.md`.

## 9. Lawful Processing and Governance

Applicable lawful processing conditions must be established before real-world deployment.

Sensitive personal data, including disability-related information where applicable, requires separate necessity and legal assessment.

GDPR is used as a comparative compliance framework, subject to its territorial applicability.

Institutional requirements concerning transparency, student rights, data security, retention, human oversight and breach response must be assessed before production deployment.

## 10. Verification Status

| Verification activity | Status |
|---|---|
| Dataset preparation and model training | Completed |
| Differential privacy accounting | Completed |
| Membership inference evaluation | Completed |
| Experimental statistical summary | Completed |
| Preliminary privacy release review | Completed |
| Retention and disposal verification | Pending |
| Full organisational compliance assessment | Pending |
| Institutional approval | Not obtained |
| Production deployment approval | Not obtained |

This ROPA represents an updated research-level processing record. Proposed institutional responsibilities, retention periods and security measures remain subject to formal approval and implementation verification.

## 11. Regulatory References

1. GDPR, Article 30: Records of Processing Activities. https://eur-lex.europa.eu/eli/reg/2016/679/oj
2. Malaysian Personal Data Protection Act 2010, particularly Section 10: Retention Principle.
3. Personal Data Protection (Amendment) Act 2024.
4. MAC5043 Assignment 2, Section 6.1, Tables 6.1 and 6.2.

## 12. Supporting Evidence

- `results/random_forest_summary.json`
- `results/neural_network_summary.json`
- `results/dp_sgd_summary.json`
- `results/fedavg_summary.json`
- `results/mia_summary.json`
- `compliance/DPIA.md`
- `compliance/privacy_release_review.md`
- `compliance/verification_checklist.md`
