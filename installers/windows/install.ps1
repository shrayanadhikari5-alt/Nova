$ErrorActionPreference = "Stop"

$InstallDir = "$env:LOCALAPPDATA\NOVA"

Write-Host "Installing NOVA..."

New-Item -ItemType Directory -Force -Path $InstallDir | Out-Null

$Source = Join-Path $PSScriptRoot "nova.exe"

if (!(Test-Path $Source)) {
    Write-Host "Error: nova.exe not found!"
    exit 1
}

Copy-Item $Source (Join-Path $InstallDir "nova.exe") -Force

$UserPath = [Environment]::GetEnvironmentVariable("Path", "User")

$Paths = @($UserPath -split ";" | Where-Object { $_ })

if ($Paths -notcontains $InstallDir) {
    $NewPath = (@($Paths) + $InstallDir) -join ";"
    [Environment]::SetEnvironmentVariable("Path", $NewPath, "User")
}

Write-Host ""
Write-Host "NOVA installed successfully!"
Write-Host "Close and reopen your terminal, then run: nova"
