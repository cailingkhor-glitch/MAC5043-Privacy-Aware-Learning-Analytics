
# MAC5043 Final Case Study
# Phase 28: One-command reproducibility
# Original database and results are preserved.

param(
    [switch]$VerifyOnly
)

$ErrorActionPreference = "Stop"

$root = Split-Path -Parent $PSScriptRoot

$psql = "C:\Program Files\PostgreSQL\17\bin\psql.exe"

$db = "mac5043_final_reproduction"

$workspace = Join-Path `
    (Split-Path -Parent $root) `
    ("case_study_reproduction_" +
    (Get-Date -Format "yyyyMMdd_HHmmss"))

function Invoke-Checked {

    param(
        [string]$Executable,
        [string[]]$Arguments
    )

    & $Executable @Arguments

    if ($LASTEXITCODE -ne 0) {
        throw "Execution failed: $Executable (exit $LASTEXITCODE)"
    }
}

function Invoke-Python {

    param([string[]]$Arguments)

    Invoke-Checked `
        -Executable $python `
        -Arguments $Arguments
}

$oldPassword = $env:PGPASSWORD
$oldDatabase = $env:OULAD_DB
$oldSSLMode = $env:PGSSLMODE

Push-Location $root

try {

    Write-Host "========================================"
    Write-Host "MAC5043 FINAL CASE STUDY"
    Write-Host "REPRODUCIBILITY WORKFLOW"
    Write-Host "========================================"

    # 1. Verify dataset integrity.

    Write-Host "`nSTAGE 1: Dataset verification"

    $expected = @(
        "assessments.csv",
        "courses.csv",
        "studentAssessment.csv",
        "studentInfo.csv",
        "studentRegistration.csv",
        "studentVle.csv",
        "vle.csv"
    )

    $manifest = @(
        Get-Content "dataset_sha256.txt" |
        Where-Object { $_.Trim() -ne "" }
    )

    if ($manifest.Count -ne 7) {
        throw "Expected seven dataset checksums."
    }

    $verified = @()

    foreach ($line in $manifest) {

        if ($line -notmatch `
            '^([a-fA-F0-9]{64})\s+data/([A-Za-z]+\.csv)$') {

            throw "Invalid checksum entry."
        }

        $expectedHash = $Matches[1]
        $filename = $Matches[2]

        if ($filename -notin $expected) {
            throw "Unexpected dataset file: $filename"
        }

        if ($filename -in $verified) {
            throw "Duplicate checksum entry."
        }

        $path = Join-Path $root "data\$filename"

        if (-not (Test-Path $path)) {
            throw "Missing dataset: $filename"
        }

        $actualHash = (
            Get-FileHash `
                -LiteralPath $path `
                -Algorithm SHA256
        ).Hash

        if ($actualHash -ne $expectedHash) {
            throw "Checksum mismatch: $filename"
        }

        $verified += $filename

        Write-Host "$filename : PASSED"
    }

    Write-Host "Dataset checksums: 7/7 PASSED"

    # 2. Prepare isolated workspace.

    Write-Host "`nSTAGE 2: Isolated workspace"

    if (Test-Path $workspace) {
        throw "Reproduction workspace already exists."
    }

    New-Item `
        -ItemType Directory `
        -Path $workspace | Out-Null

    foreach ($folder in @(
        "src", "sql", "configs", "tests",
        "scripts", "compliance"
    )) {

        Copy-Item `
            -LiteralPath (Join-Path $root $folder) `
            -Destination $workspace `
            -Recurse
    }

    foreach ($file in @(
        "requirements-case-study.txt",
        "requirements-case-study-pinned.txt",
        "dataset_sha256.txt"
    )) {

        Copy-Item `
            -LiteralPath (Join-Path $root $file) `
            -Destination $workspace
    }

    New-Item `
        -ItemType Directory `
        -Path (Join-Path $workspace "results") |
        Out-Null

    New-Item `
        -ItemType Directory `
        -Path (Join-Path $workspace "data") |
        Out-Null

    foreach ($filename in $expected) {

        Copy-Item `
            -LiteralPath (Join-Path $root "data\$filename") `
            -Destination (Join-Path $workspace "data")
    }

    Set-Location $workspace

    # 3. Prepare Python environment.

    Write-Host "`nSTAGE 3: Python dependencies"

    Invoke-Checked `
        -Executable "py" `
        -Arguments @(
            "-3.13", "-m", "venv", ".venv"
        )

    $python = Join-Path `
        $workspace ".venv\Scripts\python.exe"

    Invoke-Python -Arguments @(
        "-m", "pip", "install",
        "--extra-index-url",
        "https://download.pytorch.org/whl/cpu",
        "-r", "requirements-case-study-pinned.txt"
    )

    Invoke-Python -Arguments @(
        "-m", "pip", "check"
    )

    if ($VerifyOnly) {

        Invoke-Python -Arguments @(
            "-m", "pytest",
            "tests/test_privacy_controls.py",
            "-v"
        )

        Write-Host "`nEnvironment verification: PASSED"
        Write-Host "Full experimental reproduction: NOT RUN"
        Write-Host "Workspace: $workspace"

        return
    }

    # 4. Connect to PostgreSQL.

    Write-Host "`nSTAGE 4: PostgreSQL setup"

    if (-not (Test-Path $psql)) {
        throw "PostgreSQL executable not found."
    }

    $secure = Read-Host `
        "PostgreSQL password" `
        -AsSecureString

    $ptr = [Runtime.InteropServices.Marshal]::
        SecureStringToBSTR($secure)

    try {

        $env:PGPASSWORD = `
            [Runtime.InteropServices.Marshal]::
            PtrToStringBSTR($ptr)

    }
    finally {

        [Runtime.InteropServices.Marshal]::
            ZeroFreeBSTR($ptr)
    }

    $env:PGSSLMODE = "require"

    $existing = & $psql `
        -X -h localhost -p 5432 `
        -U postgres -d postgres `
        -tA -c `
        "SELECT 1 FROM pg_database WHERE datname='$db';"

    if ($LASTEXITCODE -ne 0) {
        throw "PostgreSQL connection failed."
    }

    if (($existing | Out-String).Trim() -eq "1") {
        throw "Reproduction database already exists."
    }

    Invoke-Checked `
        -Executable $psql `
        -Arguments @(
            "-X", "-h", "localhost",
            "-p", "5432", "-U", "postgres",
            "-d", "postgres",
            "-v", "ON_ERROR_STOP=1",
            "-c", "CREATE DATABASE $db;"
        )

    $env:OULAD_DB = $db

    # 5. Import dataset and create features.

    Write-Host "`nSTAGE 5: Database preparation"

    $sqlFiles = @(
        "sql/create_tables.sql",
        "sql/import_case_study.sql",
        "sql/create_day60_cohort.sql",
        "sql/create_day60_features.sql",
        "sql/create_model_dataset.sql"
    )

    foreach ($file in $sqlFiles) {

        Write-Host "Running $file"

        Invoke-Checked `
            -Executable $psql `
            -Arguments @(
                "-X", "-h", "localhost",
                "-p", "5432", "-U", "postgres",
                "-d", $db,
                "-v", "ON_ERROR_STOP=1",
                "-1", "-f", $file
            )
    }

    $count = & $psql `
        -X -h localhost -p 5432 `
        -U postgres -d $db -tA `
        -c "SELECT COUNT(*) FROM public.day60_model_dataset;"

    if ($LASTEXITCODE -ne 0) {
        throw "Dataset verification failed."
    }

    if (($count | Out-String).Trim() -ne "23977") {
        throw "Unexpected modelling dataset count."
    }

    Write-Host "Dataset records: 23977 - PASSED"

    # 6. Model training and membership inference.

    Write-Host "`nSTAGE 6: Experimental reproduction"

    $groups = @(

        @{
            suffix = "random_forest"
            ids = @(
                "E01","E02","E03","E22","E23"
            )
        },

        @{
            suffix = "neural_network"
            ids = @(
                "E04","E05","E06","E24","E25"
            )
        },

        @{
            suffix = "dp_sgd"
            ids = @(
                "E07","E08","E09","E10",
                "E11","E12","E13","E14",
                "E15","E16","E17","E18",
                "E26","E27","E28","E29",
                "E30","E31","E32","E33"
            )
        },

        @{
            suffix = "fedavg"
            ids = @(
                "E19","E20","E21","E34","E35"
            )
        }
    )

    foreach ($group in $groups) {

        $suffix = $group.suffix

        foreach ($id in $group.ids) {

            Write-Host "Training $id - $suffix"

            Invoke-Python -Arguments @(
                "src/train_$suffix.py",
                "--run-id", $id
            )
        }

        foreach ($id in $group.ids) {

            Write-Host "Membership inference $id"

            Invoke-Python -Arguments @(
                "src/evaluate_mia_$suffix.py",
                "--run-id", $id
            )
        }
    }

    # 7. Statistical summaries and privacy evidence.

    Write-Host "`nSTAGE 7: Statistical analysis"

    $analysisScripts = @(
        "summarise_random_forest.py",
        "summarise_neural_network.py",
        "summarise_dp_sgd.py",
        "summarise_fedavg.py",
        "summarise_mia.py",
        "verify_privacy_accounting.py",
        "compare_results.py",
        "generate_tables.py",
        "generate_figures.py",
        "analyse_hypotheses.py",
        "compare_statistical_significance.py"
    )

    foreach ($script in $analysisScripts) {

        Invoke-Python -Arguments @(
            "src/$script"
        )
    }

    # 8. Supplementary evaluations.

    Write-Host "`nSTAGE 8: Efficiency and fairness"

    foreach ($id in @("S01", "S02")) {

        Invoke-Python -Arguments @(
            "src/evaluate_efficiency_fairness.py",
            "--run-id", $id
        )
    }

    # 9. Privacy control tests.

    Write-Host "`nSTAGE 9: Privacy control tests"

    Invoke-Python -Arguments @(
        "-m", "pytest",
        "tests/test_privacy_controls.py",
        "-v"
    )

    # 10. Verify expected result counts.

    Write-Host "`nSTAGE 10: Final verification"

    $originals = @(
        Get-ChildItem "results\E*.json" |
        Where-Object {
            $_.Name -notmatch "_mia_"
        }
    )

    $mia = @(
        Get-ChildItem "results\E*_mia_*.json"
    )

    if ($originals.Count -ne 35) {
        throw "Expected 35 training results."
    }

    if ($mia.Count -ne 35) {
        throw "Expected 35 MIA results."
    }

    Write-Host "========================================"
    Write-Host "REPRODUCTION COMPLETED"
    Write-Host "Training results: 35/35"
    Write-Host "MIA results: 35/35"
    Write-Host "Supplementary evaluations: 2"
    Write-Host "Original database preserved."
    Write-Host "Original results preserved."
    Write-Host "Workspace: $workspace"
    Write-Host "Database: $db"
    Write-Host "========================================"

}
finally {

    $env:PGPASSWORD = $oldPassword
    $env:OULAD_DB = $oldDatabase
    $env:PGSSLMODE = $oldSSLMode

    Pop-Location
}
