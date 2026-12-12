param(
    [Parameter(Mandatory = $true)][string]$Registry,
    [Parameter(Mandatory = $true)][string]$Repository,
    [string]$Tag = "1.6.0",
    [string]$BaseImage = "python:3.13-slim",
    [string]$PipIndex = "https://pypi.org/simple"
)

$ErrorActionPreference = "Stop"

$localImage = "pdf-mosaic-tool:$Tag"
$remoteImage = "$Registry/${Repository}:$Tag"

Write-Host "Building $localImage"
docker build --build-arg "BASE_IMAGE=$BaseImage" --build-arg "PIP_INDEX_URL=$PipIndex" -t $localImage ./web
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

Write-Host "Tagging $remoteImage"
docker tag $localImage $remoteImage
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

if (-not $env:REGISTRY_USER -or -not $env:REGISTRY_TOKEN) {
    throw "Set REGISTRY_USER and REGISTRY_TOKEN in the environment before publishing."
}

$env:REGISTRY_TOKEN | docker login $Registry -u $env:REGISTRY_USER --password-stdin
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

Write-Host "Pushing $remoteImage"
docker push $remoteImage
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

Write-Host "Published $remoteImage"
