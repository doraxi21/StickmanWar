param(
    [string]$SkillRoot = 'C:/Users/Admin/.codex/skills',
    [string]$GraphifyRoot = 'C:/Users/Admin/.codex/tools/graphify'
)
$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent $PSScriptRoot
$utf8 = [Text.UTF8Encoding]::new($false, $true)
function Read-Utf8([string]$Path) {
    if (-not (Test-Path -LiteralPath $Path -PathType Leaf)) { throw "Missing file: $Path" }
    return [IO.File]::ReadAllText($Path, $utf8)
}

$guide = Read-Utf8 (Join-Path $projectRoot 'Skills.md')
$rules = Read-Utf8 (Join-Path $projectRoot 'AGENTS.md')
if ($rules -notmatch '\[Skills\.md\]\(Skills\.md\)') { throw 'AGENTS.md must link Skills.md.' }
$manifest = (Read-Utf8 (Join-Path $PSScriptRoot 'skills-installation.json')) | ConvertFrom-Json
$mattNames = @('grill-with-docs', 'improve-codebase-architecture', 'grilling', 'domain-modeling', 'codebase-design')
if (Compare-Object ($mattNames | Sort-Object) ($manifest.skills.name | Sort-Object)) {
    throw 'Matt dependency set is incomplete or has unexpected entries.'
}
if (-not $guide.Contains($manifest.revision)) { throw 'Guide must record the installed source revision.' }
foreach ($skill in $manifest.skills) {
    if (-not $guide.Contains($skill.name)) { throw "Undocumented skill: $($skill.name)" }
    foreach ($file in $skill.files) {
        $path = Join-Path (Join-Path $SkillRoot $skill.name) $file.path
        $null = Read-Utf8 $path
        if ((Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash -ne $file.sha256) {
            throw "Installed skill differs from reviewed manifest: $path"
        }
    }
}

$addyNames = @(
    'interview-me', 'idea-refine', 'spec-driven-development', 'constraint-driven-development',
    'planning-and-task-breakdown', 'incremental-implementation', 'test-driven-development',
    'context-engineering', 'source-driven-development', 'doubt-driven-development',
    'frontend-ui-engineering', 'api-and-interface-design', 'browser-testing-with-devtools',
    'debugging-and-error-recovery', 'code-review-and-quality', 'code-simplification',
    'security-and-hardening', 'performance-optimization', 'git-workflow-and-versioning',
    'ci-cd-and-automation', 'deprecation-and-migration', 'documentation-and-adrs',
    'observability-and-instrumentation', 'shipping-and-launch', 'using-agent-skills'
)
$ponytailNames = @('ponytail', 'ponytail-review', 'ponytail-audit', 'ponytail-debt', 'ponytail-gain', 'ponytail-help')
foreach ($name in ($addyNames + $ponytailNames + $mattNames + @('graphify'))) {
    $skill = Read-Utf8 (Join-Path $SkillRoot "$name/SKILL.md")
    if ($skill -notmatch ('(?m)^name:\s*' + [regex]::Escape($name) + '\s*$')) {
        throw "Invalid skill name: $name"
    }
}
foreach ($name in ($ponytailNames + $mattNames + @('using-agent-skills'))) {
    $policy = Read-Utf8 (Join-Path $SkillRoot "$name/agents/openai.yaml")
    if ($policy -notmatch '(?m)^policy:\s*\r?\n\s+allow_implicit_invocation:\s*false\s*$') {
        throw "Skill must remain explicit-only: $name"
    }
}
foreach ($file in @('Scripts/python.exe', 'Scripts/graphify.exe')) {
    if (-not (Test-Path -LiteralPath (Join-Path $GraphifyRoot $file) -PathType Leaf)) {
        throw "Missing isolated Graphify executable: $file"
    }
}
Write-Output 'PASS: Guide, 37 installed skills, Matt file hashes, explicit-only policies, and Graphify executables.'
