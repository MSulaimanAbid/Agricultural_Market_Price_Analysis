# CODE:33  Take a full-screen picture and save it in the evidence folder
# Usage: .\shot.ps1 step7-3_1     (then switch to the window you want within 8 seconds)
param([Parameter(Mandatory)][ValidatePattern('^step\d+-\d+_\d+$')][string]$Name, [int]$Wait = 8,
      [string]$Folder = (Join-Path $PSScriptRoot 'evidence\original_screenshots'))
Add-Type -AssemblyName System.Drawing
Add-Type -Name Screen -Namespace Shot -MemberDefinition '[DllImport("user32.dll")] public static extern bool SetProcessDPIAware(); [DllImport("user32.dll")] public static extern int GetSystemMetrics(int i);'
[void][Shot.Screen]::SetProcessDPIAware()
for ($s = $Wait; $s -gt 0; $s--) { Write-Host "Picture in $s ..."; Start-Sleep 1 }
$w = [Shot.Screen]::GetSystemMetrics(0); $h = [Shot.Screen]::GetSystemMetrics(1)
$image = New-Object System.Drawing.Bitmap $w, $h
$g = [System.Drawing.Graphics]::FromImage($image)
$g.CopyFromScreen(0, 0, 0, 0, $image.Size)
$file = Join-Path $Folder "$Name.png"
if (Test-Path -LiteralPath $file) {            # keep the old picture, do not delete it
    $old = Join-Path (Split-Path $Folder) 'replaced_screenshots'; New-Item -ItemType Directory -Force $old | Out-Null
    Move-Item -LiteralPath $file (Join-Path $old ("{0}_{1:yyyyMMdd_HHmmss}.png" -f $Name, (Get-Date)))
}
$image.Save($file, [System.Drawing.Imaging.ImageFormat]::Png); $g.Dispose(); $image.Dispose()
[console]::Beep(900, 250)
Write-Host "Saved: $file ($w x $h)" -ForegroundColor Green
