#requires -Version 7.0
[CmdletBinding()]
param(
    [Parameter(Mandatory)]
    [string] $OutputPath,

    [Parameter(Mandatory)]
    [string] $ScenePath,

    [Parameter(Mandatory)]
    [string] $NetworkPath,

    [Parameter(Mandatory)]
    [string] $ChangeName,

    [string] $OutputNode = 'not recorded',

    [string] $TopNode = 'not applicable',

    [ValidateRange(0, 32)]
    [int] $MaxActionCount = 0,

    [string] $RequestedOutcome = 'Record the requested outcome before editing.'
)

if ($PSVersionTable.PSEdition -ne 'Core' -or $PSVersionTable.PSVersion.Major -lt 7) {
    throw 'This script requires PowerShell 7 or newer (PSEdition Core).'
}

[Console]::InputEncoding = [System.Text.UTF8Encoding]::new($false)
[Console]::OutputEncoding = [System.Text.UTF8Encoding]::new($false)
$OutputEncoding = [System.Text.UTF8Encoding]::new($false)
$ErrorActionPreference = 'Stop'

$skillRoot = Split-Path -Parent $PSScriptRoot
$templatePath = Join-Path $skillRoot 'assets/templates/houdini-change-record.md'
if (-not (Test-Path -LiteralPath $templatePath -PathType Leaf)) {
    throw "Template not found: $templatePath"
}

$resolvedScene = $ScenePath
$sourceMetadata = 'not inspected'
if (Test-Path -LiteralPath $ScenePath -PathType Leaf) {
    $sceneItem = Get-Item -LiteralPath $ScenePath
    $resolvedScene = $sceneItem.FullName
    $sourceMetadata = "size=$($sceneItem.Length) bytes; modified=$($sceneItem.LastWriteTime.ToString('o'))"
}

$resolvedOutput = [System.IO.Path]::GetFullPath($OutputPath)
$outputDirectory = Split-Path -Parent $resolvedOutput
if ($outputDirectory -and -not (Test-Path -LiteralPath $outputDirectory)) {
    New-Item -ItemType Directory -Path $outputDirectory | Out-Null
}
if (Test-Path -LiteralPath $resolvedOutput) {
    throw "Output already exists; refusing to overwrite: $resolvedOutput"
}

$content = Get-Content -LiteralPath $templatePath -Raw -Encoding utf8
$replacements = [ordered]@{
    '{{CHANGE_NAME}}' = $ChangeName
    '{{DATE}}' = (Get-Date).ToString('yyyy-MM-dd')
    '{{SCENE_PATH}}' = $resolvedScene
    '{{NETWORK_PATH}}' = $NetworkPath
    '{{SOURCE_METADATA}}' = $sourceMetadata
    '{{OUTPUT_NODE}}' = $OutputNode
    '{{TOP_NODE}}' = $TopNode
    '{{MAX_ACTION_COUNT}}' = [string] $MaxActionCount
    '{{REQUESTED_OUTCOME}}' = $RequestedOutcome
}
foreach ($entry in $replacements.GetEnumerator()) {
    $content = $content.Replace($entry.Key, $entry.Value)
}

Set-Content -LiteralPath $resolvedOutput -Value $content -Encoding utf8NoBOM
Get-Item -LiteralPath $resolvedOutput | Select-Object FullName, Length, LastWriteTime
