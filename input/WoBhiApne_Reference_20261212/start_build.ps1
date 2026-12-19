$ErrorActionPreference = 'Stop'
$projectDir = 'C:\footage-reels\input\WoBhiApne_Reference_20261212'
if (Test-Path -LiteralPath 'C:\footage-reels\output\WoBhiApne_Reference_20261212\WoBhiApne_Reference_20261212_UPLOAD.mp4') { throw 'Existing upload retained; do not rerender.' }
$buildProcess = Start-Process -FilePath python -ArgumentList @((Join-Path $projectDir 'launch_build.py')) -WorkingDirectory 'C:\footage-reels' -WindowStyle Hidden -PassThru -RedirectStandardOutput (Join-Path $projectDir 'build_stdout.log') -RedirectStandardError (Join-Path $projectDir 'build_stderr.log')
$buildProcess.PriorityClass = 'BelowNormal'
[IO.File]::WriteAllText((Join-Path $projectDir 'build_pid.txt'),[string]$buildProcess.Id,[Text.UTF8Encoding]::new($false))
Write-Output "Background build PID $($buildProcess.Id)"
