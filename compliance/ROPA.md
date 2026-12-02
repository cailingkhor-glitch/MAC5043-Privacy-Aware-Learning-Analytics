\# Record of Processing Activities (ROPA)



\## 1. Scope



This record supports the proposed Privacy-Aware Learning Analytics Data Management Framework. The compliance assessment considers a hypothetical Malaysian private higher education institution processing real student information.



The current research prototype uses the de-identified OULAD dataset.



\## 2. Processing Responsibilities



| Component | Proposed arrangement |

|---|---|

| Data subjects | University students |

| Data controller | Malaysian private higher education institution |

| Data processor | External service provider, if appointed |

| Processing location | Local PostgreSQL database and Python environment |

| International transfers | No international transfer of identifiable student data is planned |

| Security measures | RBAC, data minimisation, restricted storage and appropriate encryption |

| Data disposal | Controlled deletion of expired records, derived datasets and backups |



\## 3. Processing Activities



| Data category | Processing purpose | Authorised recipient | Proposed retention |

|---|---|---|---|

| Student demographics | Feature preparation | Researcher | Until research completion |

| Registration records | Enrolment and withdrawal analysis | Researcher | Until research completion |

| Assessment records | Academic performance prediction | Researcher | Until research completion |

| VLE interaction records | Student engagement analysis | Researcher | Until research completion |

| Processed Day-60 features | Model training and evaluation | Researcher | 30 days after final evaluation |

| Trained models | Evaluation and reproducibility | Researcher | 12 months, subject to privacy review |

| Audit and experiment logs | Accountability and verification | Researcher and administrator | 12 months |

| Aggregate results | Research reporting | Researcher and supervisor | According to institutional research policy |



\## 4. Lawful Processing



Applicable lawful processing conditions must be established before real-world deployment.



Disability-related information requires a separate necessity and legal assessment where it constitutes sensitive personal data.



\## 5. Verification Status



The retention periods and security measures are proposed and remain subject to institutional approval and implementation verification.



Controller contact details and DPO details must be established before actual deployment.



\## 6. Regulatory References



\- GDPR Article 30

\- Malaysian PDPA 2010, particularly Section 10

\- Personal Data Protection (Amendment) Act 2024

\- Assignment 2, Section 6.1, Tables 6.1 and 6.2

