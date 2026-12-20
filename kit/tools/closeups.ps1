# Look at new work from where the player stands.
#   powershell -File tools/closeups.ps1 -Shots my_shots.json
# The JSON format is at the top of scripts/tools/closeups.gd.
param([Parameter(Mandatory)][string]$Shots)
. "$PSScriptRoot\common.ps1"
$file = (Resolve-Path -LiteralPath $Shots).Path
Invoke-GodotCheck "closeups" @("--resolution", "1280x720", "--rendering-method", "forward_plus",
    "--script", "res://scripts/tools/closeups.gd", "--", $file)
