param(
    [Parameter(Mandatory = $true)]
    [string]$Entity,

    [Parameter(Mandatory = $true)]
    [string]$Project,

    [switch]$Execute
)

$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent $PSScriptRoot
$pythonPath = Join-Path $projectRoot 'tmp/task04-env/Scripts/python.exe'

if (-not (Test-Path -LiteralPath $pythonPath)) {
    throw 'Không tìm thấy môi trường Python tmp/task04-env. Xem docs/EXPERIMENT01.md để cài lại.'
}
if ($Entity -notmatch '^[A-Za-z0-9][A-Za-z0-9_-]*$' -or $Project -notmatch '^[A-Za-z0-9][A-Za-z0-9_-]*$') {
    throw 'Entity và Project phải là tên trong link W&B, không phải toàn bộ URL.'
}

$runDirectories = @(
    'tmp/task06-extension-tracking/wandb/offline-run-20261204_155559-8xdyq1qu',
    'results/author_reference/task06-extended-budget-20261204/tracking/wandb/offline-run-20261205_192144-a9rqkvre',
    'tmp/machine-prp-tracking/wandb/offline-run-20261204_225018-qou6ftai'
)

foreach ($relativePath in $runDirectories) {
    $runPath = Join-Path $projectRoot $relativePath
    if (-not (Test-Path -LiteralPath $runPath -PathType Container)) {
        throw "Không tìm thấy W&B offline run: $runPath"
    }
    Write-Host "Run: $runPath"
}
Write-Host "Đích: https://wandb.ai/$Entity/$Project"

if (-not $Execute) {
    Write-Host 'Đang xem trước; thêm -Execute sau khi đăng nhập để đồng bộ ba run này.'
    exit 0
}

# check the requested project before sending any existing offline run.
$env:GDPC_SYNC_ENTITY = $Entity
$env:GDPC_SYNC_PROJECT = $Project
$checkProject = @'
import os
import wandb

api = wandb.Api(timeout=15)
entity = os.environ['GDPC_SYNC_ENTITY']
project = os.environ['GDPC_SYNC_PROJECT']
project_info = api.project(project, entity=entity)
if not getattr(project_info, 'id', None):
    raise ValueError('Project khong ton tai hoac khong co quyen truy cap.')
print('Đã tìm thấy project W&B:', entity + '/' + project)
'@
& $pythonPath -X utf8 -c $checkProject
if ($LASTEXITCODE -ne 0) {
    throw 'Không đọc được project. Kiểm tra đăng nhập, tên entity/project và quyền truy cập.'
}

foreach ($relativePath in $runDirectories) {
    $runPath = Join-Path $projectRoot $relativePath
    & $pythonPath -X utf8 -m wandb sync --entity $Entity --project $Project $runPath
    if ($LASTEXITCODE -ne 0) {
        throw "Đồng bộ chưa thành công: $runPath. Các run đã đồng bộ trước đó vẫn được giữ."
    }
}
