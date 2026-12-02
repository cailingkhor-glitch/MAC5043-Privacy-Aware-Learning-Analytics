
# MAC5043 Assignment 2
# Initial compliance and reproducibility verification

$ErrorActionPreference = "Stop"

$root = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
Set-Location $root

$script:passed = 0
$script:failed = 0

function Check-Result {
    param(
        [string]$Name,
        [bool]$Condition
    )

    if ($Condition) {
        Write-Output "[PASS] $Name"
        $script:passed++
    }
    else {
        Write-Output "[FAIL] $Name"
        $script:failed++
    }
}

Write-Output "MAC5043 Initial Setup Verification"
Write-Output "Date: $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')"
Write-Output "----------------------------------------"

# 1. Compliance documentation
$documents = @(
    "compliance\README.md",
    "compliance\ROPA.md",
    "compliance\DPIA.md",
    "compliance\verification_checklist.md"
)

foreach ($file in $documents) {
    $valid = (Test-Path $file) -and
        ((Get-Item $file).Length -gt 0)

    Check-Result $file $valid
}

# 2. Dataset availability
$files = @(
    "assessments.csv",
    "courses.csv",
    "studentAssessment.csv",
    "studentInfo.csv",
    "studentRegistration.csv",
    "studentVle.csv",
    "vle.csv"
)

foreach ($file in $files) {
    Check-Result "Dataset: $file" (Test-Path "data\$file")
}

# 3. Experiment configurations
$configs = @(Get-ChildItem configs\*.json)

Check-Result "21 experiment configurations" ($configs.Count -eq 21)

foreach ($file in $configs) {
    try {
        $config = Get-Content $file.FullName -Raw |
            ConvertFrom-Json

        $valid = $config.run_id -eq $file.BaseName

        Check-Result "Configuration: $($file.Name)" $valid
    }
    catch {
        Check-Result "Configuration: $($file.Name)" $false
    }
}

# 4. Reproducibility verification (NFR3)
$baseline = Get-Content `
    results\random_forest_baseline.json -Raw |
    ConvertFrom-Json

$reproduction = Get-Content `
    results\random_forest_reproduction.json -Raw |
    ConvertFrom-Json

$tolerance = 0.000001

foreach ($metric in @("accuracy", "roc_auc", "f1")) {
    $original = $baseline.test.$metric
    $reproduced = $reproduction.test.$metric

    $difference = [math]::Abs($original - $reproduced)

    Check-Result "NFR3: $metric difference = $difference" `
        ($difference -le $tolerance)
}

# 5. Student identifiers excluded from predictors
Check-Result "PR2: Student ID excluded from predictors" `
    ($baseline.features -notcontains "id_student")

Check-Result "PR2: Final outcome excluded from predictors" `
    ($baseline.features -notcontains "final_result")

# 6. Repository privacy check
$tracked = @(git ls-files)

if ($LASTEXITCODE -ne 0) {
    throw "Git inspection failed."
}

$restricted = @(
    $tracked | Where-Object {
        $_ -match '^data/.*\.(csv|zip)$' -or
        $_ -match '\.(pem|key|p12|pgpass)$' -or
        $_ -match '(^|/)\.env($|\.)' -and
        $_ -notmatch '\.env\.example$' -or
        $_ -match '(^|/)pgpass\.conf$'
    }
)

Check-Result "No specified raw data or secret files tracked" `
    ($restricted.Count -eq 0)

# 7. Verification summary
Write-Output "----------------------------------------"
Write-Output "Passed: $script:passed"
Write-Output "Failed: $script:failed"
Write-Output "----------------------------------------"

Write-Output "Pending Case Study verification:"
Write-Output "- Full RBAC permission tests"
Write-Output "- TLS and storage encryption"
Write-Output "- Differential privacy accounting"
Write-Output "- Membership inference evaluation"
Write-Output "- Retention and deletion testing"
Write-Output "- Fairness and governance verification"

if ($script:failed -gt 0) {
    exit 1
}

Write-Output "Initial setup verification completed."
exit 0
