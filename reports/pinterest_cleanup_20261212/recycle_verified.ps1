$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName Microsoft.VisualBasic
$reportDir = 'C:\footage-reels\reports\pinterest_cleanup_20261212'
$plan = Get-Content -LiteralPath (Join-Path $reportDir 'audit.json') -Raw | ConvertFrom-Json
$downloadsRoot = [IO.Path]::GetFullPath((Join-Path $env:USERPROFILE 'Downloads'))
$libraryRoot = [IO.Path]::GetFullPath('C:\footage-reels\library\pinterest')
foreach ($item in $plan.files) {
    $target = [IO.Path]::GetFullPath($item.path)
    $archive = [IO.Path]::GetFullPath($item.archive)
    if ([IO.Path]::GetDirectoryName($target) -ne $downloadsRoot) { throw 'Target outside Downloads' }
    if (-not $archive.StartsWith($libraryRoot + '\', [StringComparison]::OrdinalIgnoreCase)) { throw 'Archive outside Pinterest library' }
    foreach ($checkPath in @($target, $archive)) {
        if ((Get-FileHash -LiteralPath $checkPath -Algorithm SHA256).Hash.ToLowerInvariant() -ne $item.sha256) { throw 'SHA256 mismatch' }
        if ((Get-FileHash -LiteralPath $checkPath -Algorithm MD5).Hash.ToLowerInvariant() -ne $item.md5) { throw 'MD5 mismatch' }
    }
}
$receipts = @()
foreach ($item in $plan.files) {
    [Microsoft.VisualBasic.FileIO.FileSystem]::DeleteFile($item.path, [Microsoft.VisualBasic.FileIO.UIOption]::OnlyErrorDialogs, [Microsoft.VisualBasic.FileIO.RecycleOption]::SendToRecycleBin)
    if (Test-Path -LiteralPath $item.path) { throw 'Recycle failed' }
    $receipts += @{path=$item.path; archive=$item.archive; sha256=$item.sha256; bytes=$item.bytes; recycled=$true}
    $json = @{method='SendToRecycleBin'; bin_emptied=$false; files=$receipts} | ConvertTo-Json -Depth 6
    [IO.File]::WriteAllText((Join-Path $reportDir 'cleanup_receipt.json'), $json, [Text.UTF8Encoding]::new($false))
}
Write-Output "Recycled $($receipts.Count) verified Pinterest Downloads; archives preserved."
