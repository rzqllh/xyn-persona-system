# Single entry point: preview by default. Explicit apply+gateway restart for activation.
# Existing v0.3.x plugin: update in place with a verified, private source backup.
# New installation: delegate to the guarded original installer.
[CmdletBinding()]
param(
    [switch]$Apply,
    [switch]$RestartGateway,
    [switch]$Rollback,
    [string]$BackupPath = '',
    [string]$TelegramUserId = '',
    [string]$HermesHome = (Join-Path $env:LOCALAPPDATA 'hermes')
)
$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest

if ($Rollback) {
    if ($Apply -or $TelegramUserId) { throw 'Rollback cannot be combined with Apply/TelegramUserId.' }
    if (-not $RestartGateway) { throw 'Rollback requires -RestartGateway.' }
    if (-not $BackupPath) { throw 'Rollback requires an explicit -BackupPath from an earlier update.' }
} elseif ($BackupPath) { throw 'BackupPath is only valid with -Rollback.' }
if ($RestartGateway -and -not ($Apply -or $Rollback)) { throw 'RestartGateway requires Apply or Rollback.' }
if ($Apply -and -not $RestartGateway) { throw 'Apply requires -RestartGateway to avoid a half-deployed gateway.' }

$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$source = Join-Path $root 'plugin\xyn-orchestrator'
$target = Join-Path $HermesHome 'plugins\xyn-orchestrator'
$backupRoot = Join-Path $env:LOCALAPPDATA 'XynPersonaBackups'
$names = @('__init__.py','xyn_bridge.py','plugin.yaml')

