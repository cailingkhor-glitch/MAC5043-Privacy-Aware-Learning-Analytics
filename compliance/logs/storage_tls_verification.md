# Restricted Storage and TLS Verification

Verification date: 20 December 2026.

## 1. Scope

This verification evaluates restricted storage, local

database service identity, repository exclusions and

encryption in transit for the MAC5043 research prototype.

Computer names, local account identifiers and private

workspace paths have been omitted from this summary.

## 2. Restricted Storage Verification

| Component | Coverage | Recorded outcome |

|---|---:|---|

| Original dataset directory | 1 directory | ACL inspected |

| Original dataset files | 7 CSV files | Restricted permissions verified |

| Private evidence root | 1 directory | Inherited permissions inspected |

| Freshly downloaded dataset | 7 CSV files | Restricted permissions verified |

| Supplementary low-FPR results | 35 JSON files | Permissions and ownership verified |

| Supplementary storage results | 14 JSON files | Permissions and ownership verified |

| PostgreSQL data directory | 1 directory | ACL inspected |

| PostgreSQL storage subdirectories | 3 directories | ACLs inspected |

All 63 individual data and evidence files were inspected

without reported file-processing failures.

The original and downloaded dataset files were restricted

to SYSTEM, Administrators and the local account.

Supplementary JSON files listed SYSTEM, Administrators

and OWNER RIGHTS. All 49 inspected supplementary JSON

files were owned by the local research account.

The PostgreSQL base, global and pg_wal directories were

inspected successfully.

## 3. PostgreSQL Service Identity

| Parameter | Result |

|---|---|

| PostgreSQL version | 17.12 |

| Windows service | postgresql-x64-17 |

| Service status | Running |

| Service account | NT AUTHORITY NetworkService |

| Service directory permissions | Inspected |

| Service account correspondence | Verified |

The service identity corresponds to the NETWORK SERVICE

entries observed in PostgreSQL directory permissions.

The local account retains full control over the inspected

database storage subdirectories.

Strict operating-system least privilege is therefore

not established.

## 4. Encryption at Rest

The previous BitLocker verification reported:

- BitLocker version: 2.0.

- Encryption method: XTS-AES 128.

- Conversion status: Used Space Only Encrypted.

- Percentage encrypted: 100%.

- Protection status: On.

- PostgreSQL data directory located on the protected C drive.

This establishes the recorded host-level used-space

encryption and protection status.

It does not establish secure erasure, complete backup

protection or encryption of all unused disk sectors.

## 5. Encryption in Transit (Before Remediation)

| Verification | Observed result | Outcome |

|---|---|---|

| PostgreSQL SSL enabled | on | Passed |

| Connection encryption | TLS 1.3 | Passed |

| TLS cipher | TLS_AES_256_GCM_SHA384 | Verified |

| TLS cipher bits | 256 | Verified |

| Authentication configuration | SCRAM-SHA-256 | Verified |

| Authentication rule inspection | Six rules; no reported parsing errors | Completed |

| Mandatory TLS enforcement | Unencrypted localhost connection accepted | Not met |

| Trusted certificate identity | Required root certificate unavailable | Not verified |

### 5.1 Positive TLS Connection Test

A PostgreSQL connection established using sslmode=require

reported SSL enabled and TLS 1.3 with

TLS_AES_256_GCM_SHA384.

Encrypted client-server communication was demonstrated.

### 5.2 Mandatory TLS Enforcement Test

A controlled localhost connection was attempted using:

sslmode=disable and gssencmode=disable.

Observed result:

- SSL status: false.

- Connection return code: 0.

- Query scope: Connection metadata only.

- Student-level records accessed: none.

The server accepted an unencrypted connection.

Mandatory TLS enforcement is therefore not implemented

in the tested configuration.

### 5.3 Certificate Identity Test

A connection was attempted using sslmode=verify-full.

Observed result:

- Connection return code: 2.

- Trusted root certificate file unavailable.

- Server certificate identity verification not completed.

The test does not establish trusted certificate identity.

### 5.4 Remediation

Before institutional deployment:

- Configure trusted server certificates.

- Require encrypted TCP connections.

- Validate certificate trust and hostname identity.

- Retest authorised encrypted connections.

- Verify rejection of unencrypted connections.

- Apply least-privilege service and training accounts.

No PostgreSQL configuration or storage permissions

were changed during these verification activities.

## 6. Repository Artifact Verification

Current tracked-file inspection returned only

data/README.md for the selected dataset, model

and backup file patterns.

A targeted Git history filename inspection returned

no matches for the selected raw dataset, trained

model and database backup patterns.

The checks covered selected CSV locations and common

model and backup file extensions.

These checks do not constitute a complete historical

content or credential disclosure audit.

