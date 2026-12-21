\set ON_ERROR_STOP on

BEGIN;

SET LOCAL lock_timeout = '5s';
SET LOCAL statement_timeout = '120s';

DO $$
BEGIN
    IF current_database() <>
        'mac5043_final_reproduction_phase7_v2' THEN
        RAISE EXCEPTION 'Unsafe database selected';
    END IF;
END
$$;

SELECT COUNT(*) AS courses_before
FROM public.courses \gset

SELECT COUNT(*) AS assessments_before
FROM public.assessments \gset

SELECT COUNT(*) AS students_before
FROM public.day60_model_dataset \gset

DO $$
BEGIN
    -- Prevent collisions with existing records.
    IF EXISTS (
        SELECT 1
        FROM public.courses
        WHERE code_module IN
            ('NFR5TEST', 'NFR5MISS', 'NFR5ROLL')
    ) OR EXISTS (
        SELECT 1
        FROM public.assessments
        WHERE id_assessment = -504305
    ) THEN
        RAISE EXCEPTION 'Synthetic identifiers already exist';
    END IF;

    INSERT INTO public.courses
    VALUES ('NFR5TEST', 'NFR5TEST', 100);

    -- Test 1: Duplicate primary key.
    BEGIN
        INSERT INTO public.courses
        VALUES ('NFR5TEST', 'NFR5TEST', 100);

        RAISE EXCEPTION 'Duplicate key was accepted';

    EXCEPTION
        WHEN unique_violation THEN
            RAISE NOTICE 'Primary-key rejection: PASSED';
    END;

    -- Test 2: Invalid foreign key.
    BEGIN
        INSERT INTO public.assessments
            (code_module, code_presentation, id_assessment)
        VALUES
            ('NFR5MISS', 'NFR5TEST', -504305);

        RAISE EXCEPTION 'Invalid foreign key was accepted';

    EXCEPTION
        WHEN foreign_key_violation THEN
            RAISE NOTICE 'Foreign-key rejection: PASSED';
    END;

    -- Test 3: Artificial transaction failure.
    BEGIN
        INSERT INTO public.courses
        VALUES ('NFR5ROLL', 'NFR5TEST', 100);

        PERFORM 1 / 0;

    EXCEPTION
        WHEN division_by_zero THEN
            RAISE NOTICE 'Artificial failure generated: PASSED';
    END;

    -- Confirm failed operation was rolled back.
    IF EXISTS (
        SELECT 1
        FROM public.courses
        WHERE code_module = 'NFR5ROLL'
    ) THEN
        RAISE EXCEPTION 'Automatic rollback failed';
    END IF;

    RAISE NOTICE 'Automatic rollback: PASSED';

END
$$;

SELECT 'Constraint rejection and failure recovery: PASSED'
    AS verification;

-- Roll back every remaining synthetic change.
ROLLBACK;

SELECT (
    (SELECT COUNT(*) FROM public.courses)
        = :courses_before
    AND
    (SELECT COUNT(*) FROM public.assessments)
        = :assessments_before
    AND
    (SELECT COUNT(*) FROM public.day60_model_dataset)
        = :students_before
    AND NOT EXISTS (
        SELECT 1 FROM public.courses
        WHERE code_module IN
            ('NFR5TEST', 'NFR5MISS', 'NFR5ROLL')
    )
    AND NOT EXISTS (
        SELECT 1 FROM public.assessments
        WHERE id_assessment = -504305
    )
) AS preserved \gset

\if :preserved

SELECT 'Existing record counts: PRESERVED'
    AS verification;

SELECT COUNT(*) AS modelling_records
FROM public.day60_model_dataset;

SELECT 'FINAL NFR5 VERIFICATION: PASSED'
    AS verification;

\else

DO $$
BEGIN
    RAISE EXCEPTION 'Record preservation failed';
END
$$;

\endif