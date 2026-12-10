# 毎日の自動更新: サイト再生成 -> GitHubへpush（タスクスケジューラから実行）
$ErrorActionPreference = "Stop"
$env:Path = [Environment]::GetEnvironmentVariable('Path','User') + ';' + [Environment]::GetEnvironmentVariable('Path','Machine')
Set-Location $PSScriptRoot
$log = Join-Path $PSScriptRoot "update.log"
"=== $(Get-Date -Format s) ===" | Out-File $log -Append -Encoding utf8
python build.py *>> $log
# リンク切れ・utm抜け・楽天ID抜けの点検（結果は site_link_audit_report.md。公開は止めない）
$ErrorActionPreference = "Continue"
python site_link_audit.py --fix *>> $log
$ErrorActionPreference = "Stop"
git add docs config.json
git diff --cached --quiet
if ($LASTEXITCODE -ne 0) {
    git commit -m "auto update $(Get-Date -Format yyyy-MM-dd)" *>> $log
    git push *>> $log
}
