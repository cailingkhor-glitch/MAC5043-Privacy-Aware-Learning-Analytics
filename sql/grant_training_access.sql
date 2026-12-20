-- MAC5043 PR6 supplementary verification.
-- Restricted model training access.
-- Execute as an authorised database administrator.
-- Passwords are configured separately.

BEGIN;

-- Verify that the training role has no elevated privileges.

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1
        FROM pg_roles
        WHERE rolname = 'mac5043_trainer'
          AND NOT rolsuper
          AND NOT rolcreatedb
          AND NOT rolcreaterole
          AND NOT rolinherit
          AND NOT rolreplication
          AND NOT rolbypassrls
    ) THEN
        RAISE EXCEPTION
            'Training role missing or has elevated privileges';
    END IF;

    IF EXISTS (
        SELECT 1
        FROM pg_auth_members
        WHERE member = (
            SELECT oid
            FROM pg_roles
            WHERE rolname = 'mac5043_trainer'
        )
    ) THEN
        RAISE EXCEPTION
            'Unexpected training role membership';
    END IF;
END
$$;


-- Permit connection to the current database.

DO $$
BEGIN
    EXECUTE format(
        'GRANT CONNECT ON DATABASE %I TO mac5043_trainer',
        current_database()
    );
END
$$;


-- Permit access to objects in the modelling schema.

GRANT USAGE ON SCHEMA public
TO mac5043_trainer;


-- Grant only the necessary 18 modelling columns.
-- Student ID is used for integrity and deterministic ordering.
-- It is excluded from model predictors.
-- Original final_result is deliberately excluded.

GRANT SELECT (
    id_student,
    code_module,
    code_presentation,
    gender,
    region,
    highest_education,
    imd_band,
    age_band,
    disability,
    num_of_prev_attempts,
    studied_credits,
    date_registration,
    total_clicks,
    active_days,
    resources_accessed,
    clicks_day0_30,
    clicks_day31_60,
    at_risk
)
ON public.day60_model_dataset
TO mac5043_trainer;


-- Verify that the training role cannot access final_result
-- or any other public modelling or raw data relation.

DO $$
BEGIN
    IF has_column_privilege(
        'mac5043_trainer',
        'public.day60_model_dataset',
        'final_result',
        'SELECT'
    ) THEN
        RAISE EXCEPTION
            'Unexpected original outcome access';
    END IF;

    IF has_table_privilege(
        'mac5043_trainer',
        'public.day60_model_dataset',
        'SELECT'
    ) THEN
        RAISE EXCEPTION
            'Unexpected unrestricted table-level SELECT';
    END IF;

    IF EXISTS (
        SELECT 1
        FROM pg_class c
        JOIN pg_namespace n
          ON n.oid = c.relnamespace
        WHERE n.nspname = 'public'
          AND c.relkind IN ('r', 'p', 'v', 'm', 'f')
          AND c.relname <> 'day60_model_dataset'
          AND has_any_column_privilege(
              'mac5043_trainer',
              c.oid,
              'SELECT'
          )
    ) THEN
        RAISE EXCEPTION
            'Unexpected read access to another public relation';
    END IF;

    IF has_any_column_privilege(
        'mac5043_trainer',
        'public.day60_model_dataset',
        'INSERT'
    )
    OR has_any_column_privilege(
        'mac5043_trainer',
        'public.day60_model_dataset',
        'UPDATE'
    )
    OR has_table_privilege(
        'mac5043_trainer',
        'public.day60_model_dataset',
        'DELETE'
    )
    THEN
        RAISE EXCEPTION
            'Unexpected modelling data modification access';
    END IF;

    IF has_schema_privilege(
        'mac5043_trainer',
        'public',
        'CREATE'
    ) THEN
        RAISE EXCEPTION
            'Unexpected public schema creation access';
    END IF;
END
$$;


COMMIT;


-- Display aggregate configuration verification.

SELECT
    current_database() AS database,
    'mac5043_trainer' AS training_role,
    has_column_privilege(
        'mac5043_trainer',
        'public.day60_model_dataset',
        'id_student',
        'SELECT'
    ) AS identifier_read,
    has_column_privilege(
        'mac5043_trainer',
        'public.day60_model_dataset',
        'at_risk',
        'SELECT'
    ) AS label_read,
    has_column_privilege(
        'mac5043_trainer',
        'public.day60_model_dataset',
        'final_result',
        'SELECT'
    ) AS original_outcome_read;

SELECT
    'PR6 restricted training grants: PASSED'
    AS verification;