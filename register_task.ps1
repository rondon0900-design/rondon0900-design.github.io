# 毎日 7:00 に update.ps1 を実行するタスクを登録（GitHub設定後に1回だけ実行）
$action = New-ScheduledTaskAction -Execute "powershell.exe" -Argument "-NoProfile -ExecutionPolicy Bypass -File `"$PSScriptRoot\update.ps1`""
$trigger = New-ScheduledTaskTrigger -Daily -At 7:00
$settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -AllowStartIfOnBatteries
Register-ScheduledTask -TaskName "RakutenSiteUpdate" -Action $action -Trigger $trigger -Settings $settings -Force
