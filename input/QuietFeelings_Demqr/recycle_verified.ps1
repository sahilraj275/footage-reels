$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName Microsoft.VisualBasic
function Get-ScopedSha256([string]$Path) {
    $stream = [IO.File]::OpenRead($Path)
    $hasher = [Security.Cryptography.SHA256]::Create()
    try { return ([BitConverter]::ToString($hasher.ComputeHash($stream))).Replace('-', '').ToLowerInvariant() }
    finally { $stream.Dispose(); $hasher.Dispose() }
}
$projectRoot = 'C:\footage-reels\input\QuietFeelings_Demqr'
$plan = Get-Content -LiteralPath "$projectRoot\cleanup_plan.json" -Raw -Encoding UTF8 | ConvertFrom-Json
$downloadsRoot = [IO.Path]::GetFullPath('C:\Users\shahi\Downloads')
$outputRoot = [IO.Path]::GetFullPath('C:\footage-reels\output\QuietFeelings_Demqr')
$passRevisionRoot = [IO.Path]::GetFullPath('C:\footage-reels\input\QuietFeelings_Demqr\revisions\dim_preflight')
$receipts = @()
foreach ($row in $plan.files) {
    $target = [IO.Path]::GetFullPath($row.path)
    $parent = [IO.Path]::GetDirectoryName($target)
    if ($parent -ne $downloadsRoot -and $parent -ne $outputRoot -and $parent -ne $passRevisionRoot) { throw "Out-of-scope cleanup path" }
    if ($parent -eq $passRevisionRoot -and [IO.Path]::GetFileName($target) -notin @('upload_2pass-0.log','upload_2pass-0.log.mbtree')) { throw 'Not a redundant pass-statistics file' }
    if ((Get-ScopedSha256 $target) -ne $row.sha256) { throw 'Cleanup hash mismatch' }
    if ($row.archive) {
        if ((Get-ScopedSha256 $row.archive) -ne $row.sha256) { throw 'Archive hash mismatch' }
    }
    [Microsoft.VisualBasic.FileIO.FileSystem]::DeleteFile($target, [Microsoft.VisualBasic.FileIO.UIOption]::OnlyErrorDialogs, [Microsoft.VisualBasic.FileIO.RecycleOption]::SendToRecycleBin)
    if (Test-Path -LiteralPath $target) { throw 'Recycle verification failed' }
    $receipts += @{path=$target; sha256=$row.sha256; status='RECYCLED'; archive=$row.archive}
}
$json = @{method='SendToRecycleBin'; bin_emptied=$false; files=$receipts} | ConvertTo-Json -Depth 6
[IO.File]::WriteAllText("$projectRoot\cleanup_receipt.json", $json, (New-Object Text.UTF8Encoding($false)))
Write-Output "Recycled $($receipts.Count) verified redundant source/pass files; library and final package preserved."
