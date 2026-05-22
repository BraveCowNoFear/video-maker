param(
  [Parameter(Mandatory=$true)][string]$Root
)

$ErrorActionPreference = "Stop"
$projectRoot = (Resolve-Path -LiteralPath $Root).Path
$project = Get-Content -LiteralPath (Join-Path $projectRoot "content\project.json") -Raw -Encoding UTF8 | ConvertFrom-Json
$manifest = Get-Content -LiteralPath (Join-Path $projectRoot "content\render_manifest.json") -Raw -Encoding UTF8 | ConvertFrom-Json

function Find-Ffmpeg {
  if ($env:VIDEO_MAKER_FFMPEG -and (Test-Path -LiteralPath $env:VIDEO_MAKER_FFMPEG)) { return $env:VIDEO_MAKER_FFMPEG }
  if ($project.render.ffmpeg_path -and (Test-Path -LiteralPath ([string]$project.render.ffmpeg_path))) { return [string]$project.render.ffmpeg_path }
  $default = "C:\Program Files\File Converter\ffmpeg.exe"
  if (Test-Path -LiteralPath $default) { return $default }
  $cmd = Get-Command ffmpeg -ErrorAction SilentlyContinue
  if ($cmd) { return $cmd.Source }
  throw "ffmpeg not found. Set VIDEO_MAKER_FFMPEG or content/project.json render.ffmpeg_path."
}

function Resolve-ProjectPath([string]$Value) {
  if ([string]::IsNullOrWhiteSpace($Value)) { return "" }
  $expanded = $Value.Replace("{root}", $projectRoot)
  if ([System.IO.Path]::IsPathRooted($expanded)) { return $expanded }
  return (Join-Path $projectRoot $expanded)
}

$ffmpeg = Find-Ffmpeg
$outDir = Join-Path $projectRoot "out"
New-Item -ItemType Directory -Force -Path $outDir | Out-Null
$output = Join-Path $outDir ([string]$project.output_name)
$concatList = Join-Path $outDir "concat_list.txt"
$lines = New-Object System.Collections.Generic.List[string]

foreach ($clip in $manifest.clips) {
  $path = Resolve-ProjectPath ([string]$clip.render_output)
  if ([string]::IsNullOrWhiteSpace($path)) { continue }
  if (!(Test-Path -LiteralPath $path)) { throw "Missing clip render_output: $path" }
  $safe = $path.Replace("'", "'\''")
  $lines.Add("file '$safe'")
}

if ($lines.Count -eq 0) {
  throw "No rendered video clips found in content\render_manifest.json."
}

[System.IO.File]::WriteAllLines($concatList, $lines, [System.Text.UTF8Encoding]::new($false))

$audio = Join-Path $projectRoot "audio\master.wav"
if (Test-Path -LiteralPath $audio) {
  & $ffmpeg -y -f concat -safe 0 -i $concatList -i $audio -map 0:v:0 -map 1:a:0 -c:v libx264 -pix_fmt yuv420p -c:a aac -shortest $output
} else {
  & $ffmpeg -y -f concat -safe 0 -i $concatList -c:v libx264 -pix_fmt yuv420p $output
}
if ($LASTEXITCODE -ne 0) { throw "ffmpeg assembly failed" }
Write-Host $output
