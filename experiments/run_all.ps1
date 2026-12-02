
# MAC5043 Assignment 2
# Experiment reproduction entry point

param(
    [switch]$CheckOnly
)

$ErrorActionPreference = "Stop"

$root = Split-Path -Parent $PSScriptRoot
Set-Location $root

Write-Host "MAC5043 Experiment Workflow"

$configs = Get-ChildItem configs\*.json

foreach ($file in $configs) {
    $config = Get-Content $file.FullName -Raw |
        ConvertFrom-Json

    Write-Host "$($config.run_id): $($config.model) - $($config.status)"
}

if ($configs.Count -ne 21) {
    throw "Expected 21 configuration files."
}

Write-Host "All 21 configuration files found."

if ($CheckOnly) {
    Write-Host "Configuration check completed."
    Write-Host "No experiments executed."
    exit 0
}

# Prepare dataset
powershell.exe -ExecutionPolicy Bypass `
    -File scripts\download_data.ps1

if ($LASTEXITCODE -ne 0) {
    throw "Dataset preparation failed."
}

# Reproduce implemented Random Forest baseline
powershell.exe -ExecutionPolicy Bypass `
    -File scripts\reproduce.ps1

if ($LASTEXITCODE -ne 0) {
    throw "Baseline reproduction failed."
}

Write-Host "Baseline workflow completed."
Write-Host "Remaining experiments are planned for the Case Study."