function Assert-NoReparse([string]$path) {
    $p = [IO.Path]::GetFullPath($path)
    while ($p) {
        if (Test-Path -LiteralPath $p) {
            if (((Get-Item -LiteralPath $p -Force).Attributes -band [IO.FileAttributes]::ReparsePoint) -ne 0) {
                throw "Reparse point denied: $p"
            }
        }
        $next = Split-Path -Path $p -Parent
        if (-not $next -or $next -eq $p) { break }
        $p = $next
    }
}
function Assert-PluginIdentity([string]$path) {
    $manifest = Join-Path $path 'plugin.yaml'
    if (-not (Test-Path -LiteralPath $manifest -PathType Leaf)) { throw 'Plugin manifest missing.' }
    $yaml = [IO.File]::ReadAllText($manifest)
    if ($yaml -notmatch '(?m)^name:\s*xyn-orchestrator\s*$') { throw 'Unexpected plugin name; refusing overwrite.' }
    if ($yaml -notmatch '(?m)^version:\s*0\.3(?:\.0|\.1|\.2|\.3|\.4)?\s*$') {
        throw 'Unknown plugin version; refusing overwrite. Do not force a replacement.'
    }
}
function Assert-SourceManifest() {
    $path = Join-Path $root 'MANIFEST.json'
    if (-not (Test-Path -LiteralPath $path -PathType Leaf)) { throw 'Package MANIFEST.json missing.' }
    $data = Get-Content -LiteralPath $path -Raw | ConvertFrom-Json
    foreach ($entry in $data.PSObject.Properties) {
        $file = Join-Path $root ($entry.Name.Replace('/', [IO.Path]::DirectorySeparatorChar))
        Assert-NoReparse $file
        if (-not (Test-Path -LiteralPath $file -PathType Leaf)) { throw "Package file missing: $($entry.Name)" }
        $actual = (Get-FileHash -LiteralPath $file -Algorithm SHA256).Hash
        if ($actual -ine $entry.Value) { throw "Package integrity failure: $($entry.Name)" }
    }
}
function Assert-BackupLocation([string]$path) {
    $full = [IO.Path]::GetFullPath($path)
    $base = [IO.Path]::GetFullPath($backupRoot).TrimEnd('\') + '\'
    if (-not $full.StartsWith($base, [StringComparison]::OrdinalIgnoreCase)) {
        throw 'BackupPath must be inside LOCALAPPDATA\XynPersonaBackups.'
    }
    Assert-NoReparse $full
    return $full
}

if (-not (Test-Path -LiteralPath $HermesHome -PathType Container)) { throw 'Hermes home not found.' }
Assert-NoReparse $HermesHome
Assert-NoReparse $target
Assert-NoReparse $source
if (-not (Get-Command hermes -ErrorAction SilentlyContinue)) { throw 'Hermes executable not found.' }

if ($Rollback) {
    if (-not (Test-Path -LiteralPath $target -PathType Container)) { throw 'Cannot roll back: plugin not installed.' }
    $original = Assert-BackupLocation $BackupPath
    foreach ($name in $names) {
        $f = Join-Path $original $name
        Assert-NoReparse $f
        if (-not (Test-Path -LiteralPath $f -PathType Leaf)) { throw "Missing backup file: $name" }
    }
    Assert-PluginIdentity $original
    Write-Host 'Restoring only the three plugin source files. Owner allowlist untouched.'
    foreach ($name in $names) {
        Copy-Item -LiteralPath (Join-Path $original $name) -Destination (Join-Path $target $name) -Force -ErrorAction Stop
    }
    & hermes gateway restart
    if ($LASTEXITCODE -ne 0) { throw 'Rollback files restored but gateway restart failed. Inspect gateway status.' }
    Write-Host 'XYN_ROLLBACK_COMPLETE'
    return
}

Assert-SourceManifest
Write-Host '=== XYN v0.3.4 SOURCE TESTS ==='
& py -3.13 -m unittest discover -s (Join-Path $root 'tests') -p 'test_*.py' -q
if ($LASTEXITCODE -ne 0) { throw 'Unit tests failed; no deployment.' }

if (-not (Test-Path -LiteralPath $target -PathType Container)) {
    Write-Host 'INSTALL_MODE: fresh plugin install; owner ID must be available from Hermes env or -TelegramUserId.'
    $args = @('-NoProfile','-ExecutionPolicy','Bypass','-File',(Join-Path $root 'Install-XYN-Gateway.ps1'))
    if ($TelegramUserId) { $args += @('-TelegramUserId', $TelegramUserId) }
    if ($Apply) { $args += @('-Apply','-RestartGateway') }
    & powershell @args
    if ($LASTEXITCODE -ne 0) { throw 'Fresh installation failed; inspect plugin state.' }
    if ($Apply) { Write-Host 'XYN_V034_DEPLOYED (new install)' } else { Write-Host 'XYN_PREVIEW_OK (new install)' }
    return
}

Assert-PluginIdentity $target
if ($TelegramUserId) { throw 'Existing installation: owner allowlist cannot be changed by updater.' }
$allow = Join-Path $target 'owner-allowlist.json'
Assert-NoReparse $allow
if (-not (Test-Path -LiteralPath $allow -PathType Leaf)) { throw 'Owner allowlist missing; update denied.' }
try {
    $ids = (Get-Content -LiteralPath $allow -Raw | ConvertFrom-Json).telegram_user_ids
    if (@($ids).Count -lt 1) { throw 'No owner IDs configured.' }
    foreach ($id in @($ids)) { if ([string]$id -notmatch '^[0-9]{5,20}$') { throw 'Invalid owner ID configured.' } }
} catch { throw 'Owner allowlist invalid; update denied.' }
$changes = @()
foreach ($name in $names) {
    $new = Join-Path $source $name
    $old = Join-Path $target $name
    Assert-NoReparse $old
    if (-not (Test-Path -LiteralPath $old -PathType Leaf)) { throw "Installed file missing: $name" }
    if ((Get-FileHash -LiteralPath $new -Algorithm SHA256).Hash -ne
        (Get-FileHash -LiteralPath $old -Algorithm SHA256).Hash) { $changes += $name }
}
Write-Host ('UPDATE_MODE: installed v0.3.x plugin; files to update: ' + ($changes -join ', '))
Write-Host 'Owner allowlist, 9Router, Hermes source, SOUL, Telegram token and evidence will NOT be edited.'
if ($changes.Count -eq 0) { Write-Host 'XYN_ALREADY_CURRENT; no restart needed.'; return }
if (-not $Apply) { Write-Host 'XYN_PREVIEW_OK: no files changed. Activate with -Apply -RestartGateway.'; return }

$backup = Join-Path $backupRoot ('gateway-v034-' + (Get-Date -Format 'yyyyMMdd-HHmmss') + '-' + [guid]::NewGuid().ToString('N').Substring(0,8))
New-Item -ItemType Directory -Path $backup -ErrorAction Stop | Out-Null
foreach ($name in $names) {
    $old = Join-Path $target $name
    Copy-Item -LiteralPath $old -Destination (Join-Path $backup $name) -ErrorAction Stop
    if ((Get-FileHash -LiteralPath $old -Algorithm SHA256).Hash -ne
        (Get-FileHash -LiteralPath (Join-Path $backup $name) -Algorithm SHA256).Hash) {
        throw 'Backup hash verification failed; no overwrite.'
    }
}
try {
    foreach ($name in $changes) {
        Copy-Item -LiteralPath (Join-Path $source $name) -Destination (Join-Path $target $name) -Force -ErrorAction Stop
        if ((Get-FileHash -LiteralPath (Join-Path $source $name) -Algorithm SHA256).Hash -ne
            (Get-FileHash -LiteralPath (Join-Path $target $name) -Algorithm SHA256).Hash) {
            throw "Updated file hash mismatch: $name"
        }
    }
    & hermes gateway restart
    if ($LASTEXITCODE -ne 0) { throw 'Gateway restart reported failure.' }
    Write-Host 'XYN_V034_DEPLOYED (existing plugin updated)'
    Write-Host ('BACKUP_PATH=' + $backup)
} catch {
    foreach ($name in $names) {
        Copy-Item -LiteralPath (Join-Path $backup $name) -Destination (Join-Path $target $name) -Force -ErrorAction SilentlyContinue
    }
    Write-Warning 'Update failed; backed-up source restored where possible. Gateway state requires inspection.'
    Write-Warning ('BACKUP_PATH=' + $backup)
    throw
}
