-- MAC5043 Final Case Study
-- Missing-value verification

SELECT 'assessments.date' AS field,
       COUNT(*) - COUNT(date) AS missing_count
FROM assessments

UNION ALL
SELECT 'studentAssessment.score',
       COUNT(*) - COUNT(score)
FROM "studentAssessment"

UNION ALL
SELECT 'studentInfo.imd_band',
       COUNT(*) - COUNT(imd_band)
FROM "studentInfo"

UNION ALL
SELECT 'studentRegistration.date_registration',
       COUNT(*) - COUNT(date_registration)
FROM "studentRegistration"

UNION ALL
SELECT 'studentRegistration.date_unregistration',
       COUNT(*) - COUNT(date_unregistration)
FROM "studentRegistration"

UNION ALL
SELECT 'vle.week_from',
       COUNT(*) - COUNT(week_from)
FROM vle

UNION ALL
SELECT 'vle.week_to',
       COUNT(*) - COUNT(week_to)
FROM vle;
