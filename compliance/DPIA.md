\# Data Protection Impact Assessment (DPIA)



\## 1. Scope



This assessment considers the proposed deployment of a privacy-aware learning analytics framework within a Malaysian private higher education institution.



The framework integrates student demographic, registration, assessment and VLE interaction records to predict academic risk.



\## 2. DPIA Screening



| Screening criterion | Applicability |

|---|---|

| Evaluation and profiling | Yes |

| Integration of multiple datasets | Yes |

| Sensitive personal data | Conditional |

| Large-scale processing | Conditional |

| Systematic monitoring | Yes |

| Innovative technology | Yes |

| Significant automated decisions | Not intended |



A full DPIA is proposed due to the combined risks of student profiling, monitoring and educational data integration.



\## 3. Necessity and Proportionality



Only justified Day-60 prediction features will be processed. Student identifiers are retained for internal record linkage but excluded from predictors.



Sensitive attributes require separate necessity, privacy and ethical assessment. Less intrusive alternatives should be considered.



\## 4. Privacy Risk Assessment



| Privacy risk | Initial risk | Proposed mitigation | Estimated residual risk |

|---|---|---|---|

| Unauthorised access | High | PostgreSQL RBAC and restricted storage | Low |

| Re-identification | High | De-identification and data minimisation | Medium |

| Membership inference | High | DP-SGD and privacy leakage evaluation | Medium |

| Federated model-update leakage | High | Restricted access and additional safeguards | Medium |

| Algorithmic bias | High | Subgroup evaluation and human oversight | Medium |

| Incorrect predictions | Medium | Model evaluation and human review | Medium |

| Excessive retention | Medium | Retention schedule and secure deletion | Low |



\## 5. Review and Approval



Residual risks will be reassessed after the proposed mitigation measures have been implemented and verified.



Unresolved high risks must be escalated before real-world deployment.



The DPIA will be reviewed following significant changes to the framework.



\## 6. Verification Status



This DPIA represents a proposed assessment rather than a completed institutional approval.



\## 7. Regulatory References



\- GDPR Articles 35 and 36

\- Assignment 2, Section 6.5, Tables 6.7 and 6.8

