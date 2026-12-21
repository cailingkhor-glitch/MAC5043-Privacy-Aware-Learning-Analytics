\set ON_ERROR_STOP on

BEGIN READ ONLY;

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
UNION ALL
SELECT 'modelling_records', COUNT(*) FROM public.day60_model_dataset
UNION ALL
SELECT 'unique_students', COUNT(DISTINCT id_student)
FROM public.day60_model_dataset
ORDER BY 1;

SELECT
    c.relname,
    p.conname,
    p.contype,
    p.convalidated,
    pg_get_constraintdef(p.oid)
FROM pg_constraint p
JOIN pg_class c ON c.oid = p.conrelid
JOIN pg_namespace n ON n.oid = c.relnamespace
WHERE n.nspname = 'public'
ORDER BY c.relname, p.conname;

SELECT table_name, column_name, data_type, is_nullable
FROM information_schema.columns
WHERE table_schema = 'public'
ORDER BY table_name, ordinal_position;

\ir ../../sql/verify_case_study_integrity.sql

ROLLBACK;