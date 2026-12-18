$ErrorActionPreference = 'Stop'
$scriptPath = Join-Path $PSScriptRoot 'skill_links.py'
if (Get-Command py -ErrorAction SilentlyContinue) {
    & py -3 $scriptPath uninstall @args
} else {
    & python $scriptPath uninstall @args
}
exit $LASTEXITCODE
