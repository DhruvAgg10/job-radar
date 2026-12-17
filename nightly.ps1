# Local nightly at 22:30: refresh jobs, rebuild both pages, push public data to GitHub.
# Workday blocks GitHub's cloud servers, so this laptop run supplies fresh Workday jobs;
# the 23:00 cloud run (.github/workflows/nightly.yml) keeps them whenever Workday refuses it.
$ErrorActionPreference = 'Continue'
$root = 'C:\Users\hbust\OneDrive\Desktop\Claudepro\projects\job-radar'
$py = 'C:\Users\hbust\AppData\Local\Programs\Python\Python312\python.exe'
$log = Join-Path $root 'data\nightly.log'
"=== $(Get-Date -Format s)" | Out-File $log -Append -Encoding utf8
git -C $root pull --rebase --autostash 2>&1 | Out-File $log -Append -Encoding utf8
& $py (Join-Path $root 'src\fetch.py') 2>&1 | Out-File $log -Append -Encoding utf8
& $py (Join-Path $root 'src\build.py') 2>&1 | Out-File $log -Append -Encoding utf8
git -C $root add data/jobs.json site/index.html 2>&1 | Out-File $log -Append -Encoding utf8
git -C $root commit -m "laptop refresh $(Get-Date -Format yyyy-MM-dd)" 2>&1 | Out-File $log -Append -Encoding utf8
git -C $root push 2>&1 | Out-File $log -Append -Encoding utf8
