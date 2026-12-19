$ErrorActionPreference = 'Stop'
$projectDir = 'C:\footage-reels\input\TujheSochen_DgIvB'
$videoPath = 'C:\footage-reels\output\TujheSochen_DgIvB\TujheSochen_DgIvB_UPLOAD.mp4'
if (Test-Path -LiteralPath $videoPath) { throw 'Sole upload already exists; resume QA instead of duplicate rendering.' }
$renderProcess = Start-Process -FilePath python -ArgumentList @((Join-Path $projectDir 'launch_build.py')) -WorkingDirectory 'C:\footage-reels' -WindowStyle Hidden -PassThru -RedirectStandardOutput (Join-Path $projectDir 'build_stdout.log') -RedirectStandardError (Join-Path $projectDir 'build_stderr.log')
$renderProcess.PriorityClass = 'BelowNormal'
[IO.File]::WriteAllText((Join-Path $projectDir 'build_pid.txt'), [string]$renderProcess.Id, [Text.UTF8Encoding]::new($false))
Write-Output "Background build PID $($renderProcess.Id)"
