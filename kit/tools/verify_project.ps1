# The whole gate. Every pass ends with this script green.
. "$PSScriptRoot\common.ps1"
$headless = @("-b", "--factory-startup", "--python-exit-code", "1", "-P", "$PSScriptRoot\audit_props.py")
Invoke-Gate "The joint auditor is blind. Repair it first." python @("$PSScriptRoot\audit_joints.py", "--self-test")
Invoke-Gate "Broken wall corners. Rebuild them as one masonry.run() path." python @("$PSScriptRoot\audit_joints.py")
Invoke-Gate "Sector seam contract failed." python @("$PSScriptRoot\verify_seams.py")
Invoke-Gate "Prop library contract failed. Rebuild with build.py -- props." python @("$PSScriptRoot\verify_library.py")
Invoke-Gate "A prop floats or crosses something. Fix its row in the sector JSON." $blender $headless
Invoke-Gate "The placement auditor is blind. Repair it first." $blender ($headless + @("--", "--self-test"))
Invoke-GodotCheck "import" @("--headless", "--import", "--quit")
Invoke-GodotCheck "boot" @("--headless", "--quit-after", "30")
# Add one line for every new test.
Invoke-GodotCheck "example" @("--headless", "--fixed-fps", "60", "--script", "res://scripts/tools/example_test.gd")
Write-Host "PASS: every gate is green."
