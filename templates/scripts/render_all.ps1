param(
  [string]$Root
)

$ErrorActionPreference = "Stop"

if (-not $Root) {
  $Root = Split-Path -Parent $PSScriptRoot
}

$python = "C:\Users\Clr\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe"

& $python (Join-Path $Root "scripts\quick_check.py") --root $Root --phase pre-render
& $python (Join-Path $Root "scripts\generate_tts_publish.py") --root $Root --provider auto
& $python (Join-Path $Root "scripts\prepare_remotion_props.py") --root $Root
& (Join-Path $Root "scripts\render_remotion.ps1") -Root $Root
& $python (Join-Path $Root "scripts\quick_check.py") --root $Root --phase post-render
