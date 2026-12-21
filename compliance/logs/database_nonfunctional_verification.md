# Supplementary Functional and Non-Functional Verification

Date: 21 December 2026

## FR3: Independent SQL Retrieval Verification

| Verification | Python | PostgreSQL | Outcome |
|---|---:|---:|---|
| Joined registrations | 32593 | 32593 | PASSED |
| Distinct students | 28785 | 28785 | PASSED |
| Eligible Day-60 records | 26353 | 26353 | PASSED |
| VLE records by Day 60 | 4499256 | 4499256 | PASSED |

All four independently calculated results matched the recorded
PostgreSQL query outputs.

## NFR2 and NFR5: Integrity and Transaction Reliability

| Verification | Outcome |
|---|---|
| Duplicate primary-key rejection | PASSED |
| Invalid foreign-key rejection | PASSED |
| Artificial transaction failure | PASSED |
| Automatic rollback | PASSED |
| Explicit transaction rollback | PASSED |
| Existing record counts preserved | PASSED |
| Modelling records retained | 23977 |

Representative constraint enforcement was verified using synthetic
records in an isolated reproduction database.

## NFR6: Backup and Recovery

| Verification | Outcome |
|---|---|
| PostgreSQL custom-format backup | PASSED |
| Isolated recovery database creation | PASSED |
| Single-transaction restoration | PASSED |
| Seven source and recovered table counts | Matched |
| Recovered modelling records | 23977 |
| Recovered unique students | 23977 |
| Key and uniqueness constraint definitions | 14 matched |
| Relational integrity checks | 5/5 passed |
| Verification output comparison | Byte-for-byte identical |

Recovery was verified for the tested data and schema scope.
Ownership and access privileges were excluded from restoration.
Record-by-record equivalence and disaster recovery objectives
were not independently established.

## NFR7: Database Performance

| Measurement | Result |
|---|---:|
| Complete CSV import | 222.652 seconds |
| Student VLE import | 220.124 seconds |
| Student registration join | 36.440 ms |
| Distinct student query | 9.697 ms |
| Eligible Day-60 query | 6.167 ms |
| Day-60 VLE query | 1050.162 ms |
| Four-query execution suite | 1.270 seconds |
| Imported tables | 7/7 |
| Relational integrity violations | 0 |

Environment: PostgreSQL 17.12, Windows x86-64,
shared_buffers 128MB, work_mem 4MB and
max_parallel_workers_per_gather 2.

These measurements are specific to the tested environment
and do not establish production performance guarantees.

## Verification Scripts

- compliance/tests/verify_sql_retrieval.py
- compliance/tests/verify_transaction_reliability.sql
- compliance/tests/verify_backup_recovery.sql
- compliance/tests/verify_database_performance.sql

## Evidence Integrity

Private verification files are retained outside the repository.

| Evidence filename | SHA-256 |
|---|---|
| fr3_sql_retrieval_verification.txt | 7d264b0e9fe99bed1061affd39681ba3905d5ec41c8a5f4dd46b7018ab85aa01 |
| nfr5_transaction_verification.txt | 0b41281aa748e46769920d628ae501fb48cf6a024087468f5019a5f703374339 |
| nfr6_source_verification.txt | 0af517535964dd38c004353e6cebf92bb9b761b7fc2ef282cbac10a6d9a3bee6 |
| nfr6_recovery_verification.txt | 0af517535964dd38c004353e6cebf92bb9b761b7fc2ef282cbac10a6d9a3bee6 |
| nfr7_performance_verification.txt | af7d4a9ba3972a42ec7c209d91d8beab1a973e3bba2f6ffcece662eefcf6bf34 |


## Final Assessment

FR3, NFR2, NFR5, NFR6 and NFR7 passed within
the documented experimental verification scopes.

Original experimental results were preserved.
No additional model training was performed.
Full operational and institutional compliance is not established.
