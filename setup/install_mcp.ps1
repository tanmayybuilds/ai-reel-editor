<#
.SYNOPSIS
  Installs and configures the optional MCP servers & publishing helpers on Windows 10/11:
    - Google Flow MCP (Tools\flow-mcp -> Veo b-roll via signed-in Google account)
    - ElevenLabs MCP + Claude Code plugin (.claude\settings.json + https://api.us.elevenlabs.io/v1/mcp)
    - Pexels MCP (Tools\pexels-mcp.cmd via uvx pexels-mcp-server==0.0.4 + PEXELS_API_KEY in .env)
    - Checks optional cloudflared (used by Tools\post_trial_reel.py for Instagram Trial Reels)
  Writes git-ignored .mcp.json at the studio root with exact local Windows paths.
#>
param([switch]$SkipFlow, [switch]$RegisterClaude)

$ErrorActionPreference = 'Stop'
$Studio = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$Tools = Join-Path $Studio 'Tools'
Set-Location $Studio

function Step($text) { Write-Host "`n==> $text" -ForegroundColor Cyan }
function Ok($text) { Write-Host "    ok  $text" -ForegroundColor Green }
function Warn($text) { Write-Host "    !!  $text" -ForegroundColor Yellow }

Step '1/5  Ensure .env exists (keys stay local, git-ignored)'
$envFile = Join-Path $Studio '.env'
$envExample = Join-Path $Studio '.env.example'
if (-not (Test-Path $envFile) -and (Test-Path $envExample)) {
    Copy-Item $envExample $envFile
    Ok 'Created .env from .env.example (paste your API keys later)'
} else {
    Ok '.env already present (left untouched)'
}

Step '2/5  Check uv / uvx (required for Pexels MCP)'
$uv = Get-Command uv -ErrorAction SilentlyContinue
if (-not $uv) {
    if (Get-Command winget -ErrorAction SilentlyContinue) {
        Write-Host '    installing astral-sh.uv via winget'
        & winget install --id=astral-sh.uv -e --source winget --accept-package-agreements --accept-source-agreements
    }
}
$uvx = Get-Command uvx -ErrorAction SilentlyContinue
if ($uvx -or (Test-Path (Join-Path $env:USERPROFILE '.local\bin\uvx.exe'))) {
    Ok 'uv / uvx ready (pexels-mcp-server==0.0.4 runs via Tools\pexels-mcp.cmd)'
} else {
    Warn 'uv not found. Install it later with: winget install --id=astral-sh.uv -e'
}

Step '3/5  Google Flow MCP (Tools\flow-mcp)'
$flowDir = Join-Path $Tools 'flow-mcp'
$flowEntry = Join-Path $flowDir 'dist\index.js'
if (-not $SkipFlow) {
    if (-not (Get-Command git -ErrorAction SilentlyContinue) -or -not (Get-Command node -ErrorAction SilentlyContinue)) {
        Warn 'git and Node.js are required to build Tools\flow-mcp. Run setup\install.ps1 first.'
    } else {
        if (-not (Test-Path (Join-Path $flowDir '.git'))) {
            & git clone --depth 1 https://github.com/GTAI-1/flow-mcp.git $flowDir
            if ($LASTEXITCODE) { throw 'git clone GTAI-1/flow-mcp failed' }
        }
        if (-not (Test-Path $flowEntry)) {
            Push-Location $flowDir
            try {
                & npm.cmd ci --no-audit --no-fund
                if ($LASTEXITCODE) { throw 'npm ci failed in Tools\flow-mcp' }
                & npm.cmd run build
                if ($LASTEXITCODE) { throw 'npm run build failed in Tools\flow-mcp' }
            } finally { Pop-Location }
        }
        if (Test-Path $flowEntry) {
            Ok "flow-mcp built at $flowEntry"
        } else {
            Warn 'Tools\flow-mcp\dist\index.js missing after build'
        }
    }
} else {
    Warn 'Skipped flow-mcp (-SkipFlow)'
}

Step '4/5  Check optional cloudflared (used by Tools\post_trial_reel.py for IG trial uploads)'
if (Get-Command cloudflared -ErrorAction SilentlyContinue) {
    Ok 'cloudflared ready'
} else {
    Warn 'Optional: install cloudflared only if publishing Instagram Trial Reels: winget install --id Cloudflare.cloudflared -e'
}

Step '5/5  Write git-ignored .mcp.json at studio root'
$nodeExe = (Get-Command node -ErrorAction SilentlyContinue)
$nodeCmd = if ($nodeExe) { $nodeExe.Source } else { 'node' }
$pexelsCmd = Join-Path $Tools 'pexels-mcp.cmd'
$mcpConfig = [ordered]@{
    mcpServers = [ordered]@{
        flow = [ordered]@{
            type = 'stdio'
            command = $nodeCmd
            args = @($flowEntry)
            env = @{}
        }
        elevenlabs = [ordered]@{
            type = 'http'
            url = 'https://api.us.elevenlabs.io/v1/mcp'
        }
        pexels = [ordered]@{
            type = 'stdio'
            command = $pexelsCmd
            args = @()
            env = @{}
        }
    }
}
$mcpPath = Join-Path $Studio '.mcp.json'
[IO.File]::WriteAllText($mcpPath, ($mcpConfig | ConvertTo-Json -Depth 6), (New-Object Text.UTF8Encoding $false))
Ok "Wrote $mcpPath (git-ignored)"

if ($RegisterClaude -and (Get-Command claude -ErrorAction SilentlyContinue)) {
    & claude mcp add -s user pexels -- $pexelsCmd 2>$null
    & claude mcp add -s user flow -- $nodeCmd $flowEntry 2>$null
    & claude mcp add -s user --transport http elevenlabs https://api.us.elevenlabs.io/v1/mcp 2>$null
    & claude plugin marketplace add elevenlabs/plugin 2>$null
    & claude plugin install elevenlabs@elevenlabs 2>$null
    Ok 'Registered flow, elevenlabs, pexels MCP + elevenlabs plugin in Claude Code user scope'
}

Write-Host "`nNext steps to sign in / add keys:" -ForegroundColor Cyan
Write-Host "  1. Google Flow:    cd Tools\flow-mcp ; npm.cmd run login"
Write-Host "  2. ElevenLabs:     sign in via /mcp inside Claude Code (or paste ELEVENLABS_API_KEY in .env)"
Write-Host "  3. Pexels & IG:    paste PEXELS_API_KEY and IG_ACCESS_TOKEN / IG_USER_ID into .env"
