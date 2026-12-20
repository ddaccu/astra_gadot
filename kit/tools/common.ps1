# Shared by every script in tools/. Set the environment variables GODOT and BLENDER
# if the programs are not on PATH. On Windows use the *_console.exe of Godot.
$ErrorActionPreference = "Stop"
$project = Split-Path -Parent $PSScriptRoot
$godot = if ($env:GODOT) { $env:GODOT } else { "godot" }
$blender = if ($env:BLENDER) { $env:BLENDER } else { "blender" }
if (-not (Get-Command $blender -ErrorAction SilentlyContinue)) {
    $blender = Get-ChildItem "$env:ProgramFiles\Blender Foundation\*\blender.exe" -ErrorAction SilentlyContinue |
        Sort-Object FullName | Select-Object -Last 1 -ExpandProperty FullName
}
foreach ($need in @(@("Godot", "GODOT", $godot), @("Blender", "BLENDER", $blender))) {
    if (-not $need[2] -or -not (Get-Command $need[2] -ErrorAction SilentlyContinue)) {
        throw "$($need[0]) was not found. Put it on PATH or set the environment variable $($need[1])."
    }
}
[void][IO.Directory]::CreateDirectory("$project\captures")
# Captures are output. Keep the editor from importing them as game textures.
if (-not (Test-Path -LiteralPath "$project\captures\.gdignore")) {
    [void](New-Item -Path "$project\captures\.gdignore" -ItemType File)
}

function Invoke-GodotCheck {
    param([string]$Phase, [string[]]$Flags)
    $log = Join-Path $project "captures\$Phase.log"
    & $godot --path $project --log-file $log @Flags
    if ($LASTEXITCODE -ne 0) { throw "Godot $Phase failed with exit code $LASTEXITCODE" }
    # Godot can exit successfully even when a script, resource or shader failed to load.
    if (Select-String -LiteralPath $log -Pattern '(^|\s)(SCRIPT |SHADER |USER )?ERROR:|Parse Error:' -Quiet) {
        throw "Godot reported errors during $Phase. Check $log"
    }
}

function Invoke-Gate {
    param([string]$Advice, [string]$Program, [string[]]$Flags)
    & $Program @Flags
    if ($LASTEXITCODE -ne 0) { throw $Advice }
}
