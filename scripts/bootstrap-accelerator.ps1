param([string]$GitHubCli = "", [switch]$InstallOnly)

$ErrorActionPreference = "Stop"
$root = Split-Path $PSScriptRoot -Parent
Push-Location $root
try {
    $gh = if ($GitHubCli) { $GitHubCli } else {
        $portable = Join-Path $root ".tools\gh\gh.exe"
        if (Test-Path -LiteralPath $portable) { $portable } else { (Get-Command gh.exe -ErrorAction Stop).Source }
    }
    $version = & $gh --version
    if ($LASTEXITCODE -ne 0 -or $version[0] -notmatch "^gh version \d+\.\d+\.\d+") {
        throw "The official GitHub CLI is required."
    }
    $config = Get-Content -LiteralPath ".i2s-accelerator.json" -Raw | ConvertFrom-Json
    if ($config.repository -cne "UST-PACE/Intent-to-spec-accelerator" -or
        $config.commit -cnotmatch "^[0-9a-f]{40}$") {
        throw "Invalid accelerator repository or approved commit in .i2s-accelerator.json."
    }
    & $gh auth status --hostname github.com
    if ($LASTEXITCODE -ne 0) { throw "Authenticate locally with gh auth login before bootstrapping." }
    $source = Join-Path $root ".tools\accelerator"
    if (-not (Test-Path -LiteralPath $source)) {
        & $gh repo clone $config.repository $source
        if ($LASTEXITCODE -ne 0) { throw "Could not clone the private accelerator; verify local read access." }
    }
    $origin = & git -C $source remote get-url origin
    if ($LASTEXITCODE -ne 0 -or $origin -notmatch '(?i)^((https://github\.com/)|(git@github\.com:))UST-PACE/Intent-to-spec-accelerator(\.git)?$') {
        throw "Refusing unexpected accelerator checkout origin."
    }
    $dirty = & git -C $source status --porcelain
    if ($LASTEXITCODE -ne 0 -or $dirty) { throw "Accelerator checkout has local changes; nothing was overwritten." }
    & git -C $source fetch origin $config.commit
    if ($LASTEXITCODE -ne 0) { throw "Failed to fetch the approved accelerator commit." }
    & git -C $source switch --detach $config.commit
    if ($LASTEXITCODE -ne 0) { throw "Failed to select the approved accelerator commit." }
    $head = & git -C $source rev-parse HEAD
    if ($LASTEXITCODE -ne 0 -or $head -cne $config.commit) { throw "Accelerator checkout did not match approved commit." }
    if ($InstallOnly) {
        & uv pip install --python (Join-Path $root ".venv\Scripts\python.exe") $source
        if ($LASTEXITCODE -ne 0) { throw "Installing the approved accelerator failed." }
    } else {
        & (Join-Path $source "bootstrap.ps1") -Root $root -Profile (Join-Path $root "..\shield-context\i2s.profile.yaml") -PreserveWorkflows
    }
} finally {
    Pop-Location
}
