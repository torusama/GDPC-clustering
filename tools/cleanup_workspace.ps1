# Remove superseded preparation files and temporary work products inside this checkout.
$ErrorActionPreference = 'Stop'
$workspaceRoot = [IO.Path]::GetFullPath((Split-Path -Parent $PSScriptRoot))
$workspacePrefix = $workspaceRoot.TrimEnd('\') + '\'
$temporaryRoot = Join-Path $workspaceRoot 'tmp'
$receiptFolder = Join-Path $workspaceRoot 'results/colab/maintenance'
New-Item -ItemType Directory -Force -Path $receiptFolder | Out-Null
$candidates = [Collections.Generic.List[object]]::new()
$explicitFiles = @(
    'tools/english_notebooks.py',
    'tools/integrate_verified_report.py',
    'tools/notebook_language_inventory.py',
    'tools/prepare_online_notebooks.py',
    'tools/update_verified_tasks.py',
    'tools/vscode-env-bridge/update_notebooks.py'
)
foreach ($relative in $explicitFiles) {
    $target = Join-Path $workspaceRoot $relative
    if (Test-Path -LiteralPath $target) {
        $candidates.Add([pscustomobject]@{ Path = $target; Reason = 'Superseded one-time notebook/report preparation script' })
    }
}
if (Test-Path -LiteralPath $temporaryRoot) {
    foreach ($entry in Get-ChildItem -LiteralPath $temporaryRoot -Force) {
        if ($entry.Name -notin @('task06-research', 'report-build')) {
            $candidates.Add([pscustomobject]@{ Path = $entry.FullName; Reason = 'Temporary environment, fixture, installer, log or duplicate output' })
        }
    }
    $researchRoot = Join-Path $temporaryRoot 'task06-research'
    if (Test-Path -LiteralPath $researchRoot) {
        foreach ($entry in Get-ChildItem -LiteralPath $researchRoot -Force) {
            if ($entry.Name -notin @('GDPC_release.py', 'perpy-0.1.14.tar.gz')) {
                $candidates.Add([pscustomobject]@{ Path = $entry.FullName; Reason = 'Historical research scratch output with durable evidence elsewhere' })
            }
        }
    }
}
$cacheRoot = Join-Path $workspaceRoot 'notebooks/__marimo__'
if (Test-Path -LiteralPath $cacheRoot) {
    $candidates.Add([pscustomobject]@{ Path = $cacheRoot; Reason = 'Stale reactive-notebook session cache after migration to Jupyter/Colab' })
}
foreach ($folder in @('src', 'benchmarks', 'tests', 'tools', 'report')) {
    $parent = Join-Path $workspaceRoot $folder
    if (Test-Path -LiteralPath $parent) {
        foreach ($entry in Get-ChildItem -LiteralPath $parent -Directory -Recurse -Force | Where-Object { $_.Name -eq '__pycache__' -and $_.FullName -notlike '*\node_modules\*' }) {
            $candidates.Add([pscustomobject]@{ Path = $entry.FullName; Reason = 'Rebuildable Python bytecode cache' })
        }
    }
}
$pytestCache = Join-Path $workspaceRoot '.pytest_cache'
if (Test-Path -LiteralPath $pytestCache) {
    $candidates.Add([pscustomobject]@{ Path = $pytestCache; Reason = 'Rebuildable pytest cache' })
}
$records = @()
foreach ($candidate in $candidates) {
    $absolute = [IO.Path]::GetFullPath($candidate.Path)
    if (-not $absolute.StartsWith($workspacePrefix, [StringComparison]::OrdinalIgnoreCase)) {
        throw "Cleanup target is outside the workspace: $absolute"
    }
    if (-not (Test-Path -LiteralPath $absolute)) { continue }
    $item = Get-Item -LiteralPath $absolute -Force
    if ($item.Attributes -band [IO.FileAttributes]::ReparsePoint) {
        throw "Refusing to recurse through a filesystem link: $absolute"
    }
    $files = if ($item.PSIsContainer) { @(Get-ChildItem -LiteralPath $absolute -Recurse -Force -File) } else { @($item) }
    $bytes = ($files | Measure-Object -Property Length -Sum).Sum
    $records += [pscustomobject]@{
        RelativePath = $absolute.Substring($workspacePrefix.Length).Replace('\', '/')
        Reason = $candidate.Reason
        Files = $files.Count
        Bytes = [long]$bytes
    }
    Remove-Item -LiteralPath $absolute -Recurse -Force
}
$receipt = [pscustomobject]@{
    Date = '2026-12-10'
    Removed = $records
    FilesRemoved = ($records | Measure-Object -Property Files -Sum).Sum
    BytesRemoved = ($records | Measure-Object -Property Bytes -Sum).Sum
    Retained = @('All src code, tests and active notebooks', 'Original paper and measured evidence', 'Pinned author source/package required by compatibility checks', 'Git metadata and root .env', 'Installed VS Code helper and its packaging source', 'Legacy export adapters still referenced by historical import/export tests')
}
$receipt | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath (Join-Path $receiptFolder 'cleanup_20261210.json') -Encoding UTF8
$receipt | Select-Object FilesRemoved, BytesRemoved | ConvertTo-Json
