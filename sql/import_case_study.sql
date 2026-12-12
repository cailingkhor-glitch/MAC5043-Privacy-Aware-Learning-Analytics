-- MAC5043 Final Case Study
-- OULAD dataset import
-- PostgreSQL 17.12
-- Missing-value normalisation: '?' to SQL NULL
-- Run only against newly created, empty tables.

\copy courses FROM 'data/courses.csv' WITH (FORMAT csv, HEADER true, NULL '?')

\copy "studentInfo" FROM 'data/studentInfo.csv' WITH (FORMAT csv, HEADER true, NULL '?', FORCE_NULL (imd_band))

\copy "studentRegistration" FROM 'data/studentRegistration.csv' WITH (FORMAT csv, HEADER true, NULL '?', FORCE_NULL (date_registration, date_unregistration))

\copy assessments FROM 'data/assessments.csv' WITH (FORMAT csv, HEADER true, NULL '?', FORCE_NULL (date))

\copy vle FROM 'data/vle.csv' WITH (FORMAT csv, HEADER true, NULL '?', FORCE_NULL (week_from, week_to))

\copy "studentAssessment" FROM 'data/studentAssessment.csv' WITH (FORMAT csv, HEADER true, NULL '?', FORCE_NULL (score))

\copy "studentVle" (code_module, code_presentation, id_student, id_site, date, sum_click) FROM 'data/studentVle.csv' WITH (FORMAT csv, HEADER true, NULL '?')