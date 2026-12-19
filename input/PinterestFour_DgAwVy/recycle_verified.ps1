$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName Microsoft.VisualBasic
$projectRoot = 'C:\footage-reels\input\PinterestFour_DgAwVy'
$plan = Get-Content -LiteralPath "$projectRoot\cleanup_plan.json" -Raw -Encoding UTF8 | ConvertFrom-Json
$downloadsRoot = [IO.Path]::GetFullPath('C:\Users\shahi\Downloads')
$outputRoot = [IO.Path]::GetFullPath('C:\footage-reels\output\PinterestFour_DgAwVy')
$passRevisionRoot = [IO.Path]::GetFullPath('C:\footage-reels\input\PinterestFour_DgAwVy\revisions\dim_preflight')
$receipts = @()
foreach ($row in $plan.files) {
    $target = [IO.Path]::GetFullPath($row.path)
    $parent = [IO.Path]::GetDirectoryName($target)
    if ($parent -ne $downloadsRoot -and $parent -ne $outputRoot -and $parent -ne $passRevisionRoot) { throw "Out-of-scope cleanup path" }
    if ($parent -eq $passRevisionRoot -and [IO.Path]::GetFileName($target) -notin @('upload_2pass-0.log','upload_2pass-0.log.mbtree')) { throw 'Not a redundant pass-statistics file' }
    if ((Get-FileHash -LiteralPath $target -Algorithm SHA256).Hash.ToLowerInvariant() -ne $row.sha256) { throw 'Cleanup hash mismatch' }
    if ($row.archive) {
        if ((Get-FileHash -LiteralPath $row.archive -Algorithm SHA256).Hash.ToLowerInvariant() -ne $row.sha256) { throw 'Archive hash mismatch' }
    }
    [Microsoft.VisualBasic.FileIO.FileSystem]::DeleteFile($target, [Microsoft.VisualBasic.FileIO.UIOption]::OnlyErrorDialogs, [Microsoft.VisualBasic.FileIO.RecycleOption]::SendToRecycleBin)
    if (Test-Path -LiteralPath $target) { throw 'Recycle verification failed' }
    $receipts += @{path=$target; sha256=$row.sha256; status='RECYCLED'; archive=$row.archive}
}
$json = @{method='SendToRecycleBin'; bin_emptied=$false; files=$receipts} | ConvertTo-Json -Depth 6
[IO.File]::WriteAllText("$projectRoot\cleanup_receipt.json", $json, (New-Object Text.UTF8Encoding($false)))
Write-Output "Recycled $($receipts.Count) verified redundant source/pass files; library and final package preserved."
