# MAC5043 Final Case Study
# Phase 7.17: Complete configurable isolated reproduction
# Stages 1-15
# Original database and experimental results are preserved.

param(
    [string]$DatabaseName = "mac5043_final_reproduction_phase7",
    [switch]$VerifyOnly,
    [switch]$DryRun
)

$ErrorActionPreference = "Stop"

$root = Split-Path -Parent $PSScriptRoot
$psql = "C:\Program Files\PostgreSQL\17\bin\psql.exe"
$db = $DatabaseName

# Validate isolated reproduction database name.

if ($db -cnotmatch '\Amac5043_final_reproduction(?:_[a-z0-9_]+)?\z') {
    throw "Unsafe database name. An isolated reproduction database is required."
}

if ($db.Length -gt 63) {
    throw "Database name exceeds PostgreSQL identifier limit."
}

$privateRoot = Join-Path $env:USERPROFILE "MAC5043_Private_Evidence"

$workspace = Join-Path $privateRoot (
    "case_study_reproduction_" +
    (Get-Date -Format "yyyyMMdd_HHmmss") +
    "_" +
    [Guid]::NewGuid().ToString("N").Substring(0,8)
)

# Configuration-only dry run.

if ($DryRun) {

    Write-Host "========================================"
    Write-Host "MAC5043 REPRODUCTION CONFIGURATION"
    Write-Host "========================================"

    Write-Host "Database: $db"
    Write-Host "Database name validation: PASSED"
    Write-Host "Private evidence root: $privateRoot"
    Write-Host "Workspace: $workspace"

    Write-Host "Trusted TLS mode: verify-full (configured)"
    Write-Host "GSS encryption mode: disable (configured)"

    Write-Host "Database creation: NOT RUN"
    Write-Host "Workspace creation: NOT RUN"
    Write-Host "Experimental reproduction: NOT RUN"
    Write-Host "Baseline tuning: NOT RUN"
    Write-Host "Low-FPR evaluation: NOT RUN"
    Write-Host "Efficiency and scalability profiling: NOT RUN"
    Write-Host "Model storage profiling: NOT RUN"
    Write-Host "Final supplementary verification: NOT RUN"
    Write-Host "PR7 synthetic verification: NOT RUN"

    Write-Host "DRY RUN PASSED: configuration only"

    return
}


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

    param(
        [string[]]$Arguments
    )

    Invoke-Checked -Executable $python -Arguments $Arguments
}


function Get-VerifiedJson {

    param(
        [string]$Path
    )

    if (-not (Test-Path -LiteralPath $Path -PathType Leaf)) {
        throw "Required JSON file missing: $Path"
    }

    if ((Get-Item -LiteralPath $Path).Length -le 0) {
        throw "Empty JSON file: $Path"
    }

    $record = Get-Content -LiteralPath $Path -Raw |
        ConvertFrom-Json

    if ($null -eq $record) {
        throw "Invalid JSON file: $Path"
    }

    return $record
}


function Assert-FileHashes {

    param(
        [hashtable]$Hashes
    )

    foreach ($path in $Hashes.Keys) {

        if (-not (Test-Path -LiteralPath $path -PathType Leaf)) {
            throw "Protected evidence missing: $path"
        }

        $currentHash = (
            Get-FileHash -LiteralPath $path -Algorithm SHA256
        ).Hash

        if ($currentHash -ne $Hashes[$path]) {
            throw "Protected evidence modified: $path"
        }
    }
}


function Assert-DatabaseEnvironment {

    if ($env:OULAD_DB -ne $db) {
        throw "Unexpected reproduction database."
    }

    if ($env:PGSSLMODE -ne "verify-full") {
        throw "Mandatory PostgreSQL TLS is not configured."
    }

    if ($env:PGGSSENCMODE -ne "disable") {
        throw "Unexpected PostgreSQL GSS encryption mode."
    }
}


