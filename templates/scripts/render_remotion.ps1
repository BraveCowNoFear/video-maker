param(
  [string]$Root
)

$ErrorActionPreference = "Stop"

if (-not $Root) {
  $Root = Split-Path -Parent $PSScriptRoot
}

$remotionDir = Join-Path $Root "remotion"
$propsPath = Join-Path $remotionDir "input-props.json"
if (-not (Test-Path $propsPath)) {
  throw "Missing Remotion props: $propsPath"
}

function Invoke-Native {
  param(
    [Parameter(Mandatory=$true)][string]$FilePath,
    [Parameter(ValueFromRemainingArguments=$true)][string[]]$Arguments
  )
  & $FilePath @Arguments
  if ($LASTEXITCODE -ne 0) {
    throw "Command failed with exit code ${LASTEXITCODE}: $FilePath $($Arguments -join ' ')"
  }
}

Push-Location $remotionDir
try {
  if (-not (Test-Path "node_modules")) {
    Invoke-Native "npm" "install"
  }
  $props = Get-Content $propsPath -Raw -Encoding UTF8 | ConvertFrom-Json
  $output = Join-Path $Root $props.outputName
  Invoke-Native "npx" "remotion" "render" "src/index.ts" $props.compositionId $output "--props" "input-props.json" "--codec" "h264" "--audio-codec" "aac" "--pixel-format" "yuv420p" "--overwrite"

  $frameDir = Join-Path $Root "remotion_frames"
  New-Item -ItemType Directory -Force $frameDir | Out-Null
  Get-ChildItem -Path $frameDir -Filter "*.png" -File -ErrorAction SilentlyContinue | Remove-Item -Force
  $last = [Math]::Max([int]$props.durationInFrames - 1, 0)
  $fps = 30.0
  if ($null -ne $props.fps) {
    $fps = [double]$props.fps
  }
  $script:samples = @()

  function Add-SampleFrame {
    param([object]$Sample)
    $frame = $null
    if ($null -eq $Sample) {
      return
    }
    if ($Sample -is [int] -or $Sample -is [long] -or $Sample -is [double]) {
      $frame = [double]$Sample
    } else {
      $names = @($Sample.PSObject.Properties.Name)
      if ($names -contains "frame" -and $null -ne $Sample.frame -and "$($Sample.frame)" -ne "") {
        $frame = [double]$Sample.frame
      } elseif ($names -contains "time_sec" -and $null -ne $Sample.time_sec -and "$($Sample.time_sec)" -ne "") {
        $frame = [double]$Sample.time_sec * $fps
      } elseif ($names -contains "time_ratio" -and $null -ne $Sample.time_ratio -and "$($Sample.time_ratio)" -ne "") {
        $frame = [double]$Sample.time_ratio * $last
      }
    }
    if ($null -ne $frame) {
      $script:samples += [Math]::Max(0, [Math]::Min($last, [Math]::Round($frame)))
    }
  }

  if ($null -ne $props.segments) {
    foreach ($segment in @($props.segments)) {
      if ($null -ne $segment.sampleFrames) {
        foreach ($sample in @($segment.sampleFrames)) {
          Add-SampleFrame $sample
        }
      }
    }
  }
  $planPath = Join-Path $Root "content\screenshot_plan.json"
  if (Test-Path $planPath) {
    $plan = Get-Content $planPath -Raw -Encoding UTF8 | ConvertFrom-Json
    foreach ($sample in @($plan.frame_samples)) {
      Add-SampleFrame $sample
    }
    foreach ($sample in @($plan.samples)) {
      Add-SampleFrame $sample
    }
  }
  $samples = @($script:samples | Sort-Object -Unique)
  if (-not $samples -or $samples.Count -eq 0) {
    $samples = @(0, [Math]::Floor($last / 2), $last) | Sort-Object -Unique
  }
  foreach ($frame in $samples) {
    $frameName = "frame_{0:D6}.png" -f [int]$frame
    $framePath = Join-Path $frameDir $frameName
    Invoke-Native "npx" "remotion" "still" "src/index.ts" $props.compositionId $framePath "--props" "input-props.json" "--frame" "$frame" "--image-format" "png" "--overwrite"
  }
} finally {
  Pop-Location
}
