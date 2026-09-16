#requires -Version 7.0
[CmdletBinding()]
param(
    [Parameter(Mandatory)]
    [string] $ManifestPath,

    [Parameter(Mandatory)]
    [string] $SpecPath,

    [Parameter(Mandatory)]
    [string] $ReportPath,

    [Parameter(Mandatory)]
    [string] $SummaryCsvPath,

    [int] $MinimumSamples = 1000,
    [int] $BinCount = 10,
    [double] $MinimumModeRatio = 0.20,
    [double] $MinimumRangeUtilization = 0.75,
    [double] $MinimumBinOccupancy = 0.70
)

if ($PSVersionTable.PSEdition -ne 'Core' -or $PSVersionTable.PSVersion.Major -lt 7) {
    throw 'This script requires PowerShell 7 or newer (PSEdition Core).'
}

[Console]::InputEncoding = [System.Text.UTF8Encoding]::new($false)
[Console]::OutputEncoding = [System.Text.UTF8Encoding]::new($false)
$OutputEncoding = [System.Text.UTF8Encoding]::new($false)
$ErrorActionPreference = 'Stop'

function Resolve-InputFile([string] $Path, [string] $Label) {
    $resolved = [System.IO.Path]::GetFullPath($Path)
    if (-not (Test-Path -LiteralPath $resolved -PathType Leaf)) {
        throw "$Label not found: $resolved"
    }
    return $resolved
}

function Ensure-ParentDirectory([string] $Path) {
    $parent = Split-Path -Parent ([System.IO.Path]::GetFullPath($Path))
    if ($parent -and -not (Test-Path -LiteralPath $parent)) {
        New-Item -ItemType Directory -Path $parent | Out-Null
    }
}

function Get-NumericStats {
    param(
        [double[]] $Values,
        [double] $ExpectedMin,
        [double] $ExpectedMax,
        [int] $Bins
    )

    $count = $Values.Count
    $minimum = ($Values | Measure-Object -Minimum).Minimum
    $maximum = ($Values | Measure-Object -Maximum).Maximum
    $mean = ($Values | Measure-Object -Average).Average
    $variance = 0.0
    foreach ($value in $Values) {
        $variance += [Math]::Pow($value - $mean, 2.0)
    }
    $stddev = if ($count -gt 1) { [Math]::Sqrt($variance / ($count - 1)) } else { 0.0 }

    $expectedSpan = $ExpectedMax - $ExpectedMin
    $rangeUtilization = if ($expectedSpan -gt 0.0) {
        [Math]::Max(0.0, [Math]::Min(1.0, ($maximum - $minimum) / $expectedSpan))
    } else { 1.0 }

    $occupied = [System.Collections.Generic.HashSet[int]]::new()
    if ($expectedSpan -le 0.0) {
        [void] $occupied.Add(0)
    } else {
        foreach ($value in $Values) {
            $normalized = ($value - $ExpectedMin) / $expectedSpan
            $index = [Math]::Floor($normalized * $Bins)
            $index = [Math]::Max(0, [Math]::Min($Bins - 1, $index))
            [void] $occupied.Add([int] $index)
        }
    }

    return [ordered]@{
        count = $count
        min = [double] $minimum
        max = [double] $maximum
        mean = [double] $mean
        stddev = [double] $stddev
        range_utilization = [double] $rangeUtilization
        occupied_bins = $occupied.Count
        total_bins = $Bins
        bin_occupancy = [double] ($occupied.Count / [Math]::Max($Bins, 1))
    }
}

$manifest = Resolve-InputFile $ManifestPath 'Manifest CSV'
$specFile = Resolve-InputFile $SpecPath 'Randomization specification CSV'
$report = [System.IO.Path]::GetFullPath($ReportPath)
$summaryCsv = [System.IO.Path]::GetFullPath($SummaryCsvPath)
Ensure-ParentDirectory $report
Ensure-ParentDirectory $summaryCsv

$rows = @(Import-Csv -LiteralPath $manifest)
$spec = @(Import-Csv -LiteralPath $specFile)
if ($rows.Count -eq 0) {
    throw "Manifest contains no sampled work items: $manifest"
}

$columns = @($rows[0].PSObject.Properties.Name)
$missingColumns = @($spec.attribute | Where-Object { $_ -notin $columns })
if ($missingColumns.Count -gt 0) {
    throw "Manifest is missing random attributes: $($missingColumns -join ', ')"
}

$failures = [System.Collections.Generic.List[string]]::new()
$summaryRows = [System.Collections.Generic.List[object]]::new()
$parameterStats = [ordered]@{}

if ($rows.Count -lt $MinimumSamples) {
    $failures.Add("sample_count=$($rows.Count) is below minimum=$MinimumSamples")
}

foreach ($item in $spec) {
    $name = [string] $item.attribute
    $expectedMin = [double] $item.min
    $expectedMax = [double] $item.max
    $values = [double[]] @($rows | ForEach-Object { [double] $_.$name })
    $parameterBins = $BinCount
    if ([string] $item.type -eq 'int') {
        $parameterBins = [Math]::Min(
            $BinCount,
            [Math]::Max(1, [int] ($expectedMax - $expectedMin + 1))
        )
    }
    $stats = Get-NumericStats -Values $values -ExpectedMin $expectedMin -ExpectedMax $expectedMax -Bins $parameterBins
    $parameterStats[$name] = $stats

    $isSeed = $name -match 'seed'
    if (-not $isSeed -and $stats.range_utilization -lt $MinimumRangeUtilization) {
        $failures.Add("$name range utilization $([Math]::Round($stats.range_utilization, 3)) is below $MinimumRangeUtilization")
    }
    if (-not $isSeed -and $stats.bin_occupancy -lt $MinimumBinOccupancy) {
        $failures.Add("$name bin occupancy $([Math]::Round($stats.bin_occupancy, 3)) is below $MinimumBinOccupancy")
    }

    $summaryRows.Add([pscustomobject]@{
        category = 'parameter'
        name = $name
        count = $stats.count
        ratio = ''
        min = $stats.min
        max = $stats.max
        mean = $stats.mean
        stddev = $stats.stddev
        range_utilization = $stats.range_utilization
        occupied_bins = $stats.occupied_bins
        total_bins = $stats.total_bins
        pass = ($isSeed -or ($stats.range_utilization -ge $MinimumRangeUtilization -and $stats.bin_occupancy -ge $MinimumBinOccupancy))
    })
}

