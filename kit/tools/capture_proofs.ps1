# Standing plates of the whole game, listed in tools/plates.json. Same viewpoints
# every time, so a regression shows when you compare two runs. Add plates for every
# finished sector: wide view, entrance, seam to the neighbour, dusk, night.
. "$PSScriptRoot\common.ps1"
$plates = "$PSScriptRoot\plates.json"
$names = (Get-Content -Raw -LiteralPath $plates | ConvertFrom-Json) | ForEach-Object { $_.name }
foreach ($name in $names) {
    Remove-Item "$project\captures\closeup_$name.png" -ErrorAction SilentlyContinue
}
& "$PSScriptRoot\closeups.ps1" -Shots $plates
foreach ($name in $names) {
    $png = Get-Item "$project\captures\closeup_$name.png" -ErrorAction SilentlyContinue
    if (-not $png -or $png.Length -eq 0) { throw "Missing plate: $name" }
}
