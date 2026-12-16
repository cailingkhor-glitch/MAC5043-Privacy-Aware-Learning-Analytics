
-- MAC5043 Final Case Study
-- Phase 24: Data-subject Right of Access
-- Compliance requirement C14
--
-- Synthetic student records only.
-- Authentication is simulated using SET ROLE.
-- All demonstration objects are rolled back.
-- Original OULAD records are not modified.

\set ON_ERROR_STOP on
\pset pager off

\echo ============================================================
\echo MAC5043 FINAL CASE STUDY
\echo Phase 24: Data-subject Right of Access
\echo ============================================================

-- Record original dataset size for verification.

SELECT COUNT(*) AS original_count
FROM public.day60_model_dataset
\gset

BEGIN;

-- Create isolated demonstration roles.

CREATE ROLE mac5043_dsr_student_a
    NOLOGIN NOSUPERUSER NOBYPASSRLS;

CREATE ROLE mac5043_dsr_student_b
    NOLOGIN NOSUPERUSER NOBYPASSRLS;

-- Create isolated demonstration schema.

CREATE SCHEMA mac5043_dsr_demo;

REVOKE ALL ON SCHEMA mac5043_dsr_demo
FROM PUBLIC;

-- Create synthetic student records.

CREATE TABLE mac5043_dsr_demo.student_records (
    student_reference TEXT PRIMARY KEY,
    owner_role NAME NOT NULL,
    programme TEXT NOT NULL,
    active_days INTEGER NOT NULL,
    total_clicks INTEGER NOT NULL
);

INSERT INTO mac5043_dsr_demo.student_records
VALUES
    (
        'DEMO001',
        'mac5043_dsr_student_a',
        'Synthetic Computing Programme',
        25,
        350
    ),
    (
        'DEMO002',
        'mac5043_dsr_student_b',
        'Synthetic Computing Programme',
        18,
        210
    );

-- Restrict access.

REVOKE ALL
ON mac5043_dsr_demo.student_records
FROM PUBLIC;

GRANT USAGE
ON SCHEMA mac5043_dsr_demo
TO mac5043_dsr_student_a,
   mac5043_dsr_student_b,
   mac5043_unauthorised;

GRANT SELECT
ON mac5043_dsr_demo.student_records
TO mac5043_dsr_student_a,
   mac5043_dsr_student_b;

-- Enable student-level access restrictions.

ALTER TABLE mac5043_dsr_demo.student_records
ENABLE ROW LEVEL SECURITY;

CREATE POLICY student_own_record_policy
ON mac5043_dsr_demo.student_records
FOR SELECT
TO mac5043_dsr_student_a,
   mac5043_dsr_student_b
USING (owner_role = current_user);

\echo
\echo DSR01: Authorised student access request

SET LOCAL ROLE mac5043_dsr_student_a;

DO $$
BEGIN
    IF current_user <> 'mac5043_dsr_student_a' THEN
        RAISE EXCEPTION 'Incorrect requester identity';
    END IF;

    IF NOT row_security_active(
        'mac5043_dsr_demo.student_records'
    ) THEN
        RAISE EXCEPTION 'Row-level security is inactive';
    END IF;

    IF (
        SELECT COUNT(*)
        FROM mac5043_dsr_demo.student_records
    ) <> 1 THEN
        RAISE EXCEPTION 'Incorrect visible record count';
    END IF;

    IF NOT EXISTS (
        SELECT 1
        FROM mac5043_dsr_demo.student_records
        WHERE student_reference = 'DEMO001'
    ) THEN
        RAISE EXCEPTION 'Own record unavailable';
    END IF;

    RAISE NOTICE 'DSR01: PASSED';
END
$$;

-- Return only the authorised synthetic record.

SELECT
    student_reference,
    programme,
    active_days,
    total_clicks
FROM mac5043_dsr_demo.student_records;

\echo
\echo DSR02: Cross-student access rejection

DO $$
BEGIN
    IF EXISTS (
        SELECT 1
        FROM mac5043_dsr_demo.student_records
        WHERE student_reference = 'DEMO002'
    ) THEN
        RAISE EXCEPTION 'Cross-student disclosure detected';
    END IF;

    RAISE NOTICE 'DSR02: PASSED';
END
$$;

RESET ROLE;

\echo
\echo DSR03: Unauthorised requester rejection

SET LOCAL ROLE mac5043_unauthorised;

DO $$
BEGIN
    BEGIN
        PERFORM COUNT(*)
        FROM mac5043_dsr_demo.student_records;

        RAISE EXCEPTION 'Unauthorised access succeeded';

    EXCEPTION
        WHEN insufficient_privilege THEN
            RAISE NOTICE 'DSR03: PASSED';
    END;
END
$$;

RESET ROLE;

\echo
\echo DSR04: Second student access request

SET LOCAL ROLE mac5043_dsr_student_b;

DO $$
BEGIN
    IF current_user <> 'mac5043_dsr_student_b' THEN
        RAISE EXCEPTION 'Incorrect requester identity';
    END IF;

    IF NOT row_security_active(
        'mac5043_dsr_demo.student_records'
    ) THEN
        RAISE EXCEPTION 'Row-level security is inactive';
    END IF;

    IF (
        SELECT COUNT(*)
        FROM mac5043_dsr_demo.student_records
    ) <> 1 THEN
        RAISE EXCEPTION 'Incorrect visible record count';
    END IF;

    IF NOT EXISTS (
        SELECT 1
        FROM mac5043_dsr_demo.student_records
        WHERE student_reference = 'DEMO002'
    ) THEN
        RAISE EXCEPTION 'Own record unavailable';
    END IF;

    IF EXISTS (
        SELECT 1
        FROM mac5043_dsr_demo.student_records
        WHERE student_reference = 'DEMO001'
    ) THEN
        RAISE EXCEPTION 'Cross-student disclosure detected';
    END IF;

    RAISE NOTICE 'DSR04: PASSED';
END
$$;

SELECT
    student_reference,
    programme,
    active_days,
    total_clicks
FROM mac5043_dsr_demo.student_records;

RESET ROLE;

-- Remove all demonstration objects through rollback.

ROLLBACK;

\echo
\echo DSR05: Demonstration cleanup and dataset count

SELECT
    COUNT(*) AS final_dataset_count,
    COUNT(*) = :original_count AS dataset_count_preserved
FROM public.day60_model_dataset;

SELECT (
    (
        SELECT COUNT(*)
        FROM public.day60_model_dataset
    ) = :original_count
    AND NOT EXISTS (
        SELECT 1
        FROM pg_namespace
        WHERE nspname = 'mac5043_dsr_demo'
    )
    AND NOT EXISTS (
        SELECT 1
        FROM pg_roles
        WHERE rolname IN (
            'mac5043_dsr_student_a',
            'mac5043_dsr_student_b'
        )
    )
) AS cleanup_passed
\gset

\if :cleanup_passed
    \echo DSR05: PASSED
\else
    DO $$
    BEGIN
        RAISE EXCEPTION 'Cleanup verification failed';
    END
    $$;
\endif

\echo
\echo ============================================================
\echo FINAL DATA-SUBJECT ACCESS VERIFICATION
\echo ============================================================
\echo Total verification scenarios: 5
\echo Passed scenarios: 5
\echo Failed scenarios: 0
\echo Data source: Synthetic records only
\echo Authentication: Simulated database roles
\echo Row-level security: Verified
\echo Unauthorised access: Rejected
\echo Demonstration objects: Rolled back
\echo Original dataset count: Preserved
\echo C14 technical access demonstration: PASSED
\echo Full operational legal compliance: Not established
\echo ============================================================
