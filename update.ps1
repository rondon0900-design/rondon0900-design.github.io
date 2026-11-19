# 毎日の自動更新: サイト再生成 -> GitHubへpush（タスクスケジューラから実行）
$ErrorActionPreference = "Stop"
$env:Path = [Environment]::GetEnvironmentVariable('Path','User') + ';' + [Environment]::GetEnvironmentVariable('Path','Machine')
Set-Location $PSScriptRoot
$log = Join-Path $PSScriptRoot "update.log"
"=== $(Get-Date -Format s) ===" | Out-File $log -Append -Encoding utf8
python build.py *>> $log
git add docs config.json
git diff --cached --quiet
if ($LASTEXITCODE -ne 0) {
    git commit -m "auto update $(Get-Date -Format yyyy-MM-dd)" *>> $log
    git push *>> $log
}
