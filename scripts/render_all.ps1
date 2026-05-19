param(
  [Parameter(Mandatory=$true)][string]$Root,
  [switch]$SkipTts,
  [switch]$SkipRender,
  [switch]$SkipAbGate
)

$ErrorActionPreference = "Stop"
$python = if ($env:VIDEO_MAKER_PYTHON) { $env:VIDEO_MAKER_PYTHON } else { "python" }
$projectRoot = (Resolve-Path -LiteralPath $Root).Path

& $python (Join-Path $projectRoot "scripts\quick_check.py") --root $projectRoot --phase pre-render
if ($LASTEXITCODE -ne 0) { throw "quick_check pre-render failed" }

& $python (Join-Path $projectRoot "scripts\prepare_remotion_props.py") --root $projectRoot
if ($LASTEXITCODE -ne 0) { throw "prepare_remotion_props failed" }

if (-not $SkipTts) {
  $cmd = @((Join-Path $projectRoot "scripts\generate_tts_publish.py"), "--root", $projectRoot, "--provider", "local-qwen")
  if ($SkipAbGate) { $cmd += "--skip-ab-gate" }
  & $python @cmd
  if ($LASTEXITCODE -ne 0) { throw "generate_tts_publish failed" }
}

if (-not $SkipRender) {
  & (Join-Path $projectRoot "scripts\render_remotion.ps1") -Root $projectRoot
  if ($LASTEXITCODE -ne 0) { throw "render_remotion failed" }
}
