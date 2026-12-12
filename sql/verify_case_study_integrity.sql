-- MAC5043 Final Case Study
-- Relational integrity verification

SELECT 'Unmatched student registrations' AS integrity_check,
       COUNT(*) AS invalid_records
FROM "studentRegistration" r
WHERE NOT EXISTS (
    SELECT 1 FROM "studentInfo" s
    WHERE s.code_module = r.code_module
      AND s.code_presentation = r.code_presentation
      AND s.id_student = r.id_student
)

UNION ALL

SELECT 'Invalid assessment references', COUNT(*)
FROM "studentAssessment" sa
WHERE NOT EXISTS (
    SELECT 1 FROM assessments a
    WHERE a.id_assessment = sa.id_assessment
)

UNION ALL

SELECT 'Invalid assessment student references', COUNT(*)
FROM "studentAssessment" sa
JOIN assessments a
    ON a.id_assessment = sa.id_assessment
WHERE NOT EXISTS (
    SELECT 1 FROM "studentInfo" s
    WHERE s.id_student = sa.id_student
      AND s.code_module = a.code_module
      AND s.code_presentation = a.code_presentation
)

UNION ALL

SELECT 'Invalid VLE site references', COUNT(*)
FROM "studentVle" sv
WHERE NOT EXISTS (
    SELECT 1 FROM vle v
    WHERE v.id_site = sv.id_site
      AND v.code_module = sv.code_module
      AND v.code_presentation = sv.code_presentation
)

UNION ALL

SELECT 'Invalid VLE student references', COUNT(*)
FROM "studentVle" sv
WHERE NOT EXISTS (
    SELECT 1 FROM "studentInfo" s
    WHERE s.id_student = sv.id_student
      AND s.code_module = sv.code_module
      AND s.code_presentation = sv.code_presentation
);
