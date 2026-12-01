# ==============================================================================
# manage_ssis_schedule.ps1
# Install / Enable / Disable / Status / RunNow / Uninstall Windows Task Scheduler
# job 'HotelBooking_SSIS_AutoETL' for automated SSIS execution.
# ==============================================================================
param(
    [Parameter(Mandatory = $true)]
    [ValidateSet("Install", "Enable", "Disable", "Status", "RunNow", "Uninstall")]
    [string]$Action,

    [ValidateSet("Demo", "Daily")]
    [string]$ScheduleType = "Demo",

    [int]$IntervalMinutes = 1,
    [string]$DailyTime = "02:00",
    [string]$TaskName = "HotelBooking_SSIS_AutoETL",
    [string]$ProjectRoot = "C:\Users\ADMIN\Desktop\Hotel-Booking-Demand"
)

$ErrorActionPreference = "Stop"
$runnerScript = Join-Path $ProjectRoot "ssis\scripts\run_scheduled_ssis.ps1"

function Show-TaskStatus {
    $t = Get-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue
    if ($null -eq $t) {
        Write-Host "[INFO] Scheduled Task '$TaskName' is NOT installed."
        return
    }
    $info = Get-ScheduledTaskInfo -TaskName $TaskName
    Write-Host "=========================================="
    Write-Host "Task Name      : $($t.TaskName)"
    Write-Host "State          : $($t.State)"
    Write-Host "Last Run Time  : $($info.LastRunTime)"
    Write-Host "Last Result    : $($info.LastTaskResult) (0 = Success)"
    Write-Host "Next Run Time  : $($info.NextRunTime)"
    Write-Host "Description    : $($t.Description)"
    Write-Host "=========================================="
}

switch ($Action) {
    "Install" {
        if (-not (Test-Path $runnerScript)) {
            throw "Runner script not found: $runnerScript"
        }

        # Remove existing task if reinstalling
        $existing = Get-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue
        if ($null -ne $existing) {
            Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false
        }

        $argString = "-NoProfile -WindowStyle Hidden -ExecutionPolicy Bypass -File `"$runnerScript`""
        $taskAction = New-ScheduledTaskAction -Execute "powershell.exe" -Argument $argString -WorkingDirectory $ProjectRoot

        if ($ScheduleType -eq "Demo") {
            $trigger = New-ScheduledTaskTrigger -Once -At (Get-Date).AddMinutes(1) `
                -RepetitionInterval (New-TimeSpan -Minutes $IntervalMinutes) `
                -RepetitionDuration (New-TimeSpan -Days 365)
            $desc = "Hotel Booking BI: Tu dong chay SSIS Incremental moi $IntervalMinutes phut khi co file CSV moi trong data\incoming va ProcessFull SSAS Cube."
        }
        else {
            $trigger = New-ScheduledTaskTrigger -Daily -At $DailyTime
            $desc = "Hotel Booking BI: Tu dong chay SSIS Incremental hang ngay luc $DailyTime khi co file CSV moi trong data\incoming va ProcessFull SSAS Cube."
        }

        $settings = New-ScheduledTaskSettingsSet `
            -AllowStartIfOnBatteries `
            -DontStopIfGoingOnBatteries `
            -StartWhenAvailable `
            -MultipleInstances IgnoreNew `
            -ExecutionTimeLimit (New-TimeSpan -Minutes 30)

        $principal = New-ScheduledTaskPrincipal -UserId "$env:USERDOMAIN\$env:USERNAME" -LogonType Interactive -RunLevel Limited

        Register-ScheduledTask -TaskName $TaskName -Action $taskAction -Trigger $trigger -Settings $settings -Principal $principal -Description $desc | Out-Null
        Write-Host "[OK] Installed Windows Scheduled Task '$TaskName' ($ScheduleType mode)."
        Show-TaskStatus
    }
    "Enable" {
        Enable-ScheduledTask -TaskName $TaskName | Out-Null
        Write-Host "[OK] Enabled Scheduled Task '$TaskName'."
        Show-TaskStatus
    }
    "Disable" {
        Disable-ScheduledTask -TaskName $TaskName | Out-Null
        Write-Host "[OK] Disabled Scheduled Task '$TaskName'."
        Show-TaskStatus
    }
    "RunNow" {
        Start-ScheduledTask -TaskName $TaskName
        Write-Host "[OK] Triggered Scheduled Task '$TaskName' immediately."
    }
    "Status" {
        Show-TaskStatus
    }
    "Uninstall" {
        $existing = Get-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue
        if ($null -ne $existing) {
            Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false
            Write-Host "[OK] Uninstalled Scheduled Task '$TaskName'."
        }
        else {
            Write-Host "[INFO] Scheduled Task '$TaskName' is already absent."
        }
    }
}
