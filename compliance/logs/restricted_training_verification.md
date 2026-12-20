\# PR6 Supplementary Restricted Training and Storage Verification



Date: 21 December 2026



\## Verification Results



| Verification | Result |

|---|---|

| Independent restricted training authentication | PASSED |

| Restricted training database grants | PASSED |

| Authorised dataset access | 23,977 unique student records |

| Negative read tests | 11/11 PASSED |

| Modification privilege checks | 10/10 PASSED |

| Representative training and membership inference runs | 3/3 PASSED |

| Independent result integrity checks | 3/3 PASSED |

| Mandatory TCP TLS enforcement | PASSED for tested IPv4 and IPv6 connections |

| Server certificate identity verification | PASSED using sslmode=verify-full |

| TLS protocol | TLS 1.3 |

| Targeted reproduction integration | PASSED |

| Environment variable restoration | 7/7 PASSED |



\## Storage Verification



| Inspection category | Count |

|---|---:|

| Dataset files | 49 |

| Evidence files | 263 |

| Model files detected | 0 |

| Backup files | 1 |

| Directories | 23 |

| Successful ACL inspections | 336 |

| Unresolved ACL or enumeration exceptions | 0 |

| Excluded dependency and cache directories | 32 |

| Skipped reparse points | 0 |



BitLocker 2.0 reported 100% used-space encryption with XTS-AES 128 and protection enabled.



The initial storage inspection reported 142 unexpected ACL exceptions. The verification rule was corrected to recognise OWNER RIGHTS only when the actual object owner belonged to the authorised security principal list. The repeated inspection reported zero exceptions.



No filesystem permissions were modified, files deleted, credentials displayed or student-level file contents disclosed during the storage verification.



\## Reproduction Integration



The reproduction workflow was enhanced to configure restricted training access and transition from database administrator authentication to an independently authenticated restricted training account.



Trusted TLS verification, dataset integrity and environment restoration passed targeted runtime verification. The latest complete reproduction workflow remains subject to end-to-end verification.



\## Final Assessment



PR6: PASSED within the defined local research technical verification scope.



The original experimental results were preserved.



The findings do not establish comprehensive effective-access coverage outside the inspected locations, complete production security, institutional approval or full operational legal compliance.

