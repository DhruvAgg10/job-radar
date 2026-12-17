# Local nightly at 23:00: refresh jobs and rebuild the PERSONAL page (private/jobs-personal.html).
# The public site is refreshed and published by GitHub Actions (.github/workflows/nightly.yml), not from here.
$ErrorActionPreference = 'Continue'
$root = 'C:\Users\hbust\OneDrive\Desktop\Claudepro\projects\job-radar'
$py = 'C:\Users\hbust\AppData\Local\Programs\Python\Python312\python.exe'
$log = Join-Path $root 'data\nightly.log'
"=== $(Get-Date -Format s)" | Out-File $log -Append -Encoding utf8
& $py (Join-Path $root 'src\fetch.py') 2>&1 | Out-File $log -Append -Encoding utf8
& $py (Join-Path $root 'src\build.py') 2>&1 | Out-File $log -Append -Encoding utf8
