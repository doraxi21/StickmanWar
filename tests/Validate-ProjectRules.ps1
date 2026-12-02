$ErrorActionPreference = 'Stop'

$projectRoot = Split-Path -Parent $PSScriptRoot
$rulesPath = Join-Path $projectRoot 'AGENTS.md'
if (-not (Test-Path -LiteralPath $rulesPath -PathType Leaf)) {
    throw 'AGENTS.md must exist at the project root.'
}

$strictUtf8 = [System.Text.UTF8Encoding]::new($false, $true)
$rules = [System.IO.File]::ReadAllText($rulesPath, $strictUtf8)
if ([string]::IsNullOrWhiteSpace($rules)) {
    throw 'AGENTS.md must not be empty.'
}

foreach ($requiredTerm in @('Git commit', 'tracking', 'rollback', 'tests', 'validation', 'passed', 'object isolation', 'prompt + recipe/provenance')) {
    if (-not $rules.Contains($requiredTerm)) {
        throw "AGENTS.md is missing required policy term: $requiredTerm"
    }
}

Write-Output 'PASS: Project rules exist, use valid UTF-8, and contain the required policy terms.'
