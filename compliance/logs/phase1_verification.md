# Phase 1: Data Setup and Preparation Verification

Verification date: 19 December 2026.

## 1. Environment Reproducibility

- Clean isolated environment installation completed.

- Pinned dependencies available.

- Python dependency compatibility verified.

- Nine privacy control unit tests passed.

## 2. Dataset Acquisition

- Dataset: Open University Learning Analytics Dataset (OULAD).

- Repository: UCI Machine Learning Repository, dataset ID 349.

- Licence: CC BY 4.0.

- Seven CSV files successfully downloaded in an isolated workspace.

- Total extracted size: 464,401,476 bytes.

- Original dataset checksum verification: 7/7 passed.

- Fresh download checksum verification: 7/7 passed.

Evidence: `dataset_download_verification.txt` and `dataset_sha256.txt`.

## 3. Data Profiling and Ingestion

- All seven PostgreSQL table counts matched the original CSV files.

- Missing values, column names, data types and outcome distributions documented.

- Five relational integrity checks returned zero invalid records.

- Final modelling dataset contains 23,977 unique students.

- Duplicate students: 0.

- Not-at-risk records: 14,253.

- At-risk records: 9,724.

Evidence: `data_ingestion_verification.txt` and `results/oulad_profile.json`.

## 4. Identifier Handling and Preprocessing

- Source-level de-identified student identifiers retained for internal relational integration.

- Student identifiers, final outcomes and target labels excluded from predictors.

- Random Forest preprocessing fitted on training data only.

- Neural network, DP-SGD and FedAvg use fixed transformations with predefined numerical bounds.

- Synthetic preprocessing and identifier exclusion verification passed.

- Encoded neural network feature dimension: 136.

Additional ingestion-time pseudonymisation for direct identifiers in real institutional records is not implemented in this research prototype.

Evidence: `identifier_preprocessing_verification.txt`.

## 5. Database Storage and Schema

- PostgreSQL version: 17.12.

- Base tables: 7.

- Database views: 4.

- Database constraints: 35.

- Database indexes: 7.

- All seven indexes were confirmed through database metadata.

Evidence: `database_schema_index_verification.txt`.

## 6. Role-Based Access Control

- Restricted analyst role verified.

- Authorised read access to the privacy-minimised analyst view demonstrated for 23,977 records.

- Effective read permissions on raw tables and other views denied.

- Insert, update and delete permissions denied.

- Student identifiers excluded from the analyst view.

The analyst role was verified through SET ROLE. Independent analyst login authentication and least-privilege model-training connections remain unverified.

Evidence: `database_access_role_verification.txt`.

## 7. Encryption at Rest

- Database storage: C:/Program Files/PostgreSQL/17/data.

- No separate custom tablespaces identified.

- BitLocker version: 2.0.

- Conversion status: Used Space Only Encrypted.

- Percentage encrypted: 100.0%.

- Encryption algorithm: XTS-AES 128.

- Protection status: On.

- Current database storage is covered by the BitLocker-protected operating system volume.

This does not establish full-sector encryption, secure erasure of previously deleted records or protection of all external backups.

Evidence: `database_storage_location_verification.txt` and `encryption_at_rest_verification.txt`.

## 8. Dataset Splitting

- Stratified split seed: 42.

- Training: 16,783 records.

- Validation: 3,597 records.

- Testing: 3,597 records.

- Total: 23,977 records.

- Split non-overlap assertions implemented.

## 9. Conclusion

The core Phase 1 research implementation and associated technical verification have been completed. Outstanding limitations concerning production pseudonymisation, independent authentication, least-privilege model-training connections and storage protection scope are retained for transparent reporting. The original experimental dataset and results were preserved.
