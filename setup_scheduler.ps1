$PythonExe = "C:\Users\Satyam\AppData\Local\Python\bin\python.exe"
$ProjectDir = "C:\Users\Satyam\.gemini\antigravity\scratch\facebook-page-poster"
$ScriptPath = Join-Path $ProjectDir "publish_to_facebook.py"

$MorningAction = New-ScheduledTaskAction -Execute $PythonExe -Argument "`"$ScriptPath`" --slot morning" -WorkingDirectory $ProjectDir
$MorningTrigger = New-ScheduledTaskTrigger -Daily -At "09:00AM"
Register-ScheduledTask -TaskName "FacebookPageAutoPoster_Morning" -Action $MorningAction -Trigger $MorningTrigger -Description "Daily 9:00 AM Startup & Innovation Post for AkhandBharat2.0" -Force

$EveningAction = New-ScheduledTaskAction -Execute $PythonExe -Argument "`"$ScriptPath`" --slot evening" -WorkingDirectory $ProjectDir
$EveningTrigger = New-ScheduledTaskTrigger -Daily -At "05:30PM"
Register-ScheduledTask -TaskName "FacebookPageAutoPoster_Evening" -Action $EveningAction -Trigger $EveningTrigger -Description "Daily 5:30 PM Startup & Innovation Story for AkhandBharat2.0" -Force

Write-Host "Registered FacebookPageAutoPoster_Morning (09:00 AM) and FacebookPageAutoPoster_Evening (05:30 PM)."
schtasks /query /tn "\FacebookPageAutoPoster_Morning" /fo LIST
schtasks /query /tn "\FacebookPageAutoPoster_Evening" /fo LIST
