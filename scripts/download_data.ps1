
# MAC5043 Assignment 2
# OULAD dataset download script

$ErrorActionPreference = "Stop"

$root = Split-Path -Parent $PSScriptRoot
$data = Join-Path $root "data"

New-Item -ItemType Directory -Path $data -Force | Out-Null

$files = @(
    "assessments.csv",
    "courses.csv",
    "studentAssessment.csv",
    "studentInfo.csv",
    "studentRegistration.csv",
    "studentVle.csv",
    "vle.csv"
)

$missing = @(
    $files | Where-Object {
        -not (Test-Path (Join-Path $data $_))
    }
)

if ($missing.Count -eq 0) {
    Write-Host "All seven OULAD CSV files already exist."
    Write-Host "No download required."
    exit 0
}

$url = "https://archive.ics.uci.edu/static/public/349/open+university+learning+analytics+dataset.zip"

$temp = Join-Path $env:TEMP ("oulad_" + [guid]::NewGuid().ToString())
$zip = Join-Path $temp "oulad.zip"
$extract = Join-Path $temp "extracted"

New-Item -ItemType Directory -Path $temp | Out-Null

try {
    Write-Host "Downloading OULAD dataset..."

    Invoke-WebRequest `
        -Uri $url `
        -OutFile $zip `
        -UseBasicParsing

    Write-Host "Extracting dataset..."

    Expand-Archive `
        -LiteralPath $zip `
        -DestinationPath $extract

    foreach ($file in $missing) {

        $source = Get-ChildItem `
            -Path $extract `
            -Filter $file `
            -File `
            -Recurse |
            Select-Object -First 1

        if (-not $source) {
            throw "Missing dataset file: $file"
        }

        Copy-Item `
            -LiteralPath $source.FullName `
            -Destination (Join-Path $data $file)

        Write-Host "Prepared: $file"
    }

    foreach ($file in $files) {
        if (-not (Test-Path (Join-Path $data $file))) {
            throw "Dataset verification failed: $file"
        }
    }

    Write-Host "OULAD dataset preparation completed."
}
finally {
    Remove-Item `
        -LiteralPath $temp `
        -Recurse `
        -Force
}
