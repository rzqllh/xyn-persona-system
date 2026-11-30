# XYN v0.3.4 isolated gateway-plugin install. Preview default, explicit Apply/Rollback.
[CmdletBinding()]
param(
    [switch]$Apply,
    [switch]$Rollback,
    [switch]$RestartGateway,
    [string]$TelegramUserId = '',
    [string]$HermesHome = (Join-Path $env:LOCALAPPDATA 'hermes')
)
$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest
if ($Apply -and $Rollback) { throw 'Choose -Apply or -Rollback, not both.' }
if ($Rollback -and $TelegramUserId) { throw 'TelegramUserId has no meaning with -Rollback.' }
$root = Split-Path -Parent $PSScriptRoot
$repository = Split-Path -Parent (Split-Path -Parent $root)
$source = Join-Path $root 'plugin\xyn-orchestrator'
$pluginDir = Join-Path $HermesHome 'plugins'
$target = Join-Path $pluginDir 'xyn-orchestrator'
$journalRoot = Join-Path $env:LOCALAPPDATA 'XynPersonaBackups'
$py = Get-Command py -ErrorAction SilentlyContinue
if (-not $py) { throw 'Python launcher (py) not found. A Python >=3.10 is required.' }

function NoReparse([string]$path) {
    $full = [IO.Path]::GetFullPath($path)
    while ($full) {
        if (Test-Path -LiteralPath $full) {
            $attrs = (Get-Item -LiteralPath $full -Force).Attributes
            if (($attrs -band [IO.FileAttributes]::ReparsePoint) -ne 0) { throw "Refusing reparse-point: $full" }
        }
        $next = Split-Path -Path $full -Parent
        if (-not $next -or $next -eq $full) { break }
        $full = $next
    }
}
function OwnerId([string]$override) {
    if ($override) {
        if ($override -notmatch '^[0-9]{5,20}$') { throw 'Invalid TelegramUserId.' }
        return $override
    }
    # Read *only* TELEGRAM_ALLOWED_USERS value. Never echo .env content or tokens.
    $envFiles = @((Join-Path $HermesHome '.env'),(Join-Path $HermesHome 'profiles\default\.env'))
    $found = @()
    foreach ($envFile in $envFiles) {
        if (-not (Test-Path -LiteralPath $envFile -PathType Leaf)) { continue }
        foreach ($line in [IO.File]::ReadAllLines($envFile)) {
            if ($line -match '^\s*TELEGRAM_ALLOWED_USERS\s*=\s*(.*)$') {
                $value = $Matches[1].Trim().Trim('"').Trim("'")
                $found += @($value.Split(',') | ForEach-Object { $_.Trim() } | Where-Object { $_ -match '^[0-9]{5,20}$' })
            }
        }
    }
    $unique = @($found | Select-Object -Unique)
    if ($unique.Count -ne 1) { throw 'Could not determine a unique Telegram owner ID. Pass -TelegramUserId <numeric ID> explicitly.' }
    return $unique[0]
}
if (-not (Test-Path -LiteralPath $HermesHome -PathType Container)) { throw 'Hermes home not found.' }
NoReparse $HermesHome
NoReparse $pluginDir
NoReparse $target

if ($Rollback) {
    if (-not (Get-Command hermes -ErrorAction SilentlyContinue)) { throw 'Hermes CLI unavailable; rollback cannot safely disable plugin.' }
    Write-Host 'Disabling XYN plugin (files and private evidence preserved).'
    & hermes plugins disable xyn-orchestrator
    if ($LASTEXITCODE -ne 0) { throw 'Plugin disable failed; no files removed.' }
    if ($RestartGateway) {
        & hermes gateway restart
        if ($LASTEXITCODE -ne 0) { throw 'Gateway restart failed; inspect manually.' }
    }
    Write-Host 'XYN_PLUGIN_DISABLED; prior gateway configuration and evidence preserved.'
    return
}

