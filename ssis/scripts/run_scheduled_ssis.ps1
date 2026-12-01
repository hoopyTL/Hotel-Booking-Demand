# ==============================================================================
# run_scheduled_ssis.ps1
# Automated SSIS Incremental Runner for Windows Task Scheduler.
# - Scans data/incoming/*.csv; exits immediately (~0.1s, 0 disk cost) if empty.
# - Runs 00_Master_Orchestrator.dtsx (INCREMENTAL) via DTExec 16.0.
# - Moves processed files to data/archive/ (or data/failed/ on error).
# - Automatically re-processes SSAS Cube HotelBooking_OLAP on .\SSAS.
# ==============================================================================
param(
    [string]$ProjectRoot = "C:\Users\ADMIN\Desktop\Hotel-Booking-Demand",
    [string]$DtexecPath = "C:\Program Files\Microsoft SQL Server\160\DTS\Binn\DTExec.exe",
    [string]$SsasServer = ".\SSAS",
    [string]$OlapDatabase = "HotelBooking_OLAP",
    [switch]$SkipCubeProcess
)

$ErrorActionPreference = "Stop"

$incomingDir = Join-Path $ProjectRoot "data\incoming"
$archiveDir  = Join-Path $ProjectRoot "data\archive"
$failedDir   = Join-Path $ProjectRoot "data\failed"
$logDir      = Join-Path $ProjectRoot "ssis\logs"
$ispacPath   = Join-Path $ProjectRoot "ssis\HotelBooking_ETL\bin\Development\HotelBooking_ETL.ispac"

foreach ($d in @($incomingDir, $archiveDir, $failedDir, $logDir)) {
    if (-not (Test-Path $d)) {
        New-Item -ItemType Directory -Path $d -Force | Out-Null
    }
}

# Fast-path exit when no new CSV files exist (0 bytes logged, ~0.1s CPU)
$csvFiles = @(Get-ChildItem -Path $incomingDir -Filter "*.csv" -File | Sort-Object Name)
if ($csvFiles.Count -eq 0) {
    exit 0
}

$logFile  = Join-Path $logDir ("scheduler_" + (Get-Date -Format "yyyyMMdd") + ".log")
$lockFile = Join-Path $logDir ".etl.lock"

function Write-Log {
    param([string]$Message)
    $line = "[{0}] {1}" -f (Get-Date -Format "yyyy-MM-dd HH:mm:ss"), $Message
    [System.IO.File]::AppendAllText($logFile, $line + [Environment]::NewLine, [System.Text.UTF8Encoding]::new($false))
}

# Prevent overlapping scheduled runs
if (Test-Path $lockFile) {
    $lockAgeMin = ((Get-Date) - (Get-Item $lockFile).LastWriteTime).TotalMinutes
    if ($lockAgeMin -lt 30) {
        Write-Log "[SKIP] Another scheduled SSIS run is currently in progress (lock active)."
        exit 0
    }
    Remove-Item $lockFile -Force -ErrorAction SilentlyContinue
}

Set-Content -Path $lockFile -Value $PID -Encoding ASCII

$anySuccess = $false
try {
    if (-not (Test-Path $DtexecPath)) {
        throw "DTExec not found at: $DtexecPath"
    }
    if (-not (Test-Path $ispacPath)) {
        throw "SSIS .ispac not found at: $ispacPath"
    }

    Write-Log ("=== SCHEDULED SSIS TRIGGERED: Found {0} CSV file(s) in data\incoming ===" -f $csvFiles.Count)

    foreach ($file in $csvFiles) {
        $sw = [System.Diagnostics.Stopwatch]::StartNew()
        Write-Log ("[START] Processing incremental file: {0}" -f $file.Name)

        $outLines = & $DtexecPath /Proj $ispacPath /Pack "00_Master_Orchestrator.dtsx" `
            /SET '\Package.Variables[$Package::LoadType];INCREMENTAL' `
            /SET ("\Package.Variables[`$Package::SourceFile];" + $file.FullName) `
            /Reporting E 2>&1
        $exitCode = $LASTEXITCODE
        $sw.Stop()

        $stamp = Get-Date -Format "yyyyMMdd_HHmmss"
        if ($exitCode -eq 0) {
            $dest = Join-Path $archiveDir $file.Name
            if (Test-Path $dest) {
                $dest = Join-Path $archiveDir ("{0}_{1}{2}" -f $file.BaseName, $stamp, $file.Extension)
            }
            Move-Item -Path $file.FullName -Destination $dest -Force
            Write-Log ("[SUCCESS] {0} loaded in {1:N1}s -> archived to {2}" -f $file.Name, $sw.Elapsed.TotalSeconds, (Split-Path $dest -Leaf))
            $anySuccess = $true
        }
        else {
            $dest = Join-Path $failedDir ("{0}_{1}{2}" -f $file.BaseName, $stamp, $file.Extension)
            Move-Item -Path $file.FullName -Destination $dest -Force
            $errText = ($outLines | Where-Object { $_ -match "Description:|Error:" } | Select-Object -First 4) -join " | "
            if ([string]::IsNullOrWhiteSpace($errText)) { $errText = ($outLines | Out-String).Trim() }
            Write-Log ("[FAILED] {0} (exit={1}, {2:N1}s) -> moved to data\failed\{3} | {4}" -f $file.Name, $exitCode, $sw.Elapsed.TotalSeconds, (Split-Path $dest -Leaf), $errText)
        }
    }

    if ($anySuccess -and (-not $SkipCubeProcess)) {
        Write-Log ("[SSAS] Auto-processing OLAP Cube '{0}' on '{1}' ..." -f $OlapDatabase, $SsasServer)
        $swCube = [System.Diagnostics.Stopwatch]::StartNew()
        try {
            [void][System.Reflection.Assembly]::LoadWithPartialName("Microsoft.AnalysisServices")
            $srv = New-Object Microsoft.AnalysisServices.Server
            $srv.Connect($SsasServer)
            try {
                $db = $srv.Databases.FindByName($OlapDatabase)
                if ($null -ne $db) {
                    $db.Process([Microsoft.AnalysisServices.ProcessType]::ProcessFull)
                    $swCube.Stop()
                    Write-Log ("[SSAS OK] Database '{0}' ProcessFull completed in {1:N1}s." -f $OlapDatabase, $swCube.Elapsed.TotalSeconds)
                }
                else {
                    Write-Log ("[SSAS WARN] Database '{0}' not found on '{1}'; skipped ProcessFull." -f $OlapDatabase, $SsasServer)
                }
            }
            finally {
                $srv.Disconnect()
            }
        }
        catch {
            Write-Log ("[SSAS ERROR] Cube auto-process failed: {0}" -f $_.Exception.Message)
        }
    }
}
catch {
    Write-Log ("[FATAL] {0}" -f $_.Exception.Message)
    exit 1
}
finally {
    Remove-Item $lockFile -Force -ErrorAction SilentlyContinue
}
