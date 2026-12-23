param(
    [string]$Tag = "",
    [string]$Title = "",
    [string]$Notes = "",
    [switch]$SkipPush
)
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root

Write-Host "==> cargo build --release"
cargo build --release
if ($LASTEXITCODE -ne 0) { throw "cargo build failed" }

New-Item -ItemType Directory -Force -Path dist | Out-Null
Copy-Item target\release\agent17-mod-installer.exe dist\ -Force
Copy-Item target\release\agent17-mod-cli.exe dist\ -Force

Write-Host "==> pack mod-payload.zip + manifest.json"
cargo run --release --bin agent17-mod-pack
if ($LASTEXITCODE -ne 0) { throw "pack failed" }

$manifest = Get-Content dist\manifest.json -Raw -Encoding UTF8 | ConvertFrom-Json
if (-not $Tag) { $Tag = "v" + $manifest.installer.version }
if (-not $Title) { $Title = "$Tag · MOD v$($manifest.mod.version)" }
if (-not $Notes) { $Notes = $manifest.notes }

$assets = @(
    "dist\agent17-mod-installer.exe",
    "dist\agent17-mod-cli.exe",
    "dist\mod-payload.zip",
    "dist\manifest.json"
)

if (-not $SkipPush) {
    Write-Host "==> git push origin HEAD"
    git push origin HEAD
    if ($LASTEXITCODE -ne 0) { throw "git push failed" }
}

$exists = $false
$prevEAP = $ErrorActionPreference
$ErrorActionPreference = 'Continue'
gh release view $Tag --json tagName *> $null
if ($LASTEXITCODE -eq 0) { $exists = $true }
$ErrorActionPreference = $prevEAP

if ($exists) {
    Write-Host "==> release $Tag exists, uploading assets (--clobber)"
    gh release upload $Tag @assets --clobber
} else {
    Write-Host "==> creating release $Tag"
    gh release create $Tag @assets --title $Title --notes $Notes --latest
}
if ($LASTEXITCODE -ne 0) { throw "gh release failed" }

gh release view $Tag --json url,tagName,isDraft,isPrerelease
