param(
  [switch]$ShowHints
)

$ErrorActionPreference = "Stop"

$projectJson = Join-Path (Split-Path -Parent $PSScriptRoot) "content\project.json"
$localQwen = $null
if (Test-Path $projectJson) {
  try {
    $project = Get-Content -Raw -Encoding UTF8 $projectJson | ConvertFrom-Json
    $localQwen = $project.voice_settings.local_qwen
  } catch {
    $localQwen = $null
  }
}

$localQwenEnabled = [bool]($localQwen -and $localQwen.enabled)
$localQwenPython = if ($localQwen) { [string]$localQwen.python_executable } else { "" }
$localQwenHelper = if ($localQwen) { [string]$localQwen.helper_script } else { "" }
$localQwenModelDir = if ($localQwen) { [string]$localQwen.model_dir } else { "" }
$localQwenReady = $localQwenEnabled -and (Test-Path $localQwenPython) -and (Test-Path $localQwenModelDir)

[PSCustomObject]@{
  local_qwen = [PSCustomObject]@{
    enabled = $localQwenEnabled
    python_executable = $localQwenPython
    helper_script = $localQwenHelper
    model_dir = $localQwenModelDir
    ready = $localQwenReady
  }
  recommendation = if ($localQwenReady) {
    "Local Qwen 12Hz is ready. Auto mode will prefer local Qwen and use one-pass master-track narration for Chinese projects."
  } else {
    "Local Qwen 12Hz is not ready. This project will fall back to Edge preview audio until model_dir is fixed."
  }
} | ConvertTo-Json -Depth 4