foreach ($file in @('plugin.yaml','__init__.py','xyn_bridge.py')) {
    if (-not (Test-Path -LiteralPath (Join-Path $source $file) -PathType Leaf)) { throw "Missing package file: $file" }
}
if (Test-Path -LiteralPath $target) { throw 'Existing XYN plugin at destination. Refusing overwrite; disable or inspect it first.' }
$id = OwnerId $TelegramUserId
Write-Host 'XYN v0.3.4 GATEWAY PLUGIN — owner ID found (not printed).'
Write-Host 'Target plugin directory:' $target
Write-Host 'No Hermes engine, gateway source, SOUL, 9Router or bot token changes planned.'
Write-Host 'Read-only source test suite:'
Push-Location -LiteralPath $repository
try {
    & $py.Source -3.13 -m unittest tests.integration.test_hermes_plugin_install tests.integration.test_bridge_mock -q
    if ($LASTEXITCODE -ne 0) { throw 'Source tests failed; no installation.' }
} finally {
    Pop-Location
}
if (-not (Get-Command hermes -ErrorAction SilentlyContinue)) { throw 'Hermes CLI not found.' }
& hermes plugins --help | Out-Null
if ($LASTEXITCODE -ne 0) { throw 'This Hermes runtime does not report plugin CLI support.' }
if (-not $Apply) {
    Write-Host 'DRY_RUN_OK. Apply requires explicit -Apply. Gateway restart additionally requires -RestartGateway.'
    return
}
# Stage a private package, then use atomic move into the user plugin directory.
$stamp = Get-Date -Format 'yyyyMMdd-HHmmss'
$backup = Join-Path $journalRoot "gateway-plugin-v0.3.4-$stamp"
if (Test-Path -LiteralPath $backup) { throw 'Backup directory collision.' }
New-Item -Path $backup -ItemType Directory -Force | Out-Null
$cfg = Join-Path $HermesHome 'config.yaml'
if (Test-Path -LiteralPath $cfg -PathType Leaf) {
    Copy-Item -LiteralPath $cfg -Destination (Join-Path $backup 'config.yaml.before') -ErrorAction Stop
    $beforeHash = (Get-FileHash -LiteralPath $cfg -Algorithm SHA256).Hash
    if ((Get-FileHash -LiteralPath (Join-Path $backup 'config.yaml.before') -Algorithm SHA256).Hash -ne $beforeHash) { throw 'Config backup hash mismatch.' }
}
New-Item -Path $pluginDir -ItemType Directory -Force | Out-Null
$staged = Join-Path $pluginDir ('xyn-orchestrator-installing-' + [guid]::NewGuid().ToString('N'))
try {
    Push-Location -LiteralPath $repository
    try {
        & $py.Source -3.13 -m xyn.hermes_plugin $staged
        if ($LASTEXITCODE -ne 0) { throw 'Detached plugin staging failed; no installation.' }
    } finally {
        Pop-Location
    }
    $json = '{"telegram_user_ids":["' + $id + '"]}'
    $encoder = New-Object System.Text.UTF8Encoding($false)
    [IO.File]::WriteAllText((Join-Path $staged 'owner-allowlist.json'),$json,$encoder)
    Move-Item -LiteralPath $staged -Destination $target -ErrorAction Stop
    & hermes plugins enable xyn-orchestrator
    if ($LASTEXITCODE -ne 0) { throw 'Hermes plugin enable returned nonzero.' }
    Write-Host 'XYN_PLUGIN_ENABLED; backup:' $backup
    if ($RestartGateway) {
        Write-Host 'Restarting existing Hermes gateway via official CLI. No engine upgrade.'
        & hermes gateway restart
        if ($LASTEXITCODE -ne 0) { throw 'Gateway restart failed. Plugin files kept for inspection.' }
    } else {
        Write-Host 'Gateway not restarted. If live plugin reload unsupported, /xyn will not appear until manual gateway restart.'
    }
    Write-Host 'INSTALL_DONE. Next: check /xyn status and /xyn <research request> in owner Telegram DM.'
}
catch {
    Write-Warning "Installer encountered an error: $($_.Exception.Message)"
    Write-Warning 'Existing Hermes files and private run reports were not deleted.'
    Write-Warning 'If the plugin was enabled, use -Rollback to disable it; inspect gateway status before retrying.'
    throw
}
finally {
    if (Test-Path -LiteralPath $staged) {
        NoReparse $staged
        $resolved = (Resolve-Path -LiteralPath $staged).ProviderPath
        $resolvedParent = (Resolve-Path -LiteralPath $pluginDir).ProviderPath
        if ((Split-Path -Parent $resolved) -ne $resolvedParent) { throw 'Unexpected staging directory; cleanup refused.' }
        Remove-Item -LiteralPath $resolved -Recurse -Force -ErrorAction SilentlyContinue
    }
}