## 7. Data-subject Access Verification

Existing synthetic access verification evidence was reviewed.

| Scenario | Outcome |

|---|---|

| DSR01: Authorised student access | Passed |

| DSR02: Cross-student disclosure prevention | Passed |

| DSR03: Unauthorised requester rejection | Passed |

| DSR04: Second student authorised access | Passed |

| DSR05: Cleanup and original dataset count | Passed |

All five synthetic scenarios passed.

Demonstration objects were rolled back and the

original modelling dataset count remained 23977.

Authentication was simulated using database roles.

Operational identity verification and the handling

of real institutional requests remain unverified.

## 8. Overall Verification Outcome (Before TLS Remediation)

Restricted dataset and supplementary evidence permissions

were strengthened through individual file inspection

and ownership verification.

Database directory permissions and service identity

were inspected.

Encryption at rest and encrypted database connections

were demonstrated.

Mandatory TLS enforcement was not met and trusted

server certificate identity was not verified.

PR6 remains partially verified because production-level

least privilege, complete recursive storage coverage,

backup protection and broader historical disclosure

verification remain outstanding.

The results provide research-level technical evidence

and do not establish full legal compliance or

institutional deployment readiness.


## TLS Remediation and Post-change Verification

Verification date: 20 December 2026.

The initial TLS verification identified two outstanding controls:
mandatory encrypted TCP connections and trusted server certificate
identity verification.

Both controls were subsequently implemented and verified in the
local PostgreSQL 17 research environment.

### Server configuration

- PostgreSQL SSL enabled.
- Server listening on localhost.
- Minimum configured TLS protocol: TLS 1.2.
- Four TCP authentication rules converted from host to hostssl.
- Two local authentication rules retained.
- SCRAM-SHA-256 authentication retained.
- Six authentication rules inspected without reported parsing errors.
- Original pg_hba.conf backup retained in restricted local storage.
- Final mandatory TLS configuration restored and reverified.
- No experimental training scripts modified.

### Certificate verification

- Certificate subject: CN=localhost.
- Certificate issuer: CN=localhost.
- Certificate type: locally trusted self-signed certificate.
- Subject alternative names include localhost, IPv4 loopback
  and IPv6 loopback.
- Validity: 16 December 2026 to 16 December 2027.
- OpenSSL certificate and hostname verification: PASSED.
- PostgreSQL sslmode=verify-full connection: PASSED.
- Server certificate explicitly supplied as the local trust anchor.
- Server private key not exported.

### Final verification results

| Test | Observed result | Status |
|---|---|---|
| TLS protocol | TLS 1.3 | PASSED |
| Encryption cipher | TLS_AES_256_GCM_SHA384 | PASSED |
| Encryption strength | 256 bits | PASSED |
| PostgreSQL trusted TLS connection | Successful | PASSED |
| Unencrypted IPv4 TCP connection | Rejected | PASSED |
| Unencrypted IPv6 TCP connection | Rejected | PASSED |
| Authentication rule inspection | Six rules; no errors reported | PASSED |
| Python trusted TLS connection | Successful on retry | PASSED |
| Case study modelling records | 23,977 | PASSED |
| Case study unique students | 23,977 | PASSED |
| Reproduction database trusted TLS | Successful | PASSED |
| Reproduction modelling records | 23,977 | PASSED |
| Reproduction unique students | 23,977 | PASSED |

The initial Python connection attempt was rejected by password
authentication. A subsequent authenticated connection succeeded
using sslmode=verify-full.

The negative IPv4 and IPv6 TCP connection tests returned exit
code 2, consistent with connection rejection. The successful
reproduction database verification returned exit code 0.

### Scope and limitations

Mandatory TLS enforcement applies to the configured local TCP
connections. The retained local authentication rules are separate
from the TCP TLS requirement.

Trusted server identity was verified using the explicitly trusted
local certificate in PostgreSQL and Python connection tests.

Existing supplementary and reproduction scripts retain
sslmode=require. Application-wide hostname verification has
not been demonstrated.

The local self-signed certificate does not establish production
certificate issuance, rotation or institutional trust management.

Matching database counts demonstrate preservation of the checked
record and unique-student counts, not complete database integrity.

PR6 remains partially verified because complete recursive storage
coverage, backup protection, strict least privilege and broader
disclosure review remain outstanding.

The original unsuccessful TLS tests are retained as historical
pre-remediation evidence.

Final mandatory local TCP TLS enforcement: PASSED.

Final explicit trusted server certificate verification: PASSED.

Experimental results modified: NO.

Full operational legal compliance: NOT ESTABLISHED.

Reference:
https://www.postgresql.org/docs/17/libpq-ssl.html
https://www.postgresql.org/docs/17/auth-pg-hba-conf.html