$modeNames = @{ 0 = 'single_peak'; 1 = 'line_multi_peak'; 2 = 'area_multi_peak' }
$modeStats = [ordered]@{}
foreach ($mode in 0..2) {
    $count = @($rows | Where-Object { [int] $_.profile_source_type -eq $mode }).Count
    $ratio = $count / $rows.Count
    $modePass = $ratio -ge $MinimumModeRatio
    if (-not $modePass) {
        $failures.Add("mode $mode ($($modeNames[$mode])) ratio $([Math]::Round($ratio, 3)) is below $MinimumModeRatio")
    }
    $modeStats[[string] $mode] = [ordered]@{
        name = $modeNames[$mode]
        count = $count
        ratio = [double] $ratio
        pass = $modePass
    }
    $summaryRows.Add([pscustomobject]@{
        category = 'mode'
        name = $modeNames[$mode]
        count = $count
        ratio = $ratio
        min = ''
        max = ''
        mean = ''
        stddev = ''
        range_utilization = ''
        occupied_bins = ''
        total_bins = ''
        pass = $modePass
    })
}

# Joint morphology coverage catches a graph that technically samples every
# parameter but misses useful combinations of source topology and pile scale.
$heightSpec = $spec | Where-Object attribute -eq 'profile_height' | Select-Object -First 1
$heightMin = [double] $heightSpec.min
$heightMax = [double] $heightSpec.max
$heightSpan = $heightMax - $heightMin
$heightEdges = @(
    $heightMin,
    ($heightMin + $heightSpan / 3.0),
    ($heightMin + 2.0 * $heightSpan / 3.0),
    $heightMax
)
$jointStats = [ordered]@{}
foreach ($mode in 0..2) {
    foreach ($band in 0..2) {
        $lo = $heightEdges[$band]
        $hi = $heightEdges[$band + 1]
        $count = @($rows | Where-Object {
            $sourceMode = [int] $_.profile_source_type
            $height = [double] $_.profile_height
            $upperMatch = if ($band -eq 2) { $height -le $hi } else { $height -lt $hi }
            $sourceMode -eq $mode -and $height -ge $lo -and $upperMatch
        }).Count
        $key = "$($modeNames[$mode])_height_band_$band"
        $jointPass = $count -gt 0
        if (-not $jointPass) {
            $failures.Add("joint morphology cell '$key' is empty")
        }
        $jointStats[$key] = [ordered]@{
            count = $count
            height_min = $lo
            height_max = $hi
            pass = $jointPass
        }
        $summaryRows.Add([pscustomobject]@{
            category = 'joint_morphology'
            name = $key
            count = $count
            ratio = $count / $rows.Count
            min = $lo
            max = $hi
            mean = ''
            stddev = ''
            range_utilization = ''
            occupied_bins = ''
            total_bins = ''
            pass = $jointPass
        })
    }
}

$seedStats = [ordered]@{}
foreach ($seedName in @('profile_random_seed', 'detail_seed_offset')) {
    $values = @($rows | ForEach-Object { [string] $_.$seedName })
    $unique = @($values | Sort-Object -Unique).Count
    $duplicateRatio = 1.0 - ($unique / $values.Count)
    $seedPass = $duplicateRatio -le 0.01
    if (-not $seedPass) {
        $failures.Add("$seedName duplicate ratio $([Math]::Round($duplicateRatio, 4)) exceeds 0.01")
    }
    $seedStats[$seedName] = [ordered]@{
        unique = $unique
        duplicate_ratio = [double] $duplicateRatio
        pass = $seedPass
    }
}

$result = [ordered]@{
    generated_at = (Get-Date).ToString('o')
    manifest = $manifest
    specification = $specFile
    sample_count = $rows.Count
    pass = ($failures.Count -eq 0)
    thresholds = [ordered]@{
        minimum_samples = $MinimumSamples
        bins = $BinCount
        minimum_mode_ratio = $MinimumModeRatio
        minimum_range_utilization = $MinimumRangeUtilization
        minimum_bin_occupancy = $MinimumBinOccupancy
    }
    mode_statistics = $modeStats
    joint_morphology = $jointStats
    seed_statistics = $seedStats
    parameter_statistics = $parameterStats
    failures = @($failures)
}

$result | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath $report -Encoding utf8NoBOM
$summaryRows | Export-Csv -LiteralPath $summaryCsv -NoTypeInformation -Encoding utf8NoBOM

if ($failures.Count -gt 0) {
    throw "Pile randomization coverage failed. See $report. Failures: $($failures -join '; ')"
}

[pscustomobject]@{
    SampleCount = $rows.Count
    Mode0 = $modeStats['0'].count
    Mode1 = $modeStats['1'].count
    Mode2 = $modeStats['2'].count
    Report = $report
    Summary = $summaryCsv
}
