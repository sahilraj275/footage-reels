$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName Microsoft.VisualBasic
$taskRoots = @('C:\footage-reels\output\TumSeHi_Dgpj', 'C:\Users\shahi\OneDrive\Desktop\Footage Reels\TumSeHi_EveningMemories', 'H:\My Drive\Footage Reels\TumSeHi_EveningMemories')
$taskReceipt = @()
foreach ($taskRoot in $taskRoots) {
    $taskFullRoot = [System.IO.Path]::GetFullPath($taskRoot).TrimEnd('\')
    if (-not [System.IO.Directory]::Exists($taskFullRoot)) {
        $taskReceipt += [pscustomobject]@{folder=$taskFullRoot;status='FOLDER_NOT_PRESENT';mount_available=[System.IO.Directory]::Exists([System.IO.Path]::GetPathRoot($taskFullRoot))}
        continue
    }
    $taskFiles = [System.IO.Directory]::GetFiles($taskFullRoot, 'TumSeHi*.mp4', [System.IO.SearchOption]::TopDirectoryOnly)
    foreach ($taskFile in $taskFiles) {
        $taskTarget = [System.IO.Path]::GetFullPath($taskFile)
        if ([System.IO.Path]::GetDirectoryName($taskTarget) -ne $taskFullRoot) { throw 'Target escaped exact reel directory' }
        $taskBytes = ([System.IO.FileInfo]$taskTarget).Length
        [Microsoft.VisualBasic.FileIO.FileSystem]::DeleteFile($taskTarget, [Microsoft.VisualBasic.FileIO.UIOption]::OnlyErrorDialogs, [Microsoft.VisualBasic.FileIO.RecycleOption]::SendToRecycleBin)
        if ([System.IO.File]::Exists($taskTarget)) { throw ('Still exists: ' + $taskTarget) }
        $taskReceipt += [pscustomobject]@{file=$taskTarget;bytes=$taskBytes;status='RECYCLED_ABSENCE_VERIFIED'}
    }
    if ($taskFiles.Length -eq 0) { $taskReceipt += [pscustomobject]@{folder=$taskFullRoot;status='NO_MATCHING_VIDEO_COPIES'} }
}
$taskResult = [pscustomobject]@{date='2026-12-10';authorization='User: delete the render and remove from sync too';results=$taskReceipt;audio_and_sources_preserved=$true;cloud_upload_confirmation=$false}
$taskJson = $taskResult | ConvertTo-Json -Depth 6
[System.IO.File]::WriteAllText('C:\footage-reels\input\TumSeHi_Dgpj\render_removal_receipt.json', $taskJson, (New-Object System.Text.UTF8Encoding($false)))
$taskJson
