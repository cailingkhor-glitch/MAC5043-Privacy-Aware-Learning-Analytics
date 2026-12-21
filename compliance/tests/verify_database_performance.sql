\set ON_ERROR_STOP on

DO $$
BEGIN
    IF current_database() <>
        'mac5043_final_reproduction_nfr7' THEN
        RAISE EXCEPTION 'Unsafe database selected';
    END IF;

    IF EXISTS (
        SELECT 1
        FROM information_schema.tables
        WHERE table_schema = 'public'
    ) THEN
        RAISE EXCEPTION 'Performance database is not empty';
    END IF;
END
$$;

SELECT version();
SHOW shared_buffers;
SHOW work_mem;
SHOW max_parallel_workers_per_gather;

\timing on

-- Prepare the original database schema.
BEGIN;
\ir ../../sql/create_tables.sql
COMMIT;

-- Measure actual CSV ingestion time.
SELECT clock_timestamp() AS import_start \gset

BEGIN;
\ir ../../sql/import_case_study.sql
COMMIT;

SELECT ROUND(
    EXTRACT(EPOCH FROM
        clock_timestamp() - :'import_start'::timestamptz
    ), 3
) AS total_import_seconds;

-- Measure the predefined Assignment 2 query suite.
BEGIN READ ONLY;

SELECT clock_timestamp() AS query_start \gset

\ir ../../sql/verify_queries.sql

SELECT ROUND(
    EXTRACT(EPOCH FROM
        clock_timestamp() - :'query_start'::timestamptz
    ), 3
) AS total_query_suite_seconds;

-- Verify imported row counts.
SELECT 'courses', COUNT(*) FROM public.courses
UNION ALL
SELECT 'studentInfo', COUNT(*) FROM public."studentInfo"
UNION ALL
SELECT 'studentRegistration', COUNT(*) FROM public."studentRegistration"
UNION ALL
SELECT 'assessments', COUNT(*) FROM public.assessments
UNION ALL
SELECT 'studentAssessment', COUNT(*) FROM public."studentAssessment"
UNION ALL
SELECT 'vle', COUNT(*) FROM public.vle
UNION ALL
SELECT 'studentVle', COUNT(*) FROM public."studentVle"
ORDER BY 1;

\ir ../../sql/verify_case_study_integrity.sql

ROLLBACK;

SELECT 'NFR7 performance measurements completed'
    AS verification;