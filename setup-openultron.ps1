# setup-openultron.ps1
# Sets up OpenUltron on Windows, following docs/getting-started/voice-assistant.md
# (steps 1-5, OmniRoute included).
#
# Run it from the folder you want OpenUltron cloned into, in a normal PowerShell window:
#   powershell -ExecutionPolicy Bypass -File .\setup-openultron.ps1
# Safe to re-run: it skips what is already installed and keeps an existing
# STORAGE_ENCRYPTION_KEY.

$ErrorActionPreference = 'Stop'
$ParentDir = (Get-Location).Path
$RepoDir   = Join-Path $ParentDir 'OpenUltron'

function Step($msg) { Write-Host "`n=== $msg ===" -ForegroundColor Cyan }
function Have($cmd) { [bool](Get-Command $cmd -ErrorAction SilentlyContinue) }
function Refresh-Path {
    $machine = [Environment]::GetEnvironmentVariable('Path', 'Machine')
    $user    = [Environment]::GetEnvironmentVariable('Path', 'User')
    $env:Path = "$machine;$user"
}
function Check($what) { if ($LASTEXITCODE -ne 0) { throw "$what failed (exit code $LASTEXITCODE)" } }
function Winget-Install($id) {
    Write-Host "Installing $id with winget..."
    winget install --id $id -e --source winget --accept-package-agreements --accept-source-agreements --silent
    if ($LASTEXITCODE -ne 0 -and $LASTEXITCODE -ne -1978335189) {  # -1978335189 = already installed
        throw "winget install $id failed (exit code $LASTEXITCODE)"
    }
    Refresh-Path
}

if (-not (Have 'winget')) { throw 'winget was not found. Install "App Installer" from the Microsoft Store, then re-run.' }

# ---------------------------------------------------------------- prerequisites
Step 'Checking prerequisites'

if (Have 'git') { Write-Host "Git: $(git --version)" } else { Winget-Install 'Git.Git' }

# Python 3.11-3.13 (3.14 is unsupported)
$pyOk = $false
foreach ($v in '3.13', '3.12', '3.11') {
    if (Have 'py') { & py "-$v" --version *> $null; if ($LASTEXITCODE -eq 0) { $pyOk = $true; Write-Host "Python: $v (py launcher)"; break } }
}
if (-not $pyOk -and (Have 'python')) {
    $ver = (& python -c "import sys; print('%d.%d' % sys.version_info[:2])" 2>$null)
    if ($ver -in '3.11', '3.12', '3.13') { $pyOk = $true; Write-Host "Python: $ver" }
}
if (-not $pyOk) { Winget-Install 'Python.Python.3.13' }

if (Have 'uv') { Write-Host "uv: $(uv --version)" } else { Winget-Install 'astral-sh.uv' }

$nodeOk = $false
if (Have 'node') {
    $nodeMajor = [int]((node --version).TrimStart('v').Split('.')[0])
    if ($nodeMajor -ge 22) { $nodeOk = $true; Write-Host "Node.js: $(node --version)" }
    else { Write-Host "Node.js $(node --version) is older than 22; upgrading." }
}
if (-not $nodeOk) { Winget-Install 'OpenJS.NodeJS.LTS' }

if (Have 'ollama') { Write-Host "Ollama: $(ollama --version)" } else { Winget-Install 'Ollama.Ollama' }

foreach ($c in 'git', 'uv', 'node', 'npm', 'ollama') {
    if (-not (Have $c)) { throw "$c is still not on PATH. Open a new PowerShell window and re-run this script." }
}

# ---------------------------------------------------------------- 1. clone
Step '1. Cloning OpenUltron'
if (Test-Path (Join-Path $RepoDir '.git')) {
    Write-Host "Already cloned at $RepoDir; pulling latest."
    git -C $RepoDir pull --ff-only; Check 'git pull'
} else {
    git clone https://github.com/codeWithNitish01/OpenUltron.git $RepoDir; Check 'git clone'
}
Set-Location $RepoDir

# ---------------------------------------------------------------- 2. dependencies
Step '2. Installing Python dependencies (uv sync)'
uv sync --locked --extra desktop --extra voice --extra ultron-desktop --extra browser; Check 'uv sync'

Step '2. Installing and building the HUD frontend'
Push-Location frontend
npm ci; Check 'npm ci'
npm run build; Check 'npm run build'
Pop-Location

# ---------------------------------------------------------------- 3. Ollama
Step '3. Pulling the Ollama model qwen3.5:2b'
ollama list *> $null
if ($LASTEXITCODE -ne 0) {
    Write-Host 'Ollama is not running; starting it.'
    Start-Process ollama -ArgumentList 'serve' -WindowStyle Hidden
    Start-Sleep -Seconds 5
}
ollama pull qwen3.5:2b; Check 'ollama pull'

Step '3. Running ultron init'
uv run ultron init --engine ollama --no-download --no-analytics --force; Check 'ultron init'

