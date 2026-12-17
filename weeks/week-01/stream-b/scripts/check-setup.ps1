# Week 1 setup check for Windows (PowerShell 5.1 or PowerShell 7).
#
# Usage (in PowerShell, from this folder):
#   powershell -ExecutionPolicy Bypass -File .\check-setup.ps1
#   powershell -ExecutionPolicy Bypass -File .\check-setup.ps1 | Tee-Object my-setup-check.txt
#
# It prints the version of each tool, PASS or FAIL against the course
# minimum, and your Git identity. It changes nothing on your computer.
# Exit code: 0 if every required check passes, 1 otherwise.

$ErrorActionPreference = 'Continue'
$script:Fails = 0
$script:Warns = 0

function Write-Row([string]$Result, [string]$Tool, [string]$Version, [string]$Note) {
    Write-Output ('{0,-6} {1,-16} {2,-12} {3}' -f $Result, $Tool, $Version, $Note)
}

function Get-FirstVersion([string]$Text) {
    $m = [regex]::Match($Text, '\d+\.\d+(\.\d+)?')
    if ($m.Success) { return $m.Value } else { return $null }
}

function Test-VersionAtLeast([string]$Have, [string]$Need) {
    $h = @($Have.Split('.') | ForEach-Object { [int]$_ }) + @(0, 0, 0)
    $n = @($Need.Split('.') | ForEach-Object { [int]$_ }) + @(0, 0, 0)
    for ($i = 0; $i -lt 3; $i++) {
        if ($h[$i] -gt $n[$i]) { return $true }
        if ($h[$i] -lt $n[$i]) { return $false }
    }
    return $true
}

function Test-Tool([string]$Name, [string]$Exe, [string]$VersionArg, [string]$Min, [bool]$Required, [string]$Hint) {
    $cmd = Get-Command $Exe -ErrorAction SilentlyContinue | Select-Object -First 1
    if (-not $cmd) {
        if ($Required) {
            Write-Row 'FAIL' $Name 'missing' "need $Min or newer. $Hint"
            $script:Fails++
        } else {
            Write-Row 'WARN' $Name 'missing' "optional now. $Hint"
            $script:Warns++
        }
        return
    }
    # The Microsoft Store 'python' stub opens the Store instead of running Python.
    if ($cmd.Source -like '*\WindowsApps\*' -and $Exe -like 'python*') {
        Write-Row 'FAIL' $Name 'store stub' 'this is the Microsoft Store shortcut, not Python. See the Windows guide.'
        $script:Fails++
        return
    }
    $out = (& $Exe $VersionArg 2>&1 | Select-Object -First 1) -as [string]
    $ver = Get-FirstVersion $out
    if (-not $ver) {
        Write-Row 'WARN' $Name 'unknown' "could not read version from: $out"
        $script:Warns++
    } elseif (Test-VersionAtLeast $ver $Min) {
        Write-Row 'PASS' $Name $ver "minimum $Min"
    } elseif ($Required) {
        Write-Row 'FAIL' $Name $ver "too old, need $Min or newer. $Hint"
        $script:Fails++
    } else {
        Write-Row 'WARN' $Name $ver "older than $Min. $Hint"
        $script:Warns++
    }
}

Write-Output 'Week 1 setup check'
Write-Output ('Date:     {0}' -f (Get-Date -Format 'yyyy-MM-dd HH:mm'))
Write-Output ('System:   {0}' -f [System.Environment]::OSVersion.VersionString)
Write-Output ('Shell:    PowerShell {0}' -f $PSVersionTable.PSVersion)
Write-Output ''

Write-Output 'Tools'
Write-Row 'RESULT' 'TOOL' 'VERSION' 'NOTE'
Test-Tool 'git'    'git'    '--version' '2.28' $true  'See the Windows setup guide.'
# On Windows, Python is usually 'python' (or the 'py' launcher), not 'python3'.
if (Get-Command 'py' -ErrorAction SilentlyContinue) {
    Test-Tool 'python (py)' 'py' '--version' '3.10' $true 'Install Python 3.10 or newer.'
} else {
    Test-Tool 'python' 'python' '--version' '3.10' $true 'Install Python 3.10 or newer.'
}
Test-Tool 'node'   'node'   '--version' '20.0' $true  'Install the Node.js LTS release.'
Test-Tool 'npm'    'npm'    '--version' '9.0'  $true  'npm comes with Node.js.'
Test-Tool 'code'   'code'   '--version' '1.80' $false 'Install VS Code; reopen the terminal.'
Test-Tool 'gh'     'gh'     '--version' '2.0'  $false 'GitHub CLI is needed from Week 2.'
Write-Output ''

Write-Output 'Git settings'
if (Get-Command 'git' -ErrorAction SilentlyContinue) {
    foreach ($key in @('user.name', 'user.email')) {
        $val = (git config --global --get $key 2>$null) -as [string]
        if ($val) {
            Write-Row 'PASS' $key 'set' $val
        } else {
            Write-Row 'FAIL' $key 'not set' "run: git config --global $key `"...`""
            $script:Fails++
        }
    }
    $branch = (git config --global --get init.defaultBranch 2>$null) -as [string]
    if ($branch -eq 'main') {
        Write-Row 'PASS' 'defaultBranch' 'main' ''
    } else {
        if (-not $branch) { $branch = 'not set' }
        Write-Row 'WARN' 'defaultBranch' $branch 'run: git config --global init.defaultBranch main'
        $script:Warns++
    }
    $crlf = (git config --global --get core.autocrlf 2>$null) -as [string]
    if ($crlf -eq 'true') {
        Write-Row 'PASS' 'core.autocrlf' 'true' ''
    } else {
        if (-not $crlf) { $crlf = 'not set' }
        Write-Row 'WARN' 'core.autocrlf' $crlf 'run: git config --global core.autocrlf true'
        $script:Warns++
    }
} else {
    Write-Row 'FAIL' 'git config' '-' 'install Git first'
    $script:Fails++
}
Write-Output ''

if ($script:Fails -eq 0) {
    Write-Output "RESULT: PASS ($($script:Warns) warning(s)). Your computer is ready for Week 1."
    exit 0
} else {
    Write-Output "RESULT: FAIL ($($script:Fails) failed, $($script:Warns) warning(s)). Fix the FAIL lines, then run this again."
    exit 1
}
