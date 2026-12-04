# Copies the code in this repo into the game's save folder, the opposite of sync.ps1:
#   farming/*.py, mining/best/*.py and mining/progress_achievement/*.py all go into the save.
# Before copying it runs tools/check.py, and stops if the check finds a problem.
# Files are written with Windows line endings, like the game writes them.
# A file is skipped when the game's copy already has the same code.
# A game file that has changes the repo doesn't have (it differs from every committed version too)
# is left alone, so work done in the game is never lost. Run sync.ps1 first to bring it into the repo,
# or add -Force to overwrite it anyway.
# Every game file that gets overwritten is backed up first, outside the save folder so the game
# doesn't load it: ...\TheFarmerWasReplaced\DeployBackup\<SaveName>\<date-time>\
# Never deletes anything.
param(
    [string]$SaveName = "MinerRun",
    [switch]$Force,
    [switch]$SkipCheck
)

$gameDir = Join-Path $env:USERPROFILE "AppData\LocalLow\TheFarmerWasReplaced\TheFarmerWasReplaced"
$saveDir = Join-Path $gameDir "Saves\$SaveName"
$sources = @("farming", "mining\best", "mining\progress_achievement")

if (-not (Test-Path -LiteralPath $saveDir)) {
    Write-Error "Save '$SaveName' not found at: $saveDir"
    exit 1
}

if (-not $SkipCheck) {
    $python = Get-Command python -ErrorAction SilentlyContinue
    if ($null -eq $python) {
        Write-Output "Python not found, skipping the code check."
    } else {
        & $python.Source -I (Join-Path $PSScriptRoot "tools\check.py")
        if ($LASTEXITCODE -ne 0) {
            Write-Error "The code check found problems. Fix them, or add -SkipCheck to copy anyway."
            exit 1
        }
    }
}

# Compares code without caring about line endings or blank space at the end of the file.
function Get-Plain([string]$text) {
    return ($text -replace "`r", "").TrimEnd()
}

$utf8 = New-Object System.Text.UTF8Encoding $false
$backupDir = Join-Path $gameDir ("DeployBackup\$SaveName\" + (Get-Date -Format "yyyyMMdd-HHmmss"))
$copied = 0
$added = 0
$same = 0
$kept = 0

foreach ($folder in $sources) {
    $dir = Join-Path $PSScriptRoot $folder
    foreach ($file in @(Get-ChildItem -LiteralPath $dir -Filter "*.py" -File)) {
        $repoText = [System.IO.File]::ReadAllText($file.FullName)
        $target = Join-Path $saveDir $file.Name
        if (Test-Path -LiteralPath $target) {
            $gameText = [System.IO.File]::ReadAllText($target)
            if ((Get-Plain $gameText) -eq (Get-Plain $repoText)) {
                $same++
                continue
            }
            if (-not $Force) {
                # The game's copy is only safe to replace when it is an older version of the repo
                # file, from any commit (a Steam Cloud sync can bring back a copy several commits old).
                $gitPath = ($folder + "/" + $file.Name) -replace "\\", "/"
                $old = $false
                foreach ($commit in @(& git -C $PSScriptRoot log --format=%h -- $gitPath 2>$null)) {
                    $committed = (& git -C $PSScriptRoot show "${commit}:$gitPath" 2>$null) -join "`n"
                    if ($LASTEXITCODE -eq 0 -and (Get-Plain $gameText) -eq (Get-Plain $committed)) {
                        $old = $true
                        break
                    }
                }
                if (-not $old) {
                    Write-Output "  Kept, the game's copy has changes the repo doesn't: $($file.Name)"
                    $kept++
                    continue
                }
            }
            New-Item -ItemType Directory -Force -Path $backupDir | Out-Null
            Copy-Item -LiteralPath $target -Destination (Join-Path $backupDir $file.Name) -Force
        } else {
            $added++
        }
        $crlf = (Get-Plain $repoText) -replace "`n", "`r`n"
        [System.IO.File]::WriteAllText($target, $crlf + "`r`n", $utf8)
        Write-Output "  Copied: $($file.Name)"
        $copied++
    }
}

Write-Output "Copied $copied file(s), $same already up to date, $kept kept because of changes in the game."
if (Test-Path -LiteralPath $backupDir) {
    Write-Output "Backups of the replaced game files: $backupDir"
}
if ($added -gt 0) {
    Write-Output "$added of them are new to the game, and only show up after reloading the save."
}
