$ErrorActionPreference = 'Stop'
$scriptPath = Join-Path $PSScriptRoot 'skill_links.py'
if (Get-Command py -ErrorAction SilentlyContinue) {
    & py -3 $scriptPath install @args
} else {
    & python $scriptPath install @args
}
exit $LASTEXITCODE