# ---------------------------------------------------------------- 4. OmniRoute
Step '4. Installing OmniRoute'
npm install -g omniroute; Check 'npm install -g omniroute'
Refresh-Path

# Fixed storage key, so saved provider keys survive restarts. Kept if one already exists.
$omniDir = Join-Path $env:USERPROFILE '.omniroute'
$omniEnv = Join-Path $omniDir '.env'
New-Item -ItemType Directory -Force -Path $omniDir | Out-Null
$envText = if (Test-Path $omniEnv) { Get-Content $omniEnv -Raw } else { '' }
if ($envText -match '(?m)^\s*STORAGE_ENCRYPTION_KEY\s*=\s*\S+') {
    Write-Host "STORAGE_ENCRYPTION_KEY already set in $omniEnv; leaving it unchanged."
} else {
    $bytes = New-Object byte[] 32
    [System.Security.Cryptography.RandomNumberGenerator]::Create().GetBytes($bytes)
    $key = -join ($bytes | ForEach-Object { $_.ToString('x2') })
    $line = "STORAGE_ENCRYPTION_KEY=$key"
    if ($envText -and -not $envText.EndsWith("`n")) { $line = "`r`n$line" }
    Add-Content -Path $omniEnv -Value $line -Encoding ASCII
    Write-Host "Wrote a new STORAGE_ENCRYPTION_KEY to $omniEnv"
}

# default_model = "ultron-free" under [intelligence]
Step '4. Setting default_model = "ultron-free"'
$cfg = Join-Path $env:USERPROFILE '.openjarvis\config.toml'
if (-not (Test-Path $cfg)) { throw "$cfg not found; ultron init should have created it." }
$lines = [System.Collections.Generic.List[string]](Get-Content $cfg)
$start = -1
for ($i = 0; $i -lt $lines.Count; $i++) { if ($lines[$i].Trim() -eq '[intelligence]') { $start = $i; break } }
if ($start -lt 0) {
    $lines.Add(''); $lines.Add('[intelligence]'); $lines.Add('default_model = "ultron-free"')
} else {
    $end = $lines.Count
    for ($i = $start + 1; $i -lt $lines.Count; $i++) { if ($lines[$i].TrimStart().StartsWith('[')) { $end = $i; break } }
    $done = $false
    for ($i = $start + 1; $i -lt $end; $i++) {
        if ($lines[$i] -match '^\s*default_model\s*=') { $lines[$i] = 'default_model = "ultron-free"'; $done = $true; break }
    }
    if (-not $done) { $lines.Insert($start + 1, 'default_model = "ultron-free"') }
}
$utf8NoBom = New-Object System.Text.UTF8Encoding($false)
[System.IO.File]::WriteAllLines($cfg, $lines, $utf8NoBom)
Write-Host "Updated $cfg"

Step '4. Starting OmniRoute on 127.0.0.1:20128'
$listening = Get-NetTCPConnection -LocalPort 20128 -State Listen -ErrorAction SilentlyContinue
if (-not $listening) {
    $env:OMNIROUTE_SERVER_HOST = '127.0.0.1'
    Start-Process powershell -ArgumentList '-NoExit', '-Command', "`$env:OMNIROUTE_SERVER_HOST='127.0.0.1'; omniroute --no-open" -WorkingDirectory $omniDir
    for ($i = 0; $i -lt 30 -and -not $listening; $i++) {
        Start-Sleep -Seconds 2
        $listening = Get-NetTCPConnection -LocalPort 20128 -State Listen -ErrorAction SilentlyContinue
    }
}
if ($listening) {
    Write-Host 'OmniRoute is up; opening the dashboard.'
    Start-Process 'http://127.0.0.1:20128'
} else {
    Write-Warning 'OmniRoute did not start listening on port 20128 within 60s. Check its window for errors.'
}

# ---------------------------------------------------------------- 5. verify
Step '5. ultron doctor'
uv run ultron doctor
$doctorExit = $LASTEXITCODE

Write-Host ''
if ($doctorExit -eq 0) { Write-Host 'Setup finished and ultron doctor passed.' -ForegroundColor Green }
else { Write-Host "ultron doctor reported problems (exit code $doctorExit). See its output above." -ForegroundColor Yellow }
Write-Host @"

Still to do by hand (step 4 of the doc):
  - In the OmniRoute dashboard, add your NVIDIA (nvapi-...) and/or OpenRouter (sk-or-...) keys
    and create a combo named  ultron-free .
  - Create %USERPROFILE%\.openjarvis\cloud-keys.env with:
        NVIDIA_API_KEY=nvapi-...
        OPENROUTER_API_KEY=sk-or-...
        OMNIROUTE_LOCAL_FALLBACK=qwen3.5:2b
Launch Ultron: double-click "Start Ultron.cmd" in $RepoDir
"@
