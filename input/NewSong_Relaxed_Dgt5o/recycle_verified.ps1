$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName Microsoft.VisualBasic
$taskProjectRoot = [IO.Path]::GetFullPath('C:\footage-reels\input\NewSong_Relaxed_Dgt5o')
$taskOutputRoot = [IO.Path]::GetFullPath('C:\footage-reels\output')
$taskDownloadsRoot = [IO.Path]::GetFullPath('C:\Users\shahi\Downloads')
$taskDelivery = Get-Content -LiteralPath 'C:\footage-reels\output\NewSong_Relaxed_Dgt5o\delivery_manifest.json' -Raw -Encoding UTF8 | ConvertFrom-Json
if ($taskDelivery.status -ne 'DESKTOP_AND_DRIVE_FOLDER_SHA256_VERIFIED') { throw 'Verified Desktop/Drive delivery required before cleanup' }
foreach ($taskDeliveredFile in $taskDelivery.files) {
    foreach ($taskDeliveredRoot in @($taskDelivery.desktop, $taskDelivery.drive)) {
        $taskDeliveredPath = Join-Path $taskDeliveredRoot $taskDeliveredFile.file
        if ((Get-FileHash -LiteralPath $taskDeliveredPath -Algorithm SHA256).Hash.ToLowerInvariant() -ne $taskDeliveredFile.sha256) { throw "Delivery changed: $taskDeliveredPath" }
    }
}
$taskPreserved = Get-Content -LiteralPath (Join-Path $taskProjectRoot 'library_preservation.json') -Raw -Encoding UTF8 | ConvertFrom-Json
if ($taskPreserved.status -ne 'ALL4DOWNLOADS_SHA256_PRESERVED') { throw 'Library archive verification required' }
$taskPlan = Get-Content -LiteralPath (Join-Path $taskProjectRoot 'cleanup_plan.json') -Raw -Encoding UTF8 | ConvertFrom-Json
$taskTargets = @($taskPlan.files)
Get-ChildItem -LiteralPath 'C:\footage-reels\output\NewSong_Relaxed_Dgt5o' -File -Filter 'upload_2pass*' | ForEach-Object {
    $taskTargets += [pscustomobject]@{ file=$_.FullName; bytes=$_.Length; sha256=(Get-FileHash -LiteralPath $_.FullName -Algorithm SHA256).Hash.ToLowerInvariant(); archive=$null; reason='Completed two-pass encoding statistics; verified final retained' }
}
$taskResults = @()
$taskUTF8 = New-Object Text.UTF8Encoding($false)
foreach ($taskItem in $taskTargets) {
    $taskPath = [IO.Path]::GetFullPath($taskItem.file)
    $taskInDownloads = $taskPath.StartsWith($taskDownloadsRoot + '\', [StringComparison]::OrdinalIgnoreCase)
    $taskInOutputs = $taskPath.StartsWith($taskOutputRoot + '\', [StringComparison]::OrdinalIgnoreCase)
    if (-not ($taskInDownloads -or $taskInOutputs)) { throw "Outside cleanup roots: $taskPath" }
    if (-not (Test-Path -LiteralPath $taskPath -PathType Leaf)) { continue }
    if ((Get-FileHash -LiteralPath $taskPath -Algorithm SHA256).Hash.ToLowerInvariant() -ne $taskItem.sha256) { throw "Target changed: $taskPath" }
    if ($taskItem.archive) {
        $taskArchiveHash = (Get-FileHash -LiteralPath $taskItem.archive -Algorithm SHA256).Hash.ToLowerInvariant()
        $taskExpectedArchive = $taskItem.sha256
        if ($taskItem.archive_sha256) { $taskExpectedArchive = $taskItem.archive_sha256 }
        if ($taskArchiveHash -ne $taskExpectedArchive) { throw "Archive changed: $($taskItem.archive)" }
    }
    [Microsoft.VisualBasic.FileIO.FileSystem]::DeleteFile($taskPath, [Microsoft.VisualBasic.FileIO.UIOption]::OnlyErrorDialogs, [Microsoft.VisualBasic.FileIO.RecycleOption]::SendToRecycleBin)
    if (Test-Path -LiteralPath $taskPath) { throw "Target remains: $taskPath" }
    $taskResults += [pscustomobject]@{ file=$taskPath; bytes=$taskItem.bytes; sha256=$taskItem.sha256; archive=$taskItem.archive; reason=$taskItem.reason; status='RECYCLED_ABSENCE_VERIFIED' }
    $taskReceipt = @{date='2026-12-10'; status='RECYCLED'; files=$taskResults; file_count=$taskResults.Count; logical_bytes=($taskResults | Measure-Object bytes -Sum).Sum; recycle_bin_emptied=$false; disk_space_reclaimed_claim=$false; note='Files moved to Recycle Bin. Hard-linked source copies and bin contents can still occupy storage; no permanent deletion or actual freed-space claim.'}
    [IO.File]::WriteAllText((Join-Path $taskProjectRoot 'cleanup_receipt.json'), ($taskReceipt | ConvertTo-Json -Depth 8), $taskUTF8)
}
Write-Output "Recycled $($taskResults.Count) verified files; library and final delivery retained. Recycle Bin not emptied."
