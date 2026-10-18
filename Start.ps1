# Optional PowerShell entry point; the VS Code task uses START.bat directly.
# All arguments are forwarded to the same interpreter discovery and starter.
$ErrorActionPreference = 'Stop'
Push-Location -LiteralPath $PSScriptRoot
try {
    & (Join-Path $PSScriptRoot 'START.bat') @args
    $dejaMettExitCode = $LASTEXITCODE
} finally {
    Pop-Location
}
exit $dejaMettExitCode
