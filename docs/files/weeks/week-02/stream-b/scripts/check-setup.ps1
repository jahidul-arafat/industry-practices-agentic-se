# Week 2 setup check for Windows (PowerShell 5.1 or PowerShell 7).
# Checks Git (from Week 1), the GitHub CLI (gh), gh login, the "project" scope,
# and that the Track 2 local model (Ollama + qwen2.5-coder) answers.
# It only reads; it changes nothing and downloads nothing.
# To test a different local model:  $env:W2_MODEL = "qwen2.5-coder:7b"
# Ollama address: $env:OLLAMA_HOST_URL, else $env:OLLAMA_API_BASE, else http://127.0.0.1:11434.
#
# Run from the repository root:
#   powershell -ExecutionPolicy Bypass -File weeks\week-02\stream-b\scripts\check-setup.ps1

$script:Pass = 0
$script:Fail = 0
$script:Warn = 0

function Ok($msg)        { Write-Host "  [ OK ]  $msg" -ForegroundColor Green; $script:Pass++ }
function Bad($msg, $fix) { Write-Host "  [FAIL]  $msg" -ForegroundColor Red; Write-Host "          Fix: $fix"; $script:Fail++ }
function Warn($msg, $fix){ Write-Host "  [WARN]  $msg" -ForegroundColor Yellow; Write-Host "          Fix: $fix"; $script:Warn++ }
function Has($cmd)       { return [bool](Get-Command $cmd -ErrorAction SilentlyContinue) }

Write-Host "Week 2 setup check (Windows)"
Write-Host ""

# 1. Git
if (Has "git") {
    Ok ("Git found: " + (git --version))
    $name  = git config --global user.name
    $email = git config --global user.email
    if ($name -and $email) { Ok "Git user.name and user.email are set" }
    else { Bad "Git user.name or user.email is not set" 'git config --global user.name "Your Name" (see Week 1 setup)' }
} else {
    Bad "Git not found" "install Git (see the Week 1 setup guide)"
}

# 2. GitHub CLI
$minGh = [version]"2.40.0"
if (Has "gh") {
    $first = (gh --version | Select-Object -First 1)
    if ($first -match 'gh version (\d+\.\d+\.\d+)') {
        $ghVersion = [version]$Matches[1]
        if ($ghVersion -ge $minGh) { Ok "GitHub CLI found: gh $ghVersion" }
        else { Bad "gh $ghVersion is older than $minGh" "winget upgrade --id GitHub.cli --source winget" }
    } else {
        Warn "Could not read the gh version: $first" "run: gh --version"
    }

    # 3. Logged in? gh auth status writes to stderr, so merge the streams.
    $authOut = (& gh auth status 2>&1 | Out-String)
    if ($LASTEXITCODE -eq 0) {
        if ($authOut -match 'Logged in to (\S+) account (\S+)') {
            Ok ("gh is logged in: " + $Matches[2] + " on " + $Matches[1])
        } else {
            Ok "gh is logged in"
        }
        # 4. project scope
        $scopeLine = ($authOut -split "`n" | Where-Object { $_ -match 'Token scopes' } | Select-Object -First 1)
        if (-not $scopeLine) {
            Warn "Could not read token scopes" "run: gh auth status   and look for 'project' in Token scopes"
        } elseif ($scopeLine -match "'project'") {
            Ok "Token has the 'project' scope"
        } else {
            Bad "Token is missing the 'project' scope" "gh auth refresh -s project"
        }
    } else {
        Bad "gh is not logged in" "gh auth login"
    }
} else {
    Bad "GitHub CLI (gh) not found" "winget install --id GitHub.cli --source winget, then open a NEW terminal window"
}

# 5. Python (used by affinity.py). "py" is the Windows launcher.
$py = $null
foreach ($candidate in @("py", "python", "python3")) {
    if (Has $candidate) {
        $v = (& $candidate --version 2>&1 | Out-String).Trim()
        if ($v -match 'Python (\d+)\.(\d+)') { $py = $candidate; break }
    }
}
if ($py) {
    if ([int]$Matches[1] -gt 3 -or ([int]$Matches[1] -eq 3 -and [int]$Matches[2] -ge 10)) { Ok "Python found: $v" }
    else { Warn "Python is older than 3.10: $v" "install Python 3.10+ (see Week 1 setup)" }
} else {
    Bad "Python not found" "install Python 3.10+ (see Week 1 setup)"
}

# 6. VS Code command line (optional)
if (Has "code") { Ok "VS Code 'code' command found" }
else { Warn "VS Code 'code' command not on PATH (optional)" "reinstall VS Code with 'Add to PATH' ticked, then open a new terminal" }

# 7. Track 2 local model (from Week 1). Problems here are warnings, not failures.
$ollamaUrl = if ($env:OLLAMA_HOST_URL) { $env:OLLAMA_HOST_URL } elseif ($env:OLLAMA_API_BASE) { $env:OLLAMA_API_BASE } else { "http://127.0.0.1:11434" }
if (-not (Has "ollama") -and -not $env:OLLAMA_API_BASE) {
    Warn "Ollama not found (Track 2, Week 1)" "finish the Week 1 Track 2 setup (docs/agentic-toolchain.md)"
} else {
    $tags = $null
    try { $tags = Invoke-RestMethod -Uri "$ollamaUrl/api/tags" -TimeoutSec 10 } catch { $tags = $null }
    if (-not $tags) {
        Warn "Ollama is not running at $ollamaUrl" "start the Ollama app, or run: ollama serve"
    } else {
        $names = @($tags.models | ForEach-Object { $_.name })
        $model = if ($env:W2_MODEL) { $env:W2_MODEL } else { $names | Where-Object { $_ -like "qwen2.5-coder*" } | Select-Object -First 1 }
        if (-not $model) {
            Warn "No qwen2.5-coder model in Ollama" "finish Week 1 Track 2: ollama pull qwen2.5-coder:3b (1.9 GB, use Wi-Fi)"
        } elseif ($names -notcontains $model) {
            Warn "Model $model is not in Ollama" "run: ollama list   and pick a model you have"
        } else {
            Write-Host "  ....    asking $model for a one-word answer (the first load can take a minute)"
            $body = @{ model = $model; prompt = "Reply with the single word OK."; stream = $false; options = @{ num_predict = 5 } } | ConvertTo-Json
            try {
                $reply = Invoke-RestMethod -Uri "$ollamaUrl/api/generate" -Method Post -Body $body -ContentType "application/json" -TimeoutSec 180
                $answer = ("" + $reply.response).Trim()
            } catch { $answer = "" }
            if ($answer) { Ok ("Local model $model answered: " + $answer.Substring(0, [Math]::Min(40, $answer.Length))) }
            else { Warn "Local model $model did not answer" "run: ollama run $model `"Say OK`"   and read the error" }
        }
    }
}

Write-Host ""
Write-Host "Result: $script:Pass OK, $script:Warn warning(s), $script:Fail failed"
if ($script:Fail -gt 0) {
    Write-Host "Fix the FAIL items, then run this check again."
    exit 1
}
Write-Host "You are ready for the Week 2 lab."
exit 0
