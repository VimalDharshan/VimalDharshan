# Refresh assets/pulse-*.svg using the local GitHub CLI login, then push if it changed.
# Run by a weekly Windows scheduled task. The token never leaves this machine.

$repo = Split-Path -Parent $PSScriptRoot
$log = Join-Path $repo "scripts\refresh_local.log"
Start-Transcript -Path $log -Append | Out-Null
try {
    Set-Location $repo
    git pull --ff-only origin main
    if ($LASTEXITCODE -ne 0) { throw "git pull failed" }

    $env:GH_TOKEN = (gh auth token)
    if (-not $env:GH_TOKEN) { throw "gh is not logged in" }

    python scripts/render_pulse.py
    if ($LASTEXITCODE -ne 0) { throw "render failed" }

    git add assets/pulse-light.svg assets/pulse-dark.svg
    git diff --cached --quiet
    if ($LASTEXITCODE -ne 0) {
        git commit -m "Refresh merge heartbeat"
        git push origin main
        if ($LASTEXITCODE -ne 0) { throw "git push failed" }
        Write-Output "pushed new heartbeat"
    } else {
        Write-Output "no change"
    }
} catch {
    Write-Output "refresh failed: $_"
    exit 1
} finally {
    Remove-Item Env:GH_TOKEN -ErrorAction SilentlyContinue
    Stop-Transcript | Out-Null
}
