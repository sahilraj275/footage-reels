$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName Microsoft.VisualBasic
$taskProjectRoot = [IO.Path]::GetFullPath('C:\footage-reels\input\NewSong_Relaxed_Dgt5o')
$taskOutputRoot = [IO.Path]::GetFullPath('C:\footage-reels\output\NewSong_Relaxed_Dgt5o')
$taskRevisionRoot = Join-Path $taskOutputRoot 'typography_red_small_urdu_final'
$taskReceipt = Get-Content -LiteralPath (Join-Path $taskRevisionRoot 'delivery_manifest.json') -Raw -Encoding UTF8 | ConvertFrom-Json
if ($taskReceipt.status -ne 'DESKTOP_AND_DRIVE_FOLDER_SHA256_VERIFIED') { throw 'Verified delivery required before statistics cleanup' }
foreach ($taskRow in $taskReceipt.files) {
    foreach ($taskRoot in @($taskReceipt.desktop,$taskReceipt.drive)) {
        $taskPath = Join-Path $taskRoot $taskRow.file
        if ((Get-FileHash -LiteralPath $taskPath -Algorithm SHA256).Hash.ToLowerInvariant() -ne $taskRow.sha256) { throw "Delivered file changed: $taskPath" }
    }
}
$taskResults = @()
foreach ($taskFolder in @($taskRevisionRoot,(Join-Path $taskOutputRoot 'typography_wine_v2'))) {
    $taskAbsolute = [IO.Path]::GetFullPath($taskFolder)
    if (-not $taskAbsolute.StartsWith($taskOutputRoot + '\',[StringComparison]::OrdinalIgnoreCase)) { throw 'Invalid cleanup folder' }
    if (-not (Test-Path -LiteralPath $taskAbsolute)) { continue }
    Get-ChildItem -LiteralPath $taskAbsolute -File -Filter 'upload_2pass*' | ForEach-Object {
        $taskFile = [IO.Path]::GetFullPath($_.FullName)
        if (-not $taskFile.StartsWith($taskAbsolute + '\',[StringComparison]::OrdinalIgnoreCase)) { throw 'Invalid statistics target' }
        $taskHash = (Get-FileHash -LiteralPath $taskFile -Algorithm SHA256).Hash.ToLowerInvariant()
        $taskBytes = $_.Length
        [Microsoft.VisualBasic.FileIO.FileSystem]::DeleteFile($taskFile,[Microsoft.VisualBasic.FileIO.UIOption]::OnlyErrorDialogs,[Microsoft.VisualBasic.FileIO.RecycleOption]::SendToRecycleBin)
        if (Test-Path -LiteralPath $taskFile) { throw "Statistics file remains: $taskFile" }
        $taskResults += [pscustomobject]@{file=$taskFile;bytes=$taskBytes;sha256=$taskHash;status='RECYCLED_ABSENCE_VERIFIED';reason='Completed SmallUrdu or stopped rejected-wine encoding statistics; verified finals retained'}
    }
}
$taskUTF8 = New-Object Text.UTF8Encoding($false)
$taskData = @{date='2026-12-10';files=$taskResults;file_count=$taskResults.Count;recycle_bin_emptied=$false;original_and_new_final_preserved=$true}
[IO.File]::WriteAllText((Join-Path $taskProjectRoot 'small_urdu_pass_cleanup_receipt.json'),($taskData | ConvertTo-Json -Depth 7),$taskUTF8)
Write-Output "Recycled $($taskResults.Count) unused encoding-stat files; final versions retained."
