param([string]$GitHubCli = "")

$ErrorActionPreference = "Stop"

function Invoke-Checked {
    param([scriptblock]$Command, [string]$Description)
    & $Command
    if ($LASTEXITCODE -ne 0) {
        throw "$Description failed (exit $LASTEXITCODE). Resolve the reported error before starting a demo."
    }
}

$root = Split-Path $PSScriptRoot -Parent
Push-Location $root
try {
    if (-not (Get-Command uv -ErrorAction SilentlyContinue)) {
        throw "Install uv before preparing the demo: https://docs.astral.sh/uv/"
    }
    if ($GitHubCli) {
        $source = Get-Item -LiteralPath $GitHubCli
        $version = & $source.FullName --version
        if ($LASTEXITCODE -ne 0 -or $version[0] -notmatch "^gh version (\d+)\.(\d+)\.(\d+)") {
            throw "GitHubCli must point to the official gh.exe."
        }
        New-Item -ItemType Directory -Force .tools\gh | Out-Null
        Copy-Item -LiteralPath $source.FullName -Destination .tools\gh\gh.exe -Force
    }
    $env:PATH = "$root\.tools\gh;$root\.venv\Scripts;$env:APPDATA\npm;$env:PATH"
    $gh = Get-Command gh.exe -ErrorAction SilentlyContinue
    if (-not $gh) {
        throw "Install official GitHub CLI, or supply -GitHubCli <path-to-gh.exe>: https://cli.github.com"
    }
    $version = & $gh.Source --version
    if ($LASTEXITCODE -ne 0 -or $version[0] -notmatch "^gh version (\d+)\.(\d+)\.(\d+)") {
        throw "The npm program named gh is not the official GitHub CLI."
    }
    if ([version]("$($Matches[1]).$($Matches[2]).$($Matches[3])") -lt [version]"2.80.0") {
        throw "Official GitHub CLI 2.80.0 or newer is required."
    }

    $config = Get-Content -LiteralPath .i2s-demo.json -Raw | ConvertFrom-Json
    if ($config.context_repository -ne "amithp-ust/shield-context" -or
        $config.context_ref -notmatch "^[0-9a-f]{40}$") {
        throw "The demo context configuration must identify Shield context at an immutable commit."
    }
    if (-not (Test-Path .venv\Scripts\python.exe)) {
        Invoke-Checked { uv venv .venv } "Creating the local virtual environment"
    }
    Invoke-Checked { uv pip install --system-certs --python .venv\Scripts\python.exe .\vendor\ust-i2s } "Installing the committed accelerator"
    Invoke-Checked { & .\.venv\Scripts\i2s.exe vendor verify vendor\ust-i2s } "Verifying vendor provenance"

    $repos = Split-Path $root -Parent
    $context = Join-Path $repos "shield-context"
    if (-not (Test-Path $context)) {
        Invoke-Checked { git clone "https://github.com/$($config.context_repository).git" $context } "Cloning Shield context"
    }
    $head = & git -C $context rev-parse HEAD
    if ($LASTEXITCODE -ne 0) { throw "The sibling shield-context is not a Git checkout." }
    if ($head -ne $config.context_ref) {
        $dirty = & git -C $context status --porcelain
        if ($LASTEXITCODE -ne 0 -or $dirty) { throw "Shield context has local changes; preserve them and prepare the pinned demo context separately." }
        Invoke-Checked { git -C $context fetch origin $config.context_ref } "Fetching the pinned demo context"
        Invoke-Checked { git -C $context switch --detach $config.context_ref } "Selecting the pinned demo context"
    }
    $env:I2S_PROFILE = Join-Path $context "i2s.profile.yaml"
    Invoke-Checked { & .\.venv\Scripts\i2s.exe context check $context } "Validating Shield context"
    $repositories = & .\.venv\Scripts\i2s.exe context repositories $context --profile $env:I2S_PROFILE
    if ($LASTEXITCODE -ne 0) { throw "Cannot determine the mapped Shield application repositories." }
    foreach ($repository in $repositories) {
        $name = ($repository -split "/")[1]
        $destination = Join-Path $repos $name
        if (-not (Test-Path $destination)) {
            Invoke-Checked { git clone --depth 1 "https://github.com/$repository.git" $destination } "Cloning $repository"
        }
        $origin = & git -C $destination remote get-url origin
        if ($LASTEXITCODE -ne 0 -or $origin -notmatch ("(?i)github\.com[:/]" + [regex]::Escape($repository) + "(\.git)?$")) {
            throw "$destination is not the expected $repository checkout."
        }
    }
    Invoke-Checked { & $gh.Source auth status --hostname github.com } "Checking GitHub authentication (run gh.exe auth login if needed)"
    Invoke-Checked { & .\.venv\Scripts\i2s.exe doctor --scope full --root . --context $context --profile $env:I2S_PROFILE --live-judge } "Checking the installed workspace and live judge (run copilot.cmd login if needed)"
    Write-Host "Demo preflight passed. Open this specs checkout in VS Code, select intent-to-spec, and give your plain-language intent."
    Write-Host "Use synthetic data only. The interviewer must obtain any needed discovery/research permission and human decisions."
} finally {
    Pop-Location
}
