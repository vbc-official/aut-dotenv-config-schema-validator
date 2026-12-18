<#
.SYNOPSIS
PowerShell runner for standalone skill repository aut-dotenv-config-schema-validator.
#>
[CmdletBinding()]
param(
    [ValidateSet('Info', 'Checklist', 'Template', 'Validate', 'InstallLocal')]
    [string]$Mode = 'Info',
    [string]$Path = '',
    [string]$TargetDir = '.agents/skills/aut-dotenv-config-schema-validator'
)

$ErrorActionPreference = 'Stop'
$SkillId = '248'
$SkillSlug = 'aut-dotenv-config-schema-validator'
$RepoUrl = 'https://github.com/vbc-official/aut-dotenv-config-schema-validator.git'

$RequiredInputs = @(
    @{ Field = 'Language & Validation Library'; Detail = 'Node.js/TypeScript (`zod`, `envalid`, `@t3-oss/env-core`), Python (`pydantic-settings`), or Go (`envconfig`/`caarlos0/env`).' },
    @{ Field = 'Config Keys & Constraints'; Detail = 'List of required vs. optional variables, types, defaults, enum choices, and conditional rules (e.g., prod vs. dev).' },
    @{ Field = 'Secret & Redaction Rules'; Detail = 'Keys containing credentials/tokens that must be masked in diagnostics and excluded from Git.' },
    @{ Field = 'CI Sync Check'; Detail = 'Whether CI should verify `.env.example` contains all keys declared in the schema.' }
)
$Checklist = @(
    'Centralized typed config schema module (`zod` / `pydantic-settings`) imported at app entry.',
    'Explicit boolean/number/URL coercion and production-mode refinements.',
    'Redacted multi-error startup reporter exiting with code `1` on failure.',
    'Updated `.env.example` and `.gitignore`, plus unit tests for valid/invalid configs.'
)

switch ($Mode) {
    'Info' {
        [PSCustomObject]@{
            Id = $SkillId
            Slug = $SkillSlug
            Title = 'Validating Environment Variables and Config Schemas at Startup'
            Category = 'Workflow Automation & Scripting'
            RequiredInputs = $RequiredInputs.Count
            ChecklistItems = $Checklist.Count
            CloneCommand = "git clone $RepoUrl $TargetDir"
        } | Format-List
    }
    'Checklist' {
        for ($i = 0; $i -lt $Checklist.Count; $i++) {
            Write-Output ("{0}. [ ] {1}" -f ($i + 1), $Checklist[$i])
        }
    }
    'Template' {
        $outPath = if ($Path) { $Path } else { "$SkillSlug-input.json" }
        $tpl = [ordered]@{}
        foreach ($item in $RequiredInputs) { $tpl[$item.Field] = '' }
        $tpl | ConvertTo-Json -Depth 4 | Set-Content -Path $outPath -Encoding UTF8
        Write-Output "Created template at $outPath"
    }
    'Validate' {
        if (-not $Path -or -not (Test-Path $Path)) { throw "Provide an existing JSON file via -Path." }
        $payload = Get-Content -Path $Path -Raw -Encoding UTF8 | ConvertFrom-Json
        $missing = @()
        $present = @()
        foreach ($item in $RequiredInputs) {
            $f = $item.Field
            $val = $payload.$f
            if ($null -eq $val -or [string]::IsNullOrWhiteSpace([string]$val)) { $missing += $f } else { $present += $f }
        }
        [PSCustomObject]@{ Skill = $SkillSlug; Ready = ($missing.Count -eq 0); Present = $present; Missing = $missing } | ConvertTo-Json -Depth 4
        if ($missing.Count -gt 0) { exit 2 }
    }
    'InstallLocal' {
        git clone $RepoUrl $TargetDir
    }
}
