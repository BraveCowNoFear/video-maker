param(
  [Parameter(Mandatory=$true)][string]$Root
)

$ErrorActionPreference = "Stop"
$projectRoot = (Resolve-Path -LiteralPath $Root).Path
$manifestPath = Join-Path $projectRoot "content\render_manifest.json"
if (!(Test-Path -LiteralPath $manifestPath)) {
  throw "Missing content\render_manifest.json. Run prepare_render_manifest.py first."
}

$manifest = Get-Content -LiteralPath $manifestPath -Raw -Encoding UTF8 | ConvertFrom-Json
$failures = New-Object System.Collections.Generic.List[string]

function Find-Ffmpeg {
  if ($env:VIDEO_MAKER_FFMPEG -and (Test-Path -LiteralPath $env:VIDEO_MAKER_FFMPEG)) { return $env:VIDEO_MAKER_FFMPEG }
  if ($manifest.render.ffmpeg_path -and (Test-Path -LiteralPath ([string]$manifest.render.ffmpeg_path))) { return [string]$manifest.render.ffmpeg_path }
  $default = "C:\Program Files\File Converter\ffmpeg.exe"
  if (Test-Path -LiteralPath $default) { return $default }
  $cmd = Get-Command ffmpeg -ErrorAction SilentlyContinue
  if ($cmd) { return $cmd.Source }
  return ""
}

function Resolve-ProjectPath([string]$Value) {
  if ([string]::IsNullOrWhiteSpace($Value)) { return "" }
  $expanded = $Value.Replace("{root}", $projectRoot)
  if ([System.IO.Path]::IsPathRooted($expanded)) { return $expanded }
  return (Join-Path $projectRoot $expanded)
}

function Resolve-Executable([string]$Value) {
  if ([string]::IsNullOrWhiteSpace($Value)) { return "" }
  $expanded = $Value.Replace("{root}", $projectRoot)
  if ([System.IO.Path]::IsPathRooted($expanded)) { return $expanded }
  $cmd = Get-Command $expanded -ErrorAction SilentlyContinue
  if ($cmd) { return $cmd.Source }
  return (Join-Path $projectRoot $expanded)
}

$ffmpeg = Find-Ffmpeg
$fps = if ($manifest.render.fps) { [int]$manifest.render.fps } else { 30 }
$width = if ($manifest.render.width) { [int]$manifest.render.width } else { 1920 }
$height = if ($manifest.render.height) { [int]$manifest.render.height } else { 1080 }
$fitFilter = "scale=${width}:${height}:force_original_aspect_ratio=decrease,pad=${width}:${height}:(ow-iw)/2:(oh-ih)/2,setsar=1"
$videoExts = @(".mp4", ".mov", ".mkv", ".webm", ".avi")

foreach ($clip in $manifest.clips) {
  $engine = [string]$clip.engine
  $output = Resolve-ProjectPath ([string]$clip.render_output)
  $source = Resolve-ProjectPath ([string]$clip.visual_source)

  if ($engine -in @("imagegen", "real_evidence")) {
    if (!$source -or !(Test-Path -LiteralPath $source)) {
      $failures.Add("$($clip.id): missing visual_source for $engine")
      continue
    }
    if ([string]::IsNullOrWhiteSpace($output)) {
      Write-Host "[OK] $($clip.id) uses existing visual source: $source"
      continue
    }
    if (!$ffmpeg) {
      $failures.Add("$($clip.id): ffmpeg is required to convert $engine source into a video clip")
      continue
    }
    New-Item -ItemType Directory -Force -Path ([System.IO.Path]::GetDirectoryName($output)) | Out-Null
    $duration = if ($clip.duration) { [double]$clip.duration } else { 5.0 }
    $ext = [System.IO.Path]::GetExtension($source).ToLowerInvariant()
    Write-Host "[RUN] $($clip.id) $engine static/video source -> $output"
    if ($videoExts -contains $ext) {
      & $ffmpeg -y -i $source -t $duration -vf $fitFilter -r $fps -c:v libx264 -pix_fmt yuv420p -an $output
    } else {
      & $ffmpeg -y -loop 1 -t $duration -i $source -vf $fitFilter -r $fps -c:v libx264 -pix_fmt yuv420p $output
    }
    if ($LASTEXITCODE -ne 0) {
      $failures.Add("$($clip.id): ffmpeg conversion failed with exit $LASTEXITCODE")
      continue
    }
    if (!(Test-Path -LiteralPath $output)) {
      $failures.Add("$($clip.id): render_output missing after static conversion: $output")
    }
    continue
  }

  if ($clip.render_command -eq $null -or [string]::IsNullOrWhiteSpace([string]$clip.render_command.executable)) {
    $failures.Add("$($clip.id): missing render_command.executable for $engine")
    continue
  }

  $exe = Resolve-Executable ([string]$clip.render_command.executable)
  $args = @()
  foreach ($arg in @($clip.render_command.args)) {
    $args += ([string]$arg).Replace("{root}", $projectRoot)
  }

  Write-Host "[RUN] $($clip.id) $engine -> $output"
  & $exe @args
  if ($LASTEXITCODE -ne 0) {
    $failures.Add("$($clip.id): render command failed with exit $LASTEXITCODE")
    continue
  }
  if ($output -and !(Test-Path -LiteralPath $output)) {
    $failures.Add("$($clip.id): render_output missing after command: $output")
  }
}

if ($failures.Count -gt 0) {
  $failures | ForEach-Object { Write-Host "[FAIL] $_" }
  throw "render_sidecars failed"
}

Write-Host "[OK] render_sidecars complete"
