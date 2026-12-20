# Portraits of library props. Look at them after every prop change.
#   powershell -File tools/prop_sheet.ps1                    the whole library
#   powershell -File tools/prop_sheet.ps1 -Ids mug_red,stool selected props
param([string[]]$Ids = @())
. "$PSScriptRoot\common.ps1"
Get-ChildItem "$project\captures\props_*.png" -ErrorAction SilentlyContinue | Remove-Item
$list = @($Ids | ForEach-Object { $_ -split ',' } | Where-Object { $_ })
Invoke-GodotCheck "props" (@("--resolution", "800x880", "--rendering-method", "forward_plus",
    "--script", "res://scripts/tools/prop_sheet.gd", "--") + $list)
