# Backwards-compatible single entry for preview/activation, fresh or existing plugin.
[CmdletBinding()]
param(
    [switch]$Apply,
    [switch]$RestartGateway,
    [string]$TelegramUserId = ''
)
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$argsToPass = @('-NoProfile','-ExecutionPolicy','Bypass','-File',(Join-Path $root 'Deploy-XYN-Gateway.ps1'))
if ($Apply) { $argsToPass += '-Apply' }
if ($RestartGateway) { $argsToPass += '-RestartGateway' }
if ($TelegramUserId) { $argsToPass += @('-TelegramUserId',$TelegramUserId) }
& powershell @argsToPass
if ($LASTEXITCODE -ne 0) { throw 'XYN deployment did not complete; check errors before retrying.' }
if ($Apply) {
    & powershell -NoProfile -ExecutionPolicy Bypass -File (Join-Path $root 'Audit-XYN-Gateway.ps1')
    if ($LASTEXITCODE -ne 0) { throw 'Local post-deployment audit failed; inspect before using.' }
    Write-Host 'XYN_GATEWAY_LOCAL_ACCEPTANCE_PASS'
    Write-Host 'Required channel verification: Telegram owner DM /xyn status, then one /xyn research task.'
}
