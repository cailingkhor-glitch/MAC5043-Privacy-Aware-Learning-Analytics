\# Open University Learning Analytics Dataset (OULAD)



\## Dataset Source



The Open University Learning Analytics Dataset contains student demographic information, registration records, assessment results and Virtual Learning Environment (VLE) interactions.



Original provider: The Open University, United Kingdom.



Dataset repository:

https://archive.ics.uci.edu/dataset/349/open+university+learning+analytics+dataset



Original publication:

https://doi.org/10.1038/sdata.2017.171



\## Licence



Creative Commons Attribution 4.0 International (CC BY 4.0).



The dataset may be used and adapted with appropriate attribution. Raw student-level records are excluded from this repository as a precautionary privacy and repository management measure.



\## Required Files



\- assessments.csv

\- courses.csv

\- studentAssessment.csv

\- studentInfo.csv

\- studentRegistration.csv

\- studentVle.csv

\- vle.csv



\## Dataset Download



From the project root, run:



`powershell -ExecutionPolicy Bypass -File scripts\\download\_data.ps1`



The script downloads and extracts the required OULAD CSV files into the data directory if they are missing. Existing files will not be overwritten.



\## Privacy Considerations



OULAD contains de-identified student identifiers. However, demographic and behavioural attributes may introduce privacy risks. Student identifiers are used for internal record linkage and excluded from model predictors.



\## Citation



J. Kuzilek, M. Hlosta, and Z. Zdrahal, “Open University Learning Analytics dataset,” Scientific Data, vol. 4, Art. no. 170171, 2017, doi: 10.1038/sdata.2017.171.


## Dataset Snapshot and Acquisition Verification

- Repository: UCI Machine Learning Repository, dataset ID 349.
- Original deposit date: 20 December 2015.
- Associated publication: Kuzilek et al. (2017), DOI 10.1038/sdata.2017.171.
- Licence: CC BY 4.0.
- Dataset snapshot verified: 19 December 2026.
- Number of CSV files: 7.
- Total extracted size: 464401476 bytes (442.89 MiB).
- Existing dataset SHA-256 verification: 7/7 passed.
- Fresh isolated scripted download: passed.
- Fresh download SHA-256 verification: 7/7 passed.
- Snapshot identity: recorded SHA-256 manifest (dataset_sha256.txt).
- Verification evidence: compliance/logs/dataset_download_verification.txt.
- Original experimental dataset and results were preserved.


## Identifier Handling and Preprocessing Verification

Verification date: 19 December 2026.

- OULAD contains source-level de-identified student identifiers.
- Student identifiers are retained internally for relational integration and uniqueness checks.
- Direct student identifiers, final outcomes and target labels are excluded from model predictors.
- Random Forest preprocessing is fitted using training data only.
- Neural network, DP-SGD and FedAvg use fixed feature hashing and predefined numerical bounds.
- Synthetic identifier and preprocessing verification passed, producing 136 encoded features.
- Evidence: compliance/logs/identifier_preprocessing_verification.txt.
- Residual re-identification risks remain due to demographic and behavioural attributes.
- Additional ingestion-time pseudonymisation for real institutional records is not implemented in this research prototype.

