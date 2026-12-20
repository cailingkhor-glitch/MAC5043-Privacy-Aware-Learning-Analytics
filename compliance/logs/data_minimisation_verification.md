\# PR2 Supplementary Data Minimisation Verification



\## Objective



Evaluate less intrusive predictor configurations using validation-only Random Forest feature ablation.



\## Experimental Method



Three configurations were evaluated using model seeds 42, 43, 44, 45 and 46, with the fixed split seed 42.



\- Training records: 16,783.

\- Validation records: 3,597.

\- Reserved test records: 3,597.

\- Total configurations: 3.

\- Total training runs: 15.



The original experimental results and model configurations were preserved. No held-out test performance was evaluated.



\## Results



| Configuration | Predictors | Validation ROC-AUC | Utility retention |

|---|---:|---:|---:|

| Original Random Forest | 16 | 0.775581 ± 0.000844 | 100.00% |

| Without disability | 15 | 0.775299 ± 0.001618 | 99.96% |

| Without six demographic attributes | 10 | 0.745916 ± 0.000958 | 96.18% |



Values are mean ± sample standard deviation across five model seeds.



\## Verification Outcomes



\- Trusted TLS connection: Passed.

\- Unique student records: 23,977.

\- Dataset integrity: Passed.

\- Partition consistency: Passed.

\- Experimental configurations: 3/3 passed.

\- Training runs: 15/15 passed.

\- Original results preserved: Yes.

\- Test evaluation performed: No.

\- Individual predictions or model weights exported: No.



\## Interpretation and Recommendation



Removing disability resulted in a negligible observed reduction in mean validation ROC-AUC. Removing all six demographic attributes retained approximately 96.18% of the original Random Forest validation ROC-AUC.



Further evaluation of a disability-free model is recommended before institutional deployment.



The results support consideration of less intrusive predictors but do not establish statistical equivalence, formal differential privacy, legal necessity or institutional approval. The evaluated Random Forest configurations are non-private, and findings cannot automatically be generalised to DP-SGD or FedAvg.



\## Final Status



PR2 technical sensitivity evaluation: Passed.



Institutional predictor approval and production-level data minimisation decisions remain outstanding.



Implementation: `src/evaluate\_data\_minimisation.py`.
