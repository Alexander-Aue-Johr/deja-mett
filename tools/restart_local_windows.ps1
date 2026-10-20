[CmdletBinding(SupportsShouldProcess)]
param(
    [ValidateRange(1, 65535)][int]$Port = 8766,
    [string]$ProjectRoot
)

$ErrorActionPreference = 'Stop'
if ($env:OS -ne 'Windows_NT') { throw 'Dieser Task ist nur fuer lokales Windows vorgesehen.' }
if (-not $ProjectRoot) { $ProjectRoot = Split-Path -Parent $PSScriptRoot }
$ProjectRoot = (Resolve-Path -LiteralPath $ProjectRoot).Path
$starter = Join-Path $ProjectRoot 'START.bat'
if (-not (Test-Path -LiteralPath $starter -PathType Leaf)) { throw "START.bat fehlt: $ProjectRoot" }

function Test-DejaProject([string]$Directory) {
    try {
        $metadata = Get-Content -LiteralPath (Join-Path $Directory 'data\metadata.json') -Raw | ConvertFrom-Json
        return $metadata.title -match '^Deja\s+METT$' -and
            (Test-Path -LiteralPath (Join-Path $Directory 'web\js\app.js'))
    } catch { return $false }
}

# Inspect local Python processes only. Never stop terminals, VS Code, SSH or
# every Python process merely because it owns a familiar port.
$candidates = @(Get-CimInstance Win32_Process | Where-Object {
    $_.Name -match '^(python(?:w|3(?:\.\d+)?)?|py)\.exe$' -and
    $_.CommandLine -match '(?i)(\bstart\.py\b|\bhttp\.server\b)'
})
$listeners = @(Get-NetTCPConnection -State Listen -ErrorAction SilentlyContinue)
foreach ($process in $candidates) {
    $isDeja = $false
    # START.bat and VS Code normally pass an absolute script path. This also
    # identifies servers still building their catalogue before opening a port.
    $scriptPaths = [regex]::Matches($process.CommandLine, '(?i)"(?<path>[A-Z]:\\[^"\r\n]*\\start\.py)"|(?<path>[A-Z]:\\[^\s"]*\\start\.py)')
    foreach ($match in $scriptPaths) {
        if (Test-DejaProject (Split-Path -Parent $match.Groups['path'].Value)) { $isDeja = $true; break }
    }
    # Relative `python start.py` has no absolute path in its command line.
    # Confirm the served catalogue identity on that exact local Python PID.
    if (-not $isDeja) {
        foreach ($listener in $listeners | Where-Object { $_.OwningProcess -eq $process.ProcessId }) {
            try {
                $uri = 'http://127.0.0.1:{0}/data/canonical/metadata.json' -f $listener.LocalPort
                $metadata = Invoke-RestMethod -Uri $uri -TimeoutSec 2 -Proxy $null
                if ($metadata.title -match '^Deja\s+METT$') { $isDeja = $true; break }
            } catch { }
        }
    }
    if ($isDeja -and $PSCmdlet.ShouldProcess("Deja METT PID $($process.ProcessId)", 'Lokalen Server stoppen')) {
        Stop-Process -Id $process.ProcessId -Force -ErrorAction Stop
        Wait-Process -Id $process.ProcessId -Timeout 10 -ErrorAction SilentlyContinue
        Write-Host "Lokaler Deja-METT-Server gestoppt: PID $($process.ProcessId)"
    }
}

if ($PSCmdlet.ShouldProcess("$ProjectRoot auf 127.0.0.1:$Port", 'Deja METT starten')) {
    $env:DEJA_METT_PORT = [string]$Port
    $env:DEJA_METT_TASK = '1'
    & $starter --host 127.0.0.1 --strict-port
    exit $LASTEXITCODE
}
