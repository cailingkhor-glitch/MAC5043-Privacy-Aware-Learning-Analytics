import csv
from pathlib import Path

data = Path("data")


def read_rows(name):
    with (data / name).open(
        encoding="utf-8-sig", newline=""
    ) as file:
        yield from csv.DictReader(file)


def student_key(row):
    return (
        row["code_module"],
        row["code_presentation"],
        row["id_student"],
    )


def nullable_int(value):
    return None if value in ("", "?") else int(value)


students = {
    student_key(row)
    for row in read_rows("studentInfo.csv")
}

distinct_students = len({
    key[2] for key in students
})

joined_registrations = 0
eligible_day60 = 0

for row in read_rows("studentRegistration.csv"):

    if student_key(row) in students:
        joined_registrations += 1

    registration = nullable_int(row["date_registration"])
    unregistration = nullable_int(row["date_unregistration"])

    if (
        (registration is None or registration <= 60)
        and
        (unregistration is None or unregistration > 60)
    ):
        eligible_day60 += 1

with (data / "studentVle.csv").open(
    encoding="utf-8-sig", newline=""
) as file:

    reader = csv.reader(file)
    date_index = next(reader).index("date")

    vle_day60 = sum(
        int(row[date_index]) <= 60
        for row in reader
    )

# Reference values from the executed PostgreSQL tests.
checks = [
    ("Joined registrations", joined_registrations, 32593),
    ("Distinct students", distinct_students, 28785),
    ("Eligible Day-60 records", eligible_day60, 26353),
    ("VLE records by Day 60", vle_day60, 4499256),
]

passed = 0

print("MAC5043 FR3 INDEPENDENT SQL VERIFICATION")

for name, actual, expected in checks:

    status = "PASSED" if actual == expected else "FAILED"

    print(
        f"{name}: Python={actual}, "
        f"SQL={expected} - {status}"
    )

    passed += actual == expected

print(f"Verification checks: {passed}/4")

if passed != 4:
    raise SystemExit(1)

print("FINAL FR3 VERIFICATION: PASSED")