<#
.SYNOPSIS
  Cross-machine installer for Tableau Developer Agent on Windows (PowerShell).

.EXAMPLE
  # Install globally for VS Code GitHub Copilot (~/.copilot):
  .\install.ps1

.EXAMPLE
  # Install globally for both VS Code GitHub Copilot and Antigravity:
  .\install.ps1 -Global -Target all

.EXAMPLE
  # Install into an existing Tableau project folder:
  .\install.ps1 -Project C:\Projects\Sales-Dashboard -Target copilot
#>
param(
  [switch]$Global,
  [string]$Project = "",
  [ValidateSet("copilot", "antigravity", "all")]
  [string]$Target = "copilot",
  [switch]$Force,
  [switch]$Uninstall
)

$ErrorActionPreference = "Stop"
$PyCmd = if (Get-Command py -ErrorAction SilentlyContinue) { "py" } else { "python" }
$PyArgs = @()
if ($PyCmd -eq "py") { $PyArgs += "-3" }
$PyArgs += Join-Path $PSScriptRoot "install.py"

if ($Project -ne "") {
  $PyArgs += @("--project", $Project)
} else {
  $PyArgs += "--global"
}
$PyArgs += @("--target", $Target)
if ($Force) { $PyArgs += "--force" }
if ($Uninstall) { $PyArgs += "--uninstall" }

& $PyCmd @PyArgs
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
