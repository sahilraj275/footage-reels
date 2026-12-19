$ErrorActionPreference = 'Stop'
$projectDir = 'C:\footage-reels\input\WoBhiApne_Reference_20261212'
$deliveryProcess = Start-Process -FilePath python -ArgumentList @((Join-Path $projectDir 'deliver_after_review.py')) -WorkingDirectory 'C:\footage-reels' -WindowStyle Hidden -PassThru -RedirectStandardOutput (Join-Path $projectDir 'delivery_stdout.log') -RedirectStandardError (Join-Path $projectDir 'delivery_stderr.log')
$deliveryProcess.PriorityClass = 'BelowNormal'
[IO.File]::WriteAllText((Join-Path $projectDir 'delivery_pid.txt'),[string]$deliveryProcess.Id,[Text.UTF8Encoding]::new($false))
Write-Output "Background delivery PID $($deliveryProcess.Id)"
