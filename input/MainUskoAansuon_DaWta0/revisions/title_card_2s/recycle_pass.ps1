$ErrorActionPreference='Stop'
Add-Type -AssemblyName Microsoft.VisualBasic
$root=[IO.Path]::GetFullPath('C:\footage-reels\output\MainUskoAansuon_DaWta0\title_card_2s')
$plan=Get-Content -LiteralPath 'C:\footage-reels\input\MainUskoAansuon_DaWta0\revisions\title_card_2s\cleanup_plan.json' -Raw | ConvertFrom-Json
foreach($item in $plan.files){$target=[IO.Path]::GetFullPath($item.path);if([IO.Path]::GetDirectoryName($target) -ne $root){throw 'Outside revision output'};if((Get-FileHash -LiteralPath $target -Algorithm SHA256).Hash.ToLowerInvariant() -ne $item.sha256){throw 'Hash mismatch'};[Microsoft.VisualBasic.FileIO.FileSystem]::DeleteFile($target,[Microsoft.VisualBasic.FileIO.UIOption]::OnlyErrorDialogs,[Microsoft.VisualBasic.FileIO.RecycleOption]::SendToRecycleBin);if(Test-Path -LiteralPath $target){throw 'Recycle failed'}}
