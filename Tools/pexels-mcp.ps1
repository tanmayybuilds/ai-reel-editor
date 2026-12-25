<#
.SYNOPSIS
  Starts the Pexels MCP server (pexels-mcp-server==0.0.4) on Windows.
  Reads PEXELS_API_KEY from the studio's git-ignored .env (or .env.local).
#>
$ErrorActionPreference = 'Stop'
$Tools = Split-Path -Parent $MyInvocation.MyCommand.Path
$Studio = (Resolve-Path (Join-Path $Tools '..')).Path

foreach ($envName in @('.env', '.env.local')) {
    $envPath = Join-Path $Studio $envName
    if (Test-Path $envPath) {
        foreach ($line in Get-Content $envPath -Encoding UTF8) {
            if ($line -match '^\s*PEXELS_API_KEY\s*=\s*(.+?)\s*$') {
                $val = $Matches[1].Trim().Trim('"').Trim("'")
                if ($val) { $env:PEXELS_API_KEY = $val }
            }
        }
    }
}

$uvx = Get-Command uvx -ErrorAction SilentlyContinue
if (-not $uvx) {
    $fallback = Join-Path $env:USERPROFILE '.local\bin\uvx.exe'
    if (Test-Path $fallback) { $uvx = $fallback }
} else {
    $uvx = $uvx.Source
}
if (-not $uvx) {
    [Console]::Error.WriteLine('uvx not found on PATH. Install uv: winget install --id=astral-sh.uv -e')
    exit 1
}

Set-Location $Tools
& $uvx pexels-mcp-server==0.0.4
exit $LASTEXITCODE
