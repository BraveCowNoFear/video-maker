param(
  [Parameter(Mandatory=$true)][string]$Root,
  [switch]$SkipTts,
  [switch]$SkipRender,
  [switch]$SkipAbGate
)

$ErrorActionPreference = "Stop"
$projectRoot = (Resolve-Path -LiteralPath $Root).Path

function Find-Python {
  if ($env:VIDEO_MAKER_PYTHON -and (Test-Path -LiteralPath $env:VIDEO_MAKER_PYTHON)) { return $env:VIDEO_MAKER_PYTHON }
  $bundled = "C:\Users\Clr\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe"
  if (Test-Path -LiteralPath $bundled) { return $bundled }
  $cmd = Get-Command python -ErrorAction SilentlyContinue
  if ($cmd) { return $cmd.Source }
  throw "python not found. Set VIDEO_MAKER_PYTHON."
}

function Invoke-CheckedPython([string]$Label, [object[]]$CommandArgs) {
  & $python @CommandArgs
  if ($LASTEXITCODE -ne 0) { throw "$Label failed with exit $LASTEXITCODE" }
}

$python = Find-Python

Invoke-CheckedPython "quick_check pre-render" @((Join-Path $projectRoot "scripts\quick_check.py"), "--root", $projectRoot, "--phase", "pre-render")
Invoke-CheckedPython "prepare_render_manifest" @((Join-Path $projectRoot "scripts\prepare_render_manifest.py"), "--root", $projectRoot)

if (-not $SkipTts) {
  $auditionPath = Join-Path $projectRoot "voice_jobs\tts_audition.json"
  if (-not $SkipAbGate) {
    if (!(Test-Path -LiteralPath $auditionPath)) {
      Invoke-CheckedPython "generate_tts_commercial audition" @((Join-Path $projectRoot "scripts\generate_tts_commercial.py"), "--root", $projectRoot, "--provider", "minimax", "--mode", "audition")
      throw "TTS A/B samples created. Listen to voice_jobs\ab_samples, then set tts_audition.json status=passed and selected_voice_id before rerunning render_all.ps1."
    }
    $audition = Get-Content -LiteralPath $auditionPath -Raw -Encoding UTF8 | ConvertFrom-Json
    if ([string]$audition.status -ne "passed" -or [string]::IsNullOrWhiteSpace([string]$audition.selected_voice_id)) {
      throw "voice_jobs\tts_audition.json must have status=passed and selected_voice_id before master TTS."
    }
  }
  $cmd = @((Join-Path $projectRoot "scripts\generate_tts_commercial.py"), "--root", $projectRoot, "--provider", "minimax", "--mode", "master")
  if ($SkipAbGate) { $cmd += "--skip-ab-gate" }
  Invoke-CheckedPython "generate_tts_commercial master" $cmd
}

if (-not $SkipRender) {
  & (Join-Path $projectRoot "scripts\render_sidecars.ps1") -Root $projectRoot
  if ($LASTEXITCODE -ne 0) { throw "render_sidecars failed with exit $LASTEXITCODE" }
  & (Join-Path $projectRoot "scripts\assemble_ffmpeg.ps1") -Root $projectRoot
  if ($LASTEXITCODE -ne 0) { throw "assemble_ffmpeg failed with exit $LASTEXITCODE" }
}
