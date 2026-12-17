# Week 2 setup check for Windows (PowerShell 5.1 or PowerShell 7).
# Checks Git (from Week 1), the GitHub CLI (gh), gh login, and the "project" scope.
# It only reads; it changes nothing.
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

Write-Host ""
Write-Host "Result: $script:Pass OK, $script:Warn warning(s), $script:Fail failed"
if ($script:Fail -gt 0) {
    Write-Host "Fix the FAIL items, then run this check again."
    exit 1
}
Write-Host "You are ready for the Week 2 lab."
exit 0
