# Read-only post-deployment source/state inspection; no inference or credentials displayed.
[CmdletBinding()]
param([string]$HermesHome = (Join-Path $env:LOCALAPPDATA 'hermes'))
$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest
$path = Join-Path $HermesHome 'plugins\xyn-orchestrator'
Write-Host '=== XYN v0.3.4 GATEWAY AUDIT ==='
if (-not (Test-Path -LiteralPath $path -PathType Container)) { throw 'XYN plugin not installed.' }
foreach ($name in @('plugin.yaml','__init__.py','xyn_bridge.py','owner-allowlist.json')) {
    if (-not (Test-Path -LiteralPath (Join-Path $path $name) -PathType Leaf)) { throw "Missing plugin file: $name" }
}
$version = [IO.File]::ReadAllText((Join-Path $path 'plugin.yaml'))
if ($version -notmatch '(?m)^version:\s*0\.3\.4\s*$') { throw 'Installed plugin is not v0.3.4.' }
Write-Host 'INSTALLED_SOURCE: v0.3.4'
& hermes --version
if ($LASTEXITCODE -ne 0) { throw 'Hermes runtime version unavailable.' }
Write-Host 'GATEWAY STATUS:'
& hermes gateway status
if ($LASTEXITCODE -ne 0) { throw 'Gateway status returned non-zero.' }
Write-Host 'PLUGIN DISCOVERY:'
$plugins = @(& hermes plugins list)
if ($LASTEXITCODE -ne 0) { throw 'Plugin enumeration failed.' }
if (-not ($plugins | Select-String -SimpleMatch 'xyn-orchestrator')) { throw 'Plugin not present in list; inspect gateway.' }
$plugins | Select-String -SimpleMatch 'xyn-orchestrator'
Write-Host 'PLUGIN_FILES_AND_GATEWAY_STATUS: PASS'
Write-Host 'NOTE: This is not a live Telegram or natural-chat acceptance test.'
