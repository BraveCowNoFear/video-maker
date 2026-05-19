param(
  [Parameter(Mandatory=$true)][string]$Root,
  [string]$CompositionId = "VideoMaker"
)

$ErrorActionPreference = "Stop"
$projectRoot = (Resolve-Path -LiteralPath $Root).Path
$remotionRoot = Join-Path $projectRoot "remotion"
$outDir = Join-Path $projectRoot "out"
New-Item -ItemType Directory -Force -Path $outDir | Out-Null

if (!(Test-Path -LiteralPath (Join-Path $remotionRoot "package.json"))) {
  throw "Missing remotion/package.json. visual-architect must create episode-specific Remotion code first."
}

Push-Location $remotionRoot
try {
  if (!(Test-Path -LiteralPath "node_modules")) {
    npm install
    if ($LASTEXITCODE -ne 0) { throw "npm install failed" }
  }
  $project = Get-Content -LiteralPath (Join-Path $projectRoot "content\project.json") -Raw -Encoding UTF8 | ConvertFrom-Json
  $output = Join-Path $outDir $project.output_name
  npx remotion render $CompositionId $output --props (Join-Path $remotionRoot "input-props.json")
  if ($LASTEXITCODE -ne 0) { throw "Remotion render failed" }
  Write-Host $output
}
finally {
  Pop-Location
}