function Invoke-IsolatedSupplementary {

    param(
        [string]$ScriptPath,
        [string]$WorkspacePrefix
    )

    if (-not (Test-Path -LiteralPath $ScriptPath -PathType Leaf)) {
        throw "Supplementary script missing: $ScriptPath"
    }

    Assert-DatabaseEnvironment

    $existingWorkspaces = @(
        Get-ChildItem `
            -LiteralPath $privateRoot `
            -Directory `
            -Filter "${WorkspacePrefix}*" |
        ForEach-Object {
            $_.FullName
        }
    )

    $executionOutput = @()

    & $python -u $ScriptPath |
        ForEach-Object {

            $executionOutput += [string]$_

            Write-Host $_
        }

    $executionExitCode = $LASTEXITCODE

    if ($executionExitCode -ne 0) {
        throw "Supplementary execution failed (exit $executionExitCode)."
    }

    $reportedWorkspaces = @(
        $executionOutput |
        Where-Object {
            $_ -match "^Private workspace:\s+"
        } |
        ForEach-Object {
            ($_ -replace "^Private workspace:\s+", "").Trim()
        } |
        Select-Object -Unique
    )

    if ($reportedWorkspaces.Count -ne 1) {
        throw "Unable to identify a unique supplementary workspace."
    }

    $reportedWorkspace = [System.IO.Path]::GetFullPath(
        $reportedWorkspaces[0]
    )

    $expectedPrivateRoot = [System.IO.Path]::GetFullPath(
        $privateRoot
    ).TrimEnd('\')

    if ((Split-Path -Parent $reportedWorkspace) -ne $expectedPrivateRoot) {
        throw "Supplementary workspace is outside the private evidence root."
    }

    if ((Split-Path -Leaf $reportedWorkspace) -notlike "${WorkspacePrefix}*") {
        throw "Unexpected supplementary workspace name."
    }

    if ($reportedWorkspace -in $existingWorkspaces) {
        throw "Refusing to reuse an existing supplementary workspace."
    }

    if (-not (
        Test-Path -LiteralPath $reportedWorkspace -PathType Container
    )) {
        throw "Supplementary workspace does not exist."
    }

    Write-Host "Supplementary workspace verification: PASSED"

    return $reportedWorkspace
}


# Preserve existing environment variables.

$oldPassword = $env:PGPASSWORD
$oldDatabase = $env:OULAD_DB
$oldSSLMode = $env:PGSSLMODE
$oldGSSMode = $env:PGGSSENCMODE
$oldTrainingUser = $env:OULAD_DB_USER
$oldPGUser = $env:PGUSER
$oldRootCert = $env:PGSSLROOTCERT

Push-Location $root

try {

    Write-Host "========================================"
    Write-Host "MAC5043 FINAL CASE STUDY"
    Write-Host "REPRODUCIBILITY WORKFLOW"
    Write-Host "========================================"

    Write-Host "Database: $db"
    Write-Host "Workspace: $workspace"


    # ==========================================================
    # STAGE 1: Dataset integrity verification.
    # ==========================================================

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
        Where-Object {
            $_.Trim() -ne ""
        }
    )

    if ($manifest.Count -ne 7) {
        throw "Expected seven dataset checksums."
    }

    $verified = @()

    $datasetHashes = @{}

    foreach ($line in $manifest) {

        if ($line -notmatch '^([a-fA-F0-9]{64})\s+data/([A-Za-z]+\.csv)$') {
            throw "Invalid checksum entry."
        }

        $expectedHash = $Matches[1]
        $filename = $Matches[2]

        if ($filename -notin $expected) {
            throw "Unexpected dataset file: $filename"
        }

        if ($filename -in $verified) {
            throw "Duplicate checksum entry: $filename"
        }

        $path = Join-Path $root "data\$filename"

        if (-not (
            Test-Path -LiteralPath $path -PathType Leaf
        )) {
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

        $datasetHashes[$filename] = $expectedHash

        $verified += $filename

        Write-Host "$filename : PASSED"
    }

    Write-Host "Dataset checksums: 7/7 PASSED"


    # ==========================================================
    # STAGE 2: Prepare isolated private workspace.
    # ==========================================================

    Write-Host "`nSTAGE 2: Isolated workspace"

    if (-not (
        Test-Path `
            -LiteralPath $privateRoot `
            -PathType Container
    )) {
        throw "Existing private evidence directory required."
    }

    if (Test-Path -LiteralPath $workspace) {
        throw "Reproduction workspace already exists."
    }

    New-Item `
        -ItemType Directory `
        -Path $workspace |
        Out-Null

    foreach ($folder in @(
        "src",
        "sql",
        "configs",
        "tests",
        "scripts",
        "compliance"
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

        $copiedHash = (
            Get-FileHash `
                -LiteralPath (
                    Join-Path $workspace "data\$filename"
                ) `
                -Algorithm SHA256
        ).Hash

        if ($copiedHash -ne $datasetHashes[$filename]) {
            throw "Copied dataset checksum mismatch: $filename"
        }
    }

    Set-Location $workspace

    Write-Host "Private workspace created."
    Write-Host "Copied dataset verification: PASSED"


    # ==========================================================
    # STAGE 3: Python environment.
    # ==========================================================

    Write-Host "`nSTAGE 3: Python dependencies"

    Invoke-Checked `
        -Executable "py" `
        -Arguments @(
            "-3.13",
            "-m",
            "venv",
            ".venv"
        )

    $python = Join-Path `
        $workspace `
        ".venv\Scripts\python.exe"

    Invoke-Python -Arguments @(
        "-m",
        "pip",
        "install",
        "--extra-index-url",
        "https://download.pytorch.org/whl/cpu",
        "-r",
        "requirements-case-study-pinned.txt"
    )

    Invoke-Python -Arguments @(
        "-m",
        "pip",
        "check"
    )

    if ($VerifyOnly) {

        Invoke-Python -Arguments @(
            "-m",
            "pytest",
            "tests/test_privacy_controls.py",
            "-v"
        )

        Write-Host "`nEnvironment verification: PASSED"
        Write-Host "Full experimental reproduction: NOT RUN"
        Write-Host "Workspace: $workspace"

        return
    }


    # ==========================================================
    # STAGE 4: PostgreSQL setup.
    # ==========================================================

    Write-Host "`nSTAGE 4: PostgreSQL setup"

    if (-not (
        Test-Path -LiteralPath $psql -PathType Leaf
    )) {
        throw "PostgreSQL executable not found."
    }

    $secure = Read-Host `
        "PostgreSQL password" `
        -AsSecureString

    $ptr = [Runtime.InteropServices.Marshal]::SecureStringToBSTR(
        $secure
    )

    try {

        $env:PGPASSWORD = `
            [Runtime.InteropServices.Marshal]::PtrToStringBSTR(
                $ptr
            )
    }
    finally {

        [Runtime.InteropServices.Marshal]::ZeroFreeBSTR(
            $ptr
        )

        $secure.Dispose()
    }


    # Require trusted server certificate verification.

    if ([string]::IsNullOrWhiteSpace($env:PGSSLROOTCERT)) {

        $env:PGSSLROOTCERT = "C:/Program Files/PostgreSQL/17/data/server.crt"
    }

    if (-not (
        Test-Path -LiteralPath $env:PGSSLROOTCERT -PathType Leaf
    )) {
        throw "Trusted PostgreSQL root certificate not found."
    }

    $env:OULAD_DB_USER = "postgres"
    $env:PGUSER = "postgres"

    $env:PGSSLMODE = "verify-full"
    $env:PGGSSENCMODE = "disable"

    # Verify actual TLS connection.

    $tls = & $psql `
        -X `
        -h localhost `
        -p 5432 `
        -U postgres `
        -d postgres `
        -v ON_ERROR_STOP=1 `
        -tA `
        -c "SELECT ssl FROM pg_stat_ssl WHERE pid = pg_backend_pid();"

    if ($LASTEXITCODE -ne 0) {
        throw "PostgreSQL TLS verification failed."
    }

    if (($tls | Out-String).Trim() -ne "t") {
        throw "Mandatory TLS connection was not established."
    }

    Write-Host "PostgreSQL TLS verification: PASSED"

    # Refuse to overwrite existing database.

    $existing = & $psql `
        -X `
        -h localhost `
        -p 5432 `
        -U postgres `
        -d postgres `
        -v ON_ERROR_STOP=1 `
        -tA `
        -c "SELECT 1 FROM pg_database WHERE datname='$db';"

    if ($LASTEXITCODE -ne 0) {
        throw "PostgreSQL connection failed."
    }

    if (($existing | Out-String).Trim() -eq "1") {
        throw "Reproduction database already exists."
    }

    Invoke-Checked `
        -Executable $psql `
        -Arguments @(
            "-X",
            "-h", "localhost",
            "-p", "5432",
            "-U", "postgres",
            "-d", "postgres",
            "-v", "ON_ERROR_STOP=1",
            "-c", "CREATE DATABASE $db;"
        )

    $env:OULAD_DB = $db

    Write-Host "Isolated reproduction database created: $db"


    # ==========================================================
    # STAGE 5: Database preparation.
    # ==========================================================

    Write-Host "`nSTAGE 5: Database preparation"

    Assert-DatabaseEnvironment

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
                "-X",
                "-h", "localhost",
                "-p", "5432",
                "-U", "postgres",
                "-d", $db,
                "-v", "ON_ERROR_STOP=1",
                "-1",
                "-f", $file
            )
    }

    $count = & $psql `
        -X `
        -h localhost `
        -p 5432 `
        -U postgres `
        -d $db `
        -v ON_ERROR_STOP=1 `
        -tA `
        -c "SELECT COUNT(*) FROM public.day60_model_dataset;"

    if ($LASTEXITCODE -ne 0) {
        throw "Dataset verification failed."
    }

    if (($count | Out-String).Trim() -ne "23977") {
        throw "Unexpected modelling dataset count."
    }

    Write-Host "Dataset records: 23977 - PASSED"


    # ==========================================================
    # PR6: Restricted model training access.
    # ==========================================================

    Write-Host "`nPR6: Configuring restricted training access"

    $trainingGrantFile = "sql/grant_training_access.sql"

    if (-not (
        Test-Path -LiteralPath $trainingGrantFile -PathType Leaf
    )) {
        throw "Restricted training SQL grant file is missing."
    }

    # Apply restricted grants while authenticated
    # as the database administrator.
    # The SQL file manages its own transaction.

    Invoke-Checked `
        -Executable $psql `
        -Arguments @(
            "-X",
            "-w",
            "-h", "localhost",
            "-p", "5432",
            "-U", "postgres",
            "-d", $db,
            "-v", "ON_ERROR_STOP=1",
            "-f", $trainingGrantFile
        )

    Write-Host "Restricted training grants: PASSED"

    # Switch to the independently authenticated
    # restricted model training account.

    $trainingSecure = Read-Host `
        "mac5043_trainer password" `
        -AsSecureString

    $trainingPtr = `
        [Runtime.InteropServices.Marshal]::SecureStringToBSTR(
            $trainingSecure
        )

    try {

        $env:PGPASSWORD = `
            [Runtime.InteropServices.Marshal]::PtrToStringBSTR(
                $trainingPtr
            )
    }
    finally {

        [Runtime.InteropServices.Marshal]::ZeroFreeBSTR(
            $trainingPtr
        )

        $trainingSecure.Dispose()
    }

    $env:OULAD_DB_USER = "mac5043_trainer"
    $env:PGUSER = "mac5043_trainer"

    $env:PGSSLMODE = "verify-full"
    $env:PGGSSENCMODE = "disable"

    # Verify independent restricted login, trusted TLS
    # and the modelling dataset integrity.

    $restrictedQuery = @"
SELECT
    current_user,
    session_user,
    ssl,
    (
        SELECT COUNT(id_student)
        FROM public.day60_model_dataset
    ),
    (
        SELECT COUNT(DISTINCT id_student)
        FROM public.day60_model_dataset
    )
FROM pg_stat_ssl
WHERE pid = pg_backend_pid();
"@

    $restrictedCheck = & $psql `
        -X `
        -w `
        -h localhost `
        -p 5432 `
        -U mac5043_trainer `
        -d $db `
        -v ON_ERROR_STOP=1 `
        -tA `
        -c $restrictedQuery

    if ($LASTEXITCODE -ne 0) {

        throw "Restricted training login failed."
    }

    $expectedRestrictedCheck = `
        "mac5043_trainer|mac5043_trainer|t|23977|23977"

    if (
        ($restrictedCheck | Out-String).Trim() `
        -ne $expectedRestrictedCheck
    ) {

        throw "Restricted training identity, TLS or dataset verification failed."
    }

    Write-Host "Restricted database login: PASSED"
    Write-Host "Restricted trusted TLS: PASSED"
    Write-Host "Restricted dataset records: 23977 - PASSED"
    Write-Host "Model training account: mac5043_trainer"
    Write-Host "PR6 restricted reproduction configuration: PASSED"



    # ==========================================================
    # STAGE 6: Original experimental reproduction.
    # ==========================================================

    Write-Host "`nSTAGE 6: Experimental reproduction"

    Assert-DatabaseEnvironment

    $groups = @(

        @{
            suffix = "random_forest"
            ids = @(
                "E01", "E02", "E03",
                "E22", "E23"
            )
        },

        @{
            suffix = "neural_network"
            ids = @(
                "E04", "E05", "E06",
                "E24", "E25"
            )
        },

        @{
            suffix = "dp_sgd"
            ids = @(
                "E07", "E08", "E09",
                "E10", "E11", "E12",
                "E13", "E14", "E15",
                "E16", "E17", "E18",
                "E26", "E27", "E28",
                "E29", "E30", "E31",
                "E32", "E33"
            )
        },

        @{
            suffix = "fedavg"
            ids = @(
                "E19", "E20", "E21",
                "E34", "E35"
            )
        }
    )

    $trainingCompleted = 0
    $miaCompleted = 0

    foreach ($group in $groups) {

        $suffix = $group.suffix

        foreach ($id in $group.ids) {

            Write-Host "`nTraining $id - $suffix"

            Invoke-Python -Arguments @(
                "src/train_$suffix.py",
                "--run-id",
                $id
            )

            $trainingCompleted++

            Write-Host "Training progress: $trainingCompleted/35"
        }

        foreach ($id in $group.ids) {

            Write-Host "`nMembership inference $id"

            Invoke-Python -Arguments @(
                "src/evaluate_mia_$suffix.py",
                "--run-id",
                $id
            )

            $miaCompleted++

            Write-Host "MIA progress: $miaCompleted/35"
        }
    }

    if ($trainingCompleted -ne 35) {
        throw "Expected 35 completed training runs."
    }

    if ($miaCompleted -ne 35) {
        throw "Expected 35 completed MIA runs."
    }


    # ==========================================================
    # STAGE 7: Statistical analysis.
    # ==========================================================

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

        Write-Host "Running $script"

        Invoke-Python -Arguments @(
            "src/$script"
        )
    }


    # ==========================================================
    # STAGE 8: Efficiency and fairness.
    # ==========================================================

    Write-Host "`nSTAGE 8: Efficiency and fairness"

    Assert-DatabaseEnvironment

    foreach ($id in @("S01", "S02")) {

        Invoke-Python -Arguments @(
            "src/evaluate_efficiency_fairness.py",
            "--run-id",
            $id
        )
    }


    # ==========================================================
    # STAGE 9: Privacy control tests.
    # ==========================================================

    Write-Host "`nSTAGE 9: Privacy control tests"

    Invoke-Python -Arguments @(
        "-m",
        "pytest",
        "tests/test_privacy_controls.py",
        "-v"
    )


    # ==========================================================
    # STAGE 10: Final original result verification.
    # ==========================================================

    Write-Host "`nSTAGE 10: Original result verification"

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

    # Verify expected experiment files and database provenance.

    foreach ($group in $groups) {

        $suffix = $group.suffix

        foreach ($id in $group.ids) {

            $trainingPath = Join-Path `
                $workspace `
                "results\${id}_${suffix}.json"

            $miaPath = Join-Path `
                $workspace `
                "results\${id}_mia_${suffix}.json"

            foreach ($resultPath in @(
                $trainingPath,
                $miaPath
            )) {

                $result = Get-VerifiedJson -Path $resultPath

                if ($result.run_id -ne $id) {
                    throw "Experiment ID mismatch: $resultPath"
                }

                if ($result.database -ne $db) {
                    throw "Database provenance mismatch: $resultPath"
                }
            }
        }
    }

    Write-Host "Experiment ID verification: PASSED"
    Write-Host "Database provenance verification: PASSED"


    # ==========================================================
    # STAGE 11: Validation-only baseline tuning.
    # ==========================================================

    Write-Host "`nSTAGE 11: Baseline tuning"

    Assert-DatabaseEnvironment

    $tuningScript = Join-Path `
        $workspace `
        "src\tune_baselines.py"

    if (-not (
        Test-Path `
            -LiteralPath $tuningScript `
            -PathType Leaf
    )) {
        throw "Baseline tuning script not found."
    }

    $tuningResult = Join-Path `
        $workspace `
        "results\baseline_tuning_validation.json"

    if (Test-Path -LiteralPath $tuningResult) {
        throw "Refusing to overwrite baseline tuning results."
    }

    # Preserve hashes of the original reproduced experiments.

    $experimentHashes = @{}

    foreach ($file in @($originals + $mia)) {

        $experimentHashes[$file.FullName] = (
            Get-FileHash `
                -LiteralPath $file.FullName `
                -Algorithm SHA256
        ).Hash
    }

    if ($experimentHashes.Count -ne 70) {
        throw "Expected 70 original experimental result hashes."
    }

    Write-Host "Baseline tuning database: $db"

    # Execute actual baseline tuning.

    Invoke-Python -Arguments @(
        "src/tune_baselines.py"
    )

    $tuningData = Get-VerifiedJson -Path $tuningResult

    if (
        $tuningData.PSObject.Properties.Name -notcontains "database"
    ) {
        throw "Baseline tuning JSON does not expose database provenance."
    }

    if ($tuningData.database -ne $db) {
        throw "Baseline tuning database provenance mismatch."
    }

    Write-Host "Baseline tuning database provenance: PASSED"

    # Verify that baseline tuning did not modify
    # any of the 70 reproduced experimental results.

    Assert-FileHashes -Hashes $experimentHashes

    Write-Host "Baseline tuning execution: PASSED"
    Write-Host "Baseline tuning JSON verification: PASSED"
    Write-Host "Original reproduced result integrity: 70/70 PASSED"

    Write-Host "Baseline tuning evidence: $tuningResult"


    # ==========================================================
    # STAGE 12: Supplementary low-FPR membership inference.
    # ==========================================================

    Write-Host "`nSTAGE 12: Low-FPR membership inference"

    Assert-DatabaseEnvironment

    $lowFprScript = Join-Path `
        $workspace `
        "scripts\evaluate_low_fpr.py"

    $lowFprSummaryScript = Join-Path `
        $workspace `
        "src\summarise_mia_low_fpr.py"

    foreach ($scriptPath in @(
        $lowFprScript,
        $lowFprSummaryScript
    )) {

        if (-not (
            Test-Path `
                -LiteralPath $scriptPath `
                -PathType Leaf
        )) {
            throw "Required low-FPR script missing: $scriptPath"
        }
    }

    # Preserve baseline tuning evidence.

    $tuningHashBeforeLowFpr = (
        Get-FileHash `
            -LiteralPath $tuningResult `
            -Algorithm SHA256
    ).Hash

    Write-Host "Low-FPR database: $db"
    Write-Host "Expected supplementary experiments: 35"

    # Execute all 35 supplementary experiments.
    # No dry-run argument is used.

    $lowFprWorkspace = Invoke-IsolatedSupplementary `
        -ScriptPath $lowFprScript `
        -WorkspacePrefix "mia_low_fpr_"

    Write-Host "Low-FPR workspace verification: PASSED"

    $lowFprResultsDir = Join-Path `
        $lowFprWorkspace `
        "results"

    if (-not (
        Test-Path `
            -LiteralPath $lowFprResultsDir `
            -PathType Container
    )) {
        throw "Low-FPR results directory not found."
    }

    $lowFprFiles = @(
        Get-ChildItem `
            -LiteralPath $lowFprResultsDir `
            -Filter "E*_mia_*.json" `
            -File
    )

    if ($lowFprFiles.Count -ne 35) {
        throw "Expected 35 supplementary low-FPR results."
    }

    $lowFprExpectedIds = @(
        1..35 | ForEach-Object {
            "E{0:D2}" -f $_
        }
    )

    $lowFprActualIds = @()

    foreach ($file in $lowFprFiles) {

        $record = Get-VerifiedJson -Path $file.FullName

        if ($record.database -ne $db) {
            throw "Low-FPR database provenance mismatch."
        }

        if ($record.run_id -notin $lowFprExpectedIds) {
            throw "Unexpected low-FPR experiment ID."
        }

        if ($record.run_id -in $lowFprActualIds) {
            throw "Duplicate low-FPR experiment ID."
        }

        $lowFprActualIds += $record.run_id
    }

    if ($lowFprActualIds.Count -ne 35) {
        throw "Incomplete supplementary experiment coverage."
    }

    Write-Host "Low-FPR experiment verification: 35/35 PASSED"
    Write-Host "Low-FPR database provenance: PASSED"

    # Export supplementary aggregates outside the
    # main reproduction workspace.

    $lowFprSummaryDir = Join-Path `
        $lowFprWorkspace `
        "summary"

    if (Test-Path -LiteralPath $lowFprSummaryDir) {
        throw "Refusing to overwrite low-FPR summary directory."
    }

    Invoke-Python -Arguments @(
        $lowFprSummaryScript,
        "--results-dir",
        $lowFprResultsDir,
        "--output-dir",
        $lowFprSummaryDir
    )

    # Verify all four supplementary output artifacts.

    $lowFprExpectedOutputs = @(
        "mia_low_fpr_summary.json",
        "tables_35_runs\12_membership_inference_low_fpr.csv",
        "tables_35_runs\12_membership_inference_low_fpr.md",
        "figures_35_runs\09_membership_inference_low_fpr.png"
    )

    foreach ($relativePath in $lowFprExpectedOutputs) {

        $outputPath = Join-Path `
            $lowFprSummaryDir `
            $relativePath

        if (-not (
            Test-Path `
                -LiteralPath $outputPath `
                -PathType Leaf
        )) {
            throw "Missing low-FPR output: $relativePath"
        }

        if (
            (Get-Item -LiteralPath $outputPath).Length -le 0
        ) {
            throw "Empty low-FPR output: $relativePath"
        }

        Write-Host "Verified: $relativePath"
    }

    $lowFprSummaryPath = Join-Path `
        $lowFprSummaryDir `
        "mia_low_fpr_summary.json"

    $lowFprSummary = Get-VerifiedJson `
        -Path $lowFprSummaryPath

    if ($lowFprSummary.completed_runs -ne 35) {
        throw "Unexpected low-FPR completed run count."
    }

    if ($lowFprSummary.configurations -ne 7) {
        throw "Unexpected low-FPR configuration count."
    }

    if ($lowFprSummary.seeds_per_configuration -ne 5) {
        throw "Unexpected low-FPR seed count."
    }

    if ($lowFprSummary.original_experiments_replaced -ne $false) {
        throw "Original experiments must not be replaced."
    }

    if ($lowFprSummary.mia_statistics_formal_dp -ne $false) {
        throw "Unexpected formal DP claim for empirical MIA statistics."
    }

    if (@($lowFprSummary.runs).Count -ne 35) {
        throw "Incomplete low-FPR summary records."
    }

    # Recheck all 70 original experimental results.

    Assert-FileHashes -Hashes $experimentHashes

    # Verify that baseline tuning evidence remains unchanged.

    $tuningHashAfterLowFpr = (
        Get-FileHash `
            -LiteralPath $tuningResult `
            -Algorithm SHA256
    ).Hash

    if ($tuningHashAfterLowFpr -ne $tuningHashBeforeLowFpr) {
        throw "Baseline tuning evidence was modified."
    }

    Write-Host "Low-FPR execution: PASSED"
    Write-Host "Low-FPR results: 35/35 PASSED"
    Write-Host "Low-FPR configurations: 7/7 PASSED"
    Write-Host "Low-FPR output artifacts: 4/4 PASSED"
    Write-Host "Original reproduced result integrity: 70/70 PASSED"
    Write-Host "Baseline tuning evidence integrity: PASSED"
    Write-Host "Low-FPR evidence: $lowFprSummaryDir"


    # ==========================================================
    # STAGE 13: Computational efficiency and scalability.
    # ==========================================================

    Write-Host "`nSTAGE 13: Efficiency and scalability"

    Assert-DatabaseEnvironment

    $profilingScript = Join-Path `
        $workspace `
        "scripts\profile_case_study.py"

    if (-not (
        Test-Path `
            -LiteralPath $profilingScript `
            -PathType Leaf
    )) {
        throw "Computational profiling script not found."
    }

    # Expected representative experiments.

    $profilingExpected = @{
        E01  = "random_forest"
        E04  = "neural_network"
        E07  = "dp_sgd"
        E10  = "dp_sgd"
        E13  = "dp_sgd"
        E16  = "dp_sgd"
        E19  = "fedavg"
        SC01 = "fedavg"
        SC02 = "fedavg"
        SC03 = "fedavg"
    }

    # Preserve all previously generated supplementary evidence.

    $supplementaryHashesBeforeProfiling = @{}

    $protectedSupplementaryFiles = @(

        Get-Item `
            -LiteralPath $tuningResult

        Get-ChildItem `
            -LiteralPath $lowFprResultsDir `
            -File `
            -Recurse

        Get-ChildItem `
            -LiteralPath $lowFprSummaryDir `
            -File `
            -Recurse
    )

    foreach ($file in $protectedSupplementaryFiles) {

        $supplementaryHashesBeforeProfiling[$file.FullName] = (
            Get-FileHash `
                -LiteralPath $file.FullName `
                -Algorithm SHA256
        ).Hash
    }

    Write-Host "Profiling database: $db"
    Write-Host "Expected profiling experiments: 10"

    # Execute all 10 actual profiling experiments.

    $profilingWorkspace = Invoke-IsolatedSupplementary `
        -ScriptPath $profilingScript `
        -WorkspacePrefix "profiling_"

    Write-Host "Profiling workspace verification: PASSED"

    $profilingResultsDir = Join-Path `
        $profilingWorkspace `
        "results"

    if (-not (
        Test-Path `
            -LiteralPath $profilingResultsDir `
            -PathType Container
    )) {
        throw "Profiling results directory not found."
    }

    $profilingFiles = @(
        Get-ChildItem `
            -LiteralPath $profilingResultsDir `
            -Filter "profile_*.json" `
            -File
    )

    if ($profilingFiles.Count -ne 10) {
        throw "Expected exactly 10 profiling results."
    }

    $profilingActualIds = @()

    foreach ($file in $profilingFiles) {

        $record = Get-VerifiedJson `
            -Path $file.FullName

        $id = [string]$record.run_id

        if (-not $profilingExpected.ContainsKey($id)) {
            throw "Unexpected profiling experiment: $id"
        }

        if ($id -in $profilingActualIds) {
            throw "Duplicate profiling experiment: $id"
        }

        $family = $profilingExpected[$id]

        if ($file.Name -cne "profile_${id}.json") {
            throw "Profiling filename mismatch: $id"
        }

        if ($record.model_family -ne $family) {
            throw "Profiling model family mismatch: $id"
        }

        # Verify database provenance using the
        # underlying training result.

        $trainingPath = Join-Path `
            $profilingResultsDir `
            "${id}_${family}.json"

        $trainingRecord = Get-VerifiedJson `
            -Path $trainingPath

        if ($trainingRecord.database -ne $db) {
            throw "Profiling training database mismatch: $id"
        }

        if ($trainingRecord.run_id -ne $id) {
            throw "Profiling training experiment mismatch: $id"
        }

        # Verify database metadata when available
        # in the profiling JSON itself.

        if (
            $record.PSObject.Properties.Name -contains "database"
        ) {

            if ($record.database -ne $db) {
                throw "Profiling database mismatch: $id"
            }
        }

        # Verify computational measurements.

        foreach ($metric in @(
            "training_seconds",
            "process_peak_mib",
            "pipeline_seconds"
        )) {

            if ($null -eq $record.$metric) {
                throw "Missing profiling metric: $id - $metric"
            }

            $value = [double]$record.$metric

            if (
                [double]::IsNaN($value) -or
                [double]::IsInfinity($value) -or
                $value -le 0
            ) {
                throw "Invalid profiling metric: $id - $metric"
            }
        }

        # Verify scalability-specific evidence.

        if ($id -like "SC*") {

            if ($null -eq $record.clients) {
                throw "Missing client count: $id"
            }

            if ([int]$record.clients -le 0) {
                throw "Invalid scalability client count: $id"
            }

            if ($null -eq $record.test) {
                throw "Missing scalability test results: $id"
            }
        }

        $profilingActualIds += $id

        Write-Host "Verified profiling experiment: $id"
    }

    # Verify complete experiment coverage.

    foreach ($id in $profilingExpected.Keys) {

        if ($id -notin $profilingActualIds) {
            throw "Missing profiling experiment: $id"
        }
    }

    if ($profilingActualIds.Count -ne 10) {
        throw "Incomplete computational profiling coverage."
    }

    # Verify original reproduced experiment integrity.

    Assert-FileHashes -Hashes $experimentHashes

    # Verify previous supplementary evidence integrity.

    Assert-FileHashes `
        -Hashes $supplementaryHashesBeforeProfiling

    Write-Host "Computational profiling execution: PASSED"
    Write-Host "Efficiency and scalability results: 10/10 PASSED"
    Write-Host "Profiling database provenance: PASSED"
    Write-Host "Computational measurement verification: PASSED"
    Write-Host "Original reproduced result integrity: 70/70 PASSED"
    Write-Host "Previous supplementary evidence integrity: PASSED"

    Write-Host "Profiling workspace: $profilingWorkspace"
    Write-Host "Profiling evidence: $profilingResultsDir"


    # Generate supplementary computational profiling tables.

    $profilingSummaryScript = Join-Path `
        $workspace `
        "src\summarise_computational_profiling.py"

    if (-not (
        Test-Path `
            -LiteralPath $profilingSummaryScript `
            -PathType Leaf
    )) {
        throw "Computational profiling summary script missing."
    }

    $profilingSummaryDir = Join-Path `
        $profilingWorkspace `
        "summary"

    Invoke-Python -Arguments @(
        $profilingSummaryScript,
        "--results-dir",
        $profilingResultsDir,
        "--output-dir",
        $profilingSummaryDir,
        "--database",
        $db
    )

    $profilingExpectedOutputs = @(
        "tables_35_runs/10_peak_memory_comparison.csv",
        "tables_35_runs/11_fedavg_scalability.csv"
    )

    $profilingTableHashes = @{}

    foreach ($relativePath in $profilingExpectedOutputs) {

        $artifact = Join-Path `
            $profilingSummaryDir `
            $relativePath

        if (-not (
            Test-Path -LiteralPath $artifact -PathType Leaf
        )) {
            throw "Missing profiling table: $relativePath"
        }

        if ((Get-Item -LiteralPath $artifact).Length -le 0) {
            throw "Empty profiling table: $relativePath"
        }

        $profilingTableHashes[$relativePath] = (
            Get-FileHash `
                -LiteralPath $artifact `
                -Algorithm SHA256
        ).Hash
    }

    Assert-FileHashes -Hashes $experimentHashes

    Assert-FileHashes `
        -Hashes $supplementaryHashesBeforeProfiling

    Write-Host "Computational profiling tables: 2/2 PASSED"
    Write-Host "Profiling summary: $profilingSummaryDir"




    # ==========================================================
    # STAGE 14: Supplementary model storage profiling.
    # ==========================================================

    Write-Host "`nSTAGE 14: Model storage profiling"

    Assert-DatabaseEnvironment

    $storageScript = Join-Path `
        $workspace `
        "scripts\profile_model_storage.py"

    $storageSummaryScript = Join-Path `
        $workspace `
        "src\summarise_model_storage.py"

    foreach ($scriptPath in @(
        $storageScript,
        $storageSummaryScript
    )) {

        if (-not (
            Test-Path `
                -LiteralPath $scriptPath `
                -PathType Leaf
        )) {
            throw "Required storage script missing: $scriptPath"
        }
    }

    $storageExpected = @{
        E01 = "random_forest"
        E04 = "neural_network"
        E07 = "dp_sgd"
        E10 = "dp_sgd"
        E13 = "dp_sgd"
        E16 = "dp_sgd"
        E19 = "fedavg"
    }

    # Preserve previously generated supplementary evidence.

    $supplementaryHashesBeforeStorage = @{}

    $protectedStorageFiles = @(

        Get-Item `
            -LiteralPath $tuningResult

        Get-ChildItem `
            -LiteralPath $lowFprResultsDir `
            -File `
            -Recurse

        Get-ChildItem `
            -LiteralPath $lowFprSummaryDir `
            -File `
            -Recurse

        Get-ChildItem `
            -LiteralPath $profilingResultsDir `
            -File `
            -Recurse
    )

    foreach ($file in $protectedStorageFiles) {

        $supplementaryHashesBeforeStorage[$file.FullName] = (
            Get-FileHash `
                -LiteralPath $file.FullName `
                -Algorithm SHA256
        ).Hash
    }

    Write-Host "Model storage database: $db"
    Write-Host "Expected storage experiments: 7"

    # Execute actual representative model retraining
    # and in-memory storage measurements.

    $storageWorkspace = Invoke-IsolatedSupplementary `
        -ScriptPath $storageScript `
        -WorkspacePrefix "model_storage_"

    Write-Host "Storage workspace verification: PASSED"

    $storageResultsDir = Join-Path `
        $storageWorkspace `
        "results"

    if (-not (
        Test-Path `
            -LiteralPath $storageResultsDir `
            -PathType Container
    )) {
        throw "Storage results directory not found."
    }

    $storageFiles = @(
        Get-ChildItem `
            -LiteralPath $storageResultsDir `
            -Filter "profile_storage_*.json" `
            -File
    )

    if ($storageFiles.Count -ne 7) {
        throw "Expected exactly seven storage results."
    }

    $storageActualIds = @()

    foreach ($file in $storageFiles) {

        $record = Get-VerifiedJson `
            -Path $file.FullName

        $id = [string]$record.run_id

        if (-not $storageExpected.ContainsKey($id)) {
            throw "Unexpected storage experiment: $id"
        }

        if ($id -in $storageActualIds) {
            throw "Duplicate storage experiment: $id"
        }

        $family = $storageExpected[$id]

        if ($file.Name -cne "profile_storage_${id}.json") {
            throw "Storage filename mismatch: $id"
        }

        if ($record.model_family -ne $family) {
            throw "Storage model family mismatch: $id"
        }

        # Verify underlying training result provenance.

        $trainingPath = Join-Path `
            $storageResultsDir `
            "${id}_${family}.json"

        $trainingRecord = Get-VerifiedJson `
            -Path $trainingPath

        if ($trainingRecord.run_id -ne $id) {
            throw "Storage training experiment mismatch: $id"
        }

        if ($trainingRecord.database -ne $db) {
            throw "Storage training database mismatch: $id"
        }

        # Verify storage measurement fields.

        foreach ($field in @(
            "payload_storage_bytes",
            "serialized_model_bytes",
            "additional_serialized_bytes",
            "model_weights_saved_to_disk",
            "optimizer_state_included",
            "serialization_format"
        )) {

            if (
                $record.PSObject.Properties.Name `
                    -notcontains $field
            ) {
                throw "Missing storage field: $id - $field"
            }

            if ($null -eq $record.$field) {
                throw "Null storage field: $id - $field"
            }
        }

        if (
            $record.model_weights_saved_to_disk -isnot [bool] -or
            $record.model_weights_saved_to_disk
        ) {
            throw "Unexpected model weight export: $id"
        }

        if (
            $record.optimizer_state_included -isnot [bool] -or
            $record.optimizer_state_included
        ) {
            throw "Unexpected optimizer state inclusion: $id"
        }

        $payload = [long]$record.payload_storage_bytes

        $serialized = [long]$record.serialized_model_bytes

        $additional = [long]$record.additional_serialized_bytes

        if ($payload -le 0) {
            throw "Invalid model payload size: $id"
        }

        if ($serialized -lt $payload) {
            throw "Invalid serialized model size: $id"
        }

        if ($additional -ne ($serialized - $payload)) {
            throw "Storage overhead mismatch: $id"
        }

        if ($family -eq "random_forest") {

            if ($record.tree_count -ne 200) {
                throw "Random Forest tree count mismatch."
            }

            if ($record.tree_nodes -le 0) {
                throw "Invalid Random Forest node count."
            }

            if (
                $record.serialization_format -ne
                "Python pickle fitted pipeline"
            ) {
                throw "Unexpected Random Forest serialization."
            }

        }
        else {

            if ($record.parameter_count -ne 10881) {
                throw "Neural parameter count mismatch: $id"
            }

            if ($payload -ne 43524) {
                throw "Neural payload size mismatch: $id"
            }

            if (
                $record.serialization_format -ne
                "PyTorch model state_dict"
            ) {
                throw "Unexpected neural serialization: $id"
            }
        }

        # Verify privacy accounting for DP-SGD retraining.

        if ($family -eq "dp_sgd") {

            if (
                $trainingRecord.privacy_budget_passed `
                    -isnot [bool] -or
                -not $trainingRecord.privacy_budget_passed
            ) {
                throw "Storage DP privacy verification failed: $id"
            }

            if (
                $null -eq $trainingRecord.achieved_epsilon -or
                $null -eq $trainingRecord.target_epsilon
            ) {
                throw "Missing storage privacy accounting: $id"
            }

            $achieved = [double]$trainingRecord.achieved_epsilon

            $target = [double]$trainingRecord.target_epsilon

            if (
                [double]::IsNaN($achieved) -or
                [double]::IsInfinity($achieved) -or
                [double]::IsNaN($target) -or
                [double]::IsInfinity($target) -or
                $achieved -le 0 -or
                $target -le 0 -or
                $achieved -gt ($target + 1e-8)
            ) {
                throw "Storage privacy budget exceeded or invalid: $id"
            }
        }

        $storageActualIds += $id

        Write-Host "Verified storage experiment: $id"
    }

    # Verify complete representative coverage.

    foreach ($id in $storageExpected.Keys) {

        if ($id -notin $storageActualIds) {
            throw "Missing storage experiment: $id"
        }
    }

    if ($storageActualIds.Count -ne 7) {
        throw "Incomplete storage experiment coverage."
    }

    Write-Host "Storage experiment verification: 7/7 PASSED"
    Write-Host "Storage database provenance: PASSED"

    # Generate isolated supplementary storage aggregates.

    $storageSummaryDir = Join-Path `
        $storageWorkspace `
        "summary"

    if (Test-Path -LiteralPath $storageSummaryDir) {
        throw "Refusing to overwrite storage summary directory."
    }

    Invoke-Python -Arguments @(
        $storageSummaryScript,
        "--results-dir",
        $storageResultsDir,
        "--output-dir",
        $storageSummaryDir
    )

    # Verify the three expected storage artifacts.

    $storageExpectedOutputs = @(
        "tables_35_runs\13_model_storage_comparison.csv",
        "tables_35_runs\13_model_storage_comparison.md",
        "figures_35_runs\10_model_storage_comparison.png"
    )

    foreach ($relativePath in $storageExpectedOutputs) {

        $outputPath = Join-Path `
            $storageSummaryDir `
            $relativePath

        if (-not (
            Test-Path `
                -LiteralPath $outputPath `
                -PathType Leaf
        )) {
            throw "Missing storage output: $relativePath"
        }

        if (
            (Get-Item -LiteralPath $outputPath).Length -le 0
        ) {
            throw "Empty storage output: $relativePath"
        }

        Write-Host "Verified: $relativePath"
    }

    # Verify CSV configuration coverage.

    $storageCsvPath = Join-Path `
        $storageSummaryDir `
        "tables_35_runs\13_model_storage_comparison.csv"

    $storageRows = @(
        Import-Csv -LiteralPath $storageCsvPath
    )

    if ($storageRows.Count -ne 7) {
        throw "Expected seven storage summary rows."
    }

    $storageSummaryIds = @()

    foreach ($row in $storageRows) {

        $id = [string]$row.run_id

        if (-not $storageExpected.ContainsKey($id)) {
            throw "Unexpected storage summary experiment: $id"
        }

        if ($id -in $storageSummaryIds) {
            throw "Duplicate storage summary experiment: $id"
        }

        if ($row.model_family -ne $storageExpected[$id]) {
            throw "Storage summary family mismatch: $id"
        }

        if ($row.model_seed -ne "42") {
            throw "Unexpected storage summary model seed: $id"
        }

        if ($row.model_weights_saved_to_disk -ne "False") {
            throw "Unexpected storage summary weight export: $id"
        }

        if ($row.optimizer_state_included -ne "False") {
            throw "Unexpected storage summary optimizer state: $id"
        }

        $profilePath = Join-Path `
            $storageResultsDir `
            "profile_storage_${id}.json"

        $profile = Get-VerifiedJson `
            -Path $profilePath

        foreach ($metric in @(
            "payload_storage_bytes",
            "serialized_model_bytes",
            "additional_serialized_bytes"
        )) {

            if ([string]::IsNullOrWhiteSpace($row.$metric)) {
                throw "Missing storage summary metric: $id - $metric"
            }

            if (
                [long]$row.$metric -ne
                [long]$profile.$metric
            ) {
                throw "Storage summary metric mismatch: $id - $metric"
            }
        }

        $storageSummaryIds += $id
    }

    if ($storageSummaryIds.Count -ne 7) {
        throw "Incomplete storage summary coverage."
    }

    # Recheck original reproduced experimental evidence.

    Assert-FileHashes -Hashes $experimentHashes

    # Recheck all previous supplementary evidence.

    Assert-FileHashes `
        -Hashes $supplementaryHashesBeforeStorage

    Write-Host "Model storage profiling execution: PASSED"
    Write-Host "Model storage results: 7/7 PASSED"
    Write-Host "Storage summary configurations: 7/7 PASSED"
    Write-Host "Storage output artifacts: 3/3 PASSED"
    Write-Host "Storage DP privacy verification: PASSED"
    Write-Host "Original reproduced result integrity: 70/70 PASSED"
    Write-Host "Previous supplementary evidence integrity: PASSED"

    Write-Host "Storage workspace: $storageWorkspace"
    Write-Host "Storage evidence: $storageSummaryDir"


    # ==========================================================
    # STAGE 15: Final supplementary verification.
    # ==========================================================

    Write-Host "`nSTAGE 15: Final supplementary verification"

    # ----------------------------------------------------------
    # 15.1 Verify original experimental evidence integrity.
    # ----------------------------------------------------------

    if ($experimentHashes.Count -ne 70) {
        throw "Expected 70 original experimental result hashes."
    }

    Assert-FileHashes -Hashes $experimentHashes

    Write-Host "Original experimental evidence: 70/70 PASSED"

    # ----------------------------------------------------------
    # 15.2 Verify previously protected supplementary evidence.
    # ----------------------------------------------------------

    Assert-FileHashes `
        -Hashes $supplementaryHashesBeforeProfiling

    Assert-FileHashes `
        -Hashes $supplementaryHashesBeforeStorage

    $finalTuningHash = (
        Get-FileHash `
            -LiteralPath $tuningResult `
            -Algorithm SHA256 `
            -ErrorAction Stop
    ).Hash

    if ($finalTuningHash -ne $tuningHashBeforeLowFpr) {
        throw "Baseline tuning evidence was modified."
    }

    Write-Host "Previous supplementary evidence integrity: PASSED"

    # ----------------------------------------------------------
    # 15.3 Verify baseline tuning report.
    # ----------------------------------------------------------

    $finalTuning = Get-VerifiedJson -Path $tuningResult

    if ($finalTuning.completed_runs -ne 60) {
        throw "Expected 60 baseline tuning runs."
    }

    if ($finalTuning.candidate_configurations -ne 12) {
        throw "Expected 12 baseline tuning configurations."
    }

    if ($finalTuning.test_evaluation_performed -ne $false) {
        throw "Unexpected test-set evaluation during tuning."
    }

    if ($finalTuning.original_results_modified -ne $false) {
        throw "Baseline tuning reports modified original results."
    }

    if ($finalTuning.split_seed -ne 42) {
        throw "Unexpected baseline tuning split seed."
    }

    if ($finalTuning.observation_day -ne 60) {
        throw "Unexpected baseline tuning observation day."
    }

    $finalSeeds = @(
        $finalTuning.model_seeds | Sort-Object
    )

    if (($finalSeeds -join ",") -ne "42,43,44,45,46") {
        throw "Unexpected baseline tuning model seeds."
    }

    if ($finalTuning.database -ne $db) {
        throw "Baseline tuning database provenance mismatch."
    }

    Write-Host "Baseline tuning verification: 60/60 PASSED"
    Write-Host "Validation-only tuning: PASSED"

    # ----------------------------------------------------------
    # 15.4 Verify supplementary summary artifacts.
    # ----------------------------------------------------------

    $finalArtifacts = @()


    # Verify supplementary computational profiling tables.

    if ($profilingExpectedOutputs.Count -ne 2) {
        throw "Expected two computational profiling tables."
    }

    if ($profilingTableHashes.Count -ne 2) {
        throw "Expected two computational profiling table hashes."
    }

    foreach ($relativePath in $profilingExpectedOutputs) {

        $artifact = Join-Path `
            $profilingSummaryDir `
            $relativePath

        if (-not (
            Test-Path -LiteralPath $artifact -PathType Leaf
        )) {
            throw "Missing profiling artifact: $relativePath"
        }

        if ((Get-Item -LiteralPath $artifact).Length -le 0) {
            throw "Empty profiling artifact: $relativePath"
        }

        $currentHash = (
            Get-FileHash `
                -LiteralPath $artifact `
                -Algorithm SHA256
        ).Hash

        if ($currentHash -ne $profilingTableHashes[$relativePath]) {
            throw "Profiling table integrity failure: $relativePath"
        }

        $rows = @(Import-Csv -LiteralPath $artifact)

        if ($relativePath -like "*10_peak_memory*") {

            $expectedIds = @(
                "E01", "E04", "E07", "E10",
                "E13", "E16", "E19"
            )

        } elseif ($relativePath -like "*11_fedavg_scalability*") {

            $expectedIds = @(
                "SC01", "SC02", "SC03"
            )

        } else {

            throw "Unexpected profiling table: $relativePath"
        }

        $actualIds = @(
            $rows | ForEach-Object {
                [string]$_.run_id
            }
        )

        if ($actualIds.Count -ne $expectedIds.Count) {
            throw "Profiling table row count mismatch: $relativePath"
        }

        if (
            (($actualIds | Sort-Object) -join ",") -ne
            (($expectedIds | Sort-Object) -join ",")
        ) {
            throw "Profiling experiment coverage mismatch: $relativePath"
        }

        $finalArtifacts += $artifact

        Write-Host "Verified profiling table: $relativePath"
    }

    Write-Host "Computational profiling summary artifacts: 2/2 PASSED"
    Write-Host "Computational profiling table integrity: PASSED"


    if ($lowFprExpectedOutputs.Count -ne 4) {
        throw "Expected four low-FPR summary artifacts."
    }

    foreach ($relativePath in $lowFprExpectedOutputs) {

        $artifact = Join-Path `
            $lowFprSummaryDir `
            $relativePath

        if (-not (
            Test-Path -LiteralPath $artifact -PathType Leaf
        )) {
            throw "Missing low-FPR artifact: $relativePath"
        }

        if ((Get-Item -LiteralPath $artifact).Length -le 0) {
            throw "Empty low-FPR artifact: $relativePath"
        }

        $finalArtifacts += $artifact
    }

    if ($storageExpectedOutputs.Count -ne 3) {
        throw "Expected three model storage summary artifacts."
    }

    foreach ($relativePath in $storageExpectedOutputs) {

        $artifact = Join-Path `
            $storageSummaryDir `
            $relativePath

        if (-not (
            Test-Path -LiteralPath $artifact -PathType Leaf
        )) {
            throw "Missing storage artifact: $relativePath"
        }

        if ((Get-Item -LiteralPath $artifact).Length -le 0) {
            throw "Empty storage artifact: $relativePath"
        }

        $finalArtifacts += $artifact
    }

    Write-Host "Low-FPR summary artifacts: 4/4 PASSED"
    Write-Host "Storage summary artifacts: 3/3 PASSED"

    # ----------------------------------------------------------
    # 15.5 Verify computational profiling coverage.
    # ----------------------------------------------------------

    $finalProfilingFiles = @(
        Get-ChildItem `
            -LiteralPath $profilingResultsDir `
            -Filter "profile_*.json" `
            -File
    )

    if ($finalProfilingFiles.Count -ne 10) {
        throw "Expected ten computational profiling reports."
    }

    if ($profilingExpected.Count -ne 10) {
        throw "Unexpected computational profiling configuration count."
    }

    foreach ($id in $profilingExpected.Keys) {

        $profilePath = Join-Path `
            $profilingResultsDir `
            "profile_${id}.json"

        $profile = Get-VerifiedJson -Path $profilePath

        if ($profile.run_id -ne $id) {
            throw "Computational profiling ID mismatch: $id"
        }

        foreach ($metric in @(
            "training_seconds",
            "process_peak_mib",
            "pipeline_seconds"
        )) {

            if ($null -eq $profile.$metric) {
                throw "Missing computational metric: $id - $metric"
            }

            $value = [double]$profile.$metric

            if (
                [double]::IsNaN($value) -or
                [double]::IsInfinity($value) -or
                $value -le 0
            ) {
                throw "Invalid computational metric: $id - $metric"
            }
        }
    }

    Write-Host "Efficiency and scalability verification: 10/10 PASSED"

    # ----------------------------------------------------------
    # 15.6 Verify model storage profiling coverage.
    # ----------------------------------------------------------

    $finalStorageFiles = @(
        Get-ChildItem `
            -LiteralPath $storageResultsDir `
            -Filter "profile_storage_*.json" `
            -File
    )

    if ($finalStorageFiles.Count -ne 7) {
        throw "Expected seven model storage profiling reports."
    }

    if ($storageExpected.Count -ne 7) {
        throw "Unexpected storage configuration count."
    }

    foreach ($id in $storageExpected.Keys) {

        $profilePath = Join-Path `
            $storageResultsDir `
            "profile_storage_${id}.json"

        $profile = Get-VerifiedJson -Path $profilePath

        if ($profile.run_id -ne $id) {
            throw "Storage profiling ID mismatch: $id"
        }

        if ($profile.model_family -ne $storageExpected[$id]) {
            throw "Storage profiling family mismatch: $id"
        }

        if ([long]$profile.payload_storage_bytes -le 0) {
            throw "Invalid storage payload: $id"
        }

        if ([long]$profile.serialized_model_bytes -le 0) {
            throw "Invalid serialized model size: $id"
        }
    }

    Write-Host "Model storage verification: 7/7 PASSED"

    # ----------------------------------------------------------
    # 15.7 Generate final evidence integrity manifest.
    # ----------------------------------------------------------

    # PR7 integrated synthetic verification.
    Write-Host "`nPR7: Synthetic retention and disposal verification"

    $pr7Script = Join-Path $root "compliance\tests\verify_retention_disposal.py"

    $pr7Log = Join-Path $workspace "results\pr7_retention_disposal_verification.txt"

    if (-not (Test-Path -LiteralPath $pr7Script -PathType Leaf)) {
        throw "PR7 verification script missing."
    }

    if (Test-Path -LiteralPath $pr7Log) {
        throw "PR7 verification evidence already exists."
    }

    $pr7Output = @(
        Invoke-Python -Arguments @("-u", $pr7Script)
    )

    $pr7Output | Set-Content -LiteralPath $pr7Log -Encoding UTF8

    if ($pr7Output -notcontains "FINAL PR7 SYNTHETIC VERIFICATION: PASSED") {
        throw "PR7 synthetic verification failed."
    }

    Write-Host "PR7 synthetic verification: PASSED"

    $finalEvidence = @()
    $finalEvidence += $pr7Log

    $finalEvidence += @($experimentHashes.Keys)

    $finalEvidence += @(
        $supplementaryHashesBeforeProfiling.Keys
    )

    $finalEvidence += @(
        $supplementaryHashesBeforeStorage.Keys
    )

    $finalEvidence += $tuningResult
    $finalEvidence += $finalArtifacts

    $finalEvidence += @(
        Get-ChildItem `
            -LiteralPath $lowFprResultsDir `
            -Filter "*.json" `
            -File |
        Select-Object -ExpandProperty FullName
    )

    $finalEvidence += @(
        $finalProfilingFiles |
        Select-Object -ExpandProperty FullName
    )

    $finalEvidence += @(
        $finalStorageFiles |
        Select-Object -ExpandProperty FullName
    )

    $finalEvidence = @(
        $finalEvidence |
        ForEach-Object {
            [System.IO.Path]::GetFullPath($_)
        } |
        Sort-Object -Unique
    )

    $finalManifest = @()

    $privateFullPath = (
        [System.IO.Path]::GetFullPath($privateRoot)
    ).TrimEnd('\') + '\'

    foreach ($path in $finalEvidence) {

        if (-not $path.StartsWith(
            $privateFullPath,
            [System.StringComparison]::OrdinalIgnoreCase
        )) {
            throw "Evidence is outside the private evidence root."
        }

        if (-not (
            Test-Path -LiteralPath $path -PathType Leaf
        )) {
            throw "Missing final evidence file: $path"
        }

        $item = Get-Item `
            -LiteralPath $path `
            -ErrorAction Stop

        if ($item.Length -le 0) {
            throw "Empty final evidence file: $path"
        }

        $hash = (
            Get-FileHash `
                -LiteralPath $path `
                -Algorithm SHA256 `
                -ErrorAction Stop
        ).Hash

        $finalManifest += [ordered]@{
            relative_path = $path.Substring(
                $privateFullPath.Length
            )
            bytes = $item.Length
            sha256 = $hash
        }
    }

    if ($finalManifest.Count -lt 70) {
        throw "Incomplete final evidence manifest."
    }

    # Recheck protected evidence immediately before reporting.

    Assert-FileHashes -Hashes $experimentHashes

    Assert-FileHashes `
        -Hashes $supplementaryHashesBeforeStorage

    # ----------------------------------------------------------
    # 15.8 Write private final verification report.
    # ----------------------------------------------------------

    $finalVerificationPath = Join-Path `
        $workspace `
        "results\final_supplementary_verification.json"

    if (Test-Path -LiteralPath $finalVerificationPath) {
        throw "Final verification report already exists."
    }

    $finalVerificationReport = [ordered]@{
        project = "MAC5043 Privacy-Aware Learning Analytics"
        phase = "Phase 7"
        verification_stage = 15
        verification_status = "PASSED"
        generated_utc = (
            [DateTime]::UtcNow.ToString("o")
        )
        database = $db
        observation_day = 60
        split_seed = 42

        verification = [ordered]@{
            dataset_integrity = "PASSED"
            postgresql_tls = "PASSED"
            restricted_training_login = "PASSED"
            model_training_role = "mac5043_trainer"
            privacy_control_tests = "PASSED"
            pr7_synthetic_verification = "PASSED"
            pr7_retention_eligibility = "7/7"
            pr7_dry_run_preservation = "7/7"
            pr7_controlled_synthetic_disposal = "2/2"
            pr7_protected_file_integrity = "5/5"
            pr7_temporary_workspace_cleanup = "PASSED"
            pr7_institutional_approval_established = $false
            pr7_operational_enforcement_established = $false
            pr7_actual_dataset_disposal_established = $false
            pr7_secure_erasure_established = $false

            original_training_runs = 35
            original_mia_runs = 35

            original_experimental_hashes = (
                $experimentHashes.Count
            )

            original_reproduced_results_integrity = "PASSED"

            baseline_tuning_configurations = (
                $finalTuning.candidate_configurations
            )

            baseline_tuning_runs = (
                $finalTuning.completed_runs
            )

            baseline_test_evaluation_performed = $false

            low_fpr_experiments_verified_in_stage12 = 35

            low_fpr_summary_artifacts = (
                $lowFprExpectedOutputs.Count
            )

            computational_profiles = (
                $finalProfilingFiles.Count
            )

            model_storage_profiles = (
                $finalStorageFiles.Count
            )

            model_storage_summary_artifacts = (
                $storageExpectedOutputs.Count
            )

            previous_supplementary_integrity = "PASSED"
        }

        integrity_manifest = [ordered]@{
            algorithm = "SHA256"
            evidence_file_count = $finalManifest.Count
            files = $finalManifest
        }

        release = [ordered]@{
            private_evidence = $true
            public_release_authorised = $false
        }
    }

    $finalJson = $finalVerificationReport |
        ConvertTo-Json -Depth 10

    [System.IO.File]::WriteAllText(
        $finalVerificationPath,
        $finalJson,
        [System.Text.UTF8Encoding]::new($false)
    )

    $verifiedFinalReport = Get-VerifiedJson `
        -Path $finalVerificationPath

    if ($verifiedFinalReport.verification_status -ne "PASSED") {
        throw "Final verification report validation failed."
    }

    if (
        $verifiedFinalReport.integrity_manifest.evidence_file_count -ne
        $finalManifest.Count
    ) {
        throw "Final manifest count mismatch."
    }

    foreach ($entry in $verifiedFinalReport.integrity_manifest.files) {

        $path = Join-Path `
            $privateRoot `
            $entry.relative_path

        $currentHash = (
            Get-FileHash `
                -LiteralPath $path `
                -Algorithm SHA256 `
                -ErrorAction Stop
        ).Hash

        if ($currentHash -ne $entry.sha256) {
            throw "Final manifest hash mismatch."
        }

        if (
            (Get-Item -LiteralPath $path).Length -ne
            [long]$entry.bytes
        ) {
            throw "Final manifest file size mismatch."
        }
    }

    Write-Host "Final evidence manifest: PASSED"
    Write-Host "Manifest files: $($finalManifest.Count)"
    Write-Host "Final supplementary verification: PASSED"
    Write-Host "Final verification report: $finalVerificationPath"

    # ==========================================================
    # FINAL REPRODUCTION COMPLETION SUMMARY
    # ==========================================================

    Write-Host "`n========================================"
    Write-Host "STAGES 1-15 REPRODUCTION COMPLETED"
    Write-Host "========================================"

    Write-Host "Training results: 35/35"
    Write-Host "MIA results: 35/35"
    Write-Host "Supplementary evaluations: 4 completed"

    Write-Host "Dataset integrity verification: PASSED"
    Write-Host "PostgreSQL TLS verification: PASSED"
    Write-Host "Restricted training login: PASSED"
    Write-Host "Model training role: mac5043_trainer"
    Write-Host "Privacy control tests: PASSED"

    Write-Host "Baseline tuning execution: PASSED"
    Write-Host "Baseline tuning result verification: PASSED"
    Write-Host "Original reproduced result integrity: PASSED"

    Write-Host "Stage 12 - Low-FPR evaluation: PASSED"
    Write-Host "Low-FPR supplementary results: 35/35"
    Write-Host "Low-FPR configuration groups: 7/7"
    Write-Host "Low-FPR output artifacts: 4/4"

    Write-Host "Stage 13 - Efficiency and scalability: PASSED"
    Write-Host "Computational profiling results: 10/10"

    Write-Host "Stage 14 - Model storage profiling: PASSED"
    Write-Host "Model storage results: 7/7"
    Write-Host "Model storage output artifacts: 3/3"
    Write-Host "PR7 synthetic retention and disposal: PASSED"
    Write-Host "PR7 institutional approval and secure erasure: NOT ESTABLISHED"
    Write-Host "Stage 15 - Final supplementary verification: PASSED"
    Write-Host "Final verification report: $finalVerificationPath"

    Write-Host "Workspace: $workspace"
    Write-Host "Database: $db"

    Write-Host "Baseline tuning evidence: $tuningResult"

    Write-Host "Low-FPR workspace: $lowFprWorkspace"
    Write-Host "Low-FPR evidence: $lowFprSummaryDir"

    Write-Host "Profiling workspace: $profilingWorkspace"
    Write-Host "Profiling evidence: $profilingResultsDir"

    Write-Host "Storage workspace: $storageWorkspace"
    Write-Host "Storage evidence: $storageSummaryDir"

    Write-Host "========================================"
}
finally {

    # Restore all original environment variables.

    $env:PGPASSWORD = $oldPassword
    $env:OULAD_DB = $oldDatabase
    $env:PGSSLMODE = $oldSSLMode
    $env:PGGSSENCMODE = $oldGSSMode
    $env:OULAD_DB_USER = $oldTrainingUser
    $env:PGUSER = $oldPGUser
    $env:PGSSLROOTCERT = $oldRootCert

    Pop-Location

    Write-Host "Environment variables restored."
}