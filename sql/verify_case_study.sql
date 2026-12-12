-- MAC5043 Final Case Study
-- Verify OULAD database record counts

SELECT 'courses' AS table_name, COUNT(*) AS row_count
FROM courses

UNION ALL
SELECT 'studentInfo', COUNT(*)
FROM "studentInfo"

UNION ALL
SELECT 'studentRegistration', COUNT(*)
FROM "studentRegistration"

UNION ALL
SELECT 'assessments', COUNT(*)
FROM assessments

UNION ALL
SELECT 'studentAssessment', COUNT(*)
FROM "studentAssessment"

UNION ALL
SELECT 'vle', COUNT(*)
FROM vle

UNION ALL
SELECT 'studentVle', COUNT(*)
FROM "studentVle";
