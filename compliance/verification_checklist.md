\# Compliance Verification Checklist



\## Scope



This checklist assesses the proposed Privacy-Aware Learning Analytics Data Management Framework as if deployed in a Malaysian private higher education institution processing real student records.



GDPR is used as a comparative compliance framework, subject to its territorial applicability under Article 3.



\## Compliance Requirements



| ID | Legal provision | Proposed control | Verification and pass criterion |

|---|---|---|---|

| C01 | PDPA General Principle, s.6 | Lawful processing and sensitive-data assessment | Every processing purpose has an applicable legal justification. |

| C02 | PDPA Notice and Choice, s.7 | Privacy notice | All applicable notice requirements are addressed. |

| C03 | PDPA Disclosure, s.8 | Restricted disclosure | All predefined unauthorised disclosures are prevented. |

| C04 | PDPA Security, s.9 | RBAC and protected storage | All predefined unauthorised access attempts are rejected. |

| C05 | PDPA Retention, s.10 | Retention and disposal procedures | Eligible expired test records are handled according to the retention policy. |

| C06 | PDPA Data Integrity, s.11 | Python and SQL validation | Zero unresolved key or relationship violations. |

| C07 | PDPA Access, s.12 | Authorised retrieval and correction | Simulated requests return accurate records and validated corrections. |

| C08 | PDPA Amendment Act 2024 | Breach response, DPO assessment, portability, processor security and transfer controls | All five obligations are assessed and applicable procedures documented and tested. |

| C09 | GDPR Article 5 | Purpose limitation, minimisation, accuracy, security and accountability | Approved purposes and predictors only; applicable integrity, access and retention tests pass. |

| C10 | GDPR Articles 6 and 9 | Lawful-basis and special-category assessment | Each applicable processing purpose has a valid basis, with sensitive processing separately justified. |

| C11 | GDPR Article 25 | Restrictive defaults, DP-SGD and simulated FedAvg | Zero unapproved predictors; at most one selected record per student; privacy parameters recorded and evaluated against PR3–PR5. |

| C12 | GDPR Article 32 | Access control, restricted storage, encryption and recovery | All predefined unauthorised access tests are rejected and backup restoration is validated. |

| C13 | GDPR Article 35 | DPIA | Risks, mitigations and residual risks are documented; unresolved high risks are escalated. |

| C14 | GDPR Articles 15–22 | Data subject rights procedures | Applicable simulated requests are fulfilled accurately within relevant legal deadlines. |

| C15 | Education sector and ethical requirements | Fairness evaluation, transparency and human oversight | Relevant disparities are assessed and no consequential decisions are made solely by the model in test scenarios. |



\## Technical Privacy Acceptance Criteria



\- PR1: Reject 100% of predefined unauthorised database operations.

\- PR2: Exclude student identifiers and unapproved attributes from predictors, with at most one selected record per student.

\- PR3: Verify achieved epsilon does not exceed 1 at delta = 0.000001 for the designated DP-SGD experiment.

\- PR4: Record epsilon, delta, clipping norm, noise multiplier, sampling settings, training steps and accounting method.

\- PR5: Record membership inference attack ROC-AUC for every applicable model and seed. Assess the proposed threshold of 0.55 or below for epsilon = 1.

\- PR6: Verify restricted access to student-level data and model artefacts.

\- PR7: Document processing purposes, retention periods and disposal procedures.



\## Verification Evidence



Expected evidence includes:



\- Database permission test results.

\- Dataset and feature validation reports.

\- Differential privacy accounting outputs.

\- Membership inference evaluation results.

\- Backup restoration results.

\- Retention and disposal test records.

\- Fairness assessment and governance documentation.



\## Current Status



The compliance verification plan has been prepared. Full technical and organisational verification remains planned for the Case Study.



The differential privacy and attack ROC-AUC thresholds are research-specific acceptance criteria, not statutory requirements.



\## References



\- GDPR: https://eur-lex.europa.eu/eli/reg/2016/679/oj

\- Malaysian PDPA 2010: https://www.pdp.gov.my/en/akta/pdp-act-2010-en/

\- PDPA Amendment Act 2024: https://www.pdp.gov.my/en/akta/personal-data-protection-amendment-act-2024/

\- Assignment 2, Section 6.0 and Appendix 3.

