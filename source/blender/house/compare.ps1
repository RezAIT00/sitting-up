# Put Cycles originals side by side at 1:1. Keep all source files intact.
param([switch] $OnlyReady)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Drawing
$folder = (Resolve-Path (Join-Path $PSScriptRoot '../../review/house')).Path
function Write-HouseComparison {
    param([string]$Stem,[string]$Title,[string]$Earlier,[string]$Revised,[string]$Note)
    if ($OnlyReady -and !(Test-Path -LiteralPath (Join-Path $folder ($Revised + '.png')))) {return}
    $a = [Drawing.Image]::FromFile((Join-Path $folder ($Earlier + '.png')))
    $b = [Drawing.Image]::FromFile((Join-Path $folder ($Revised + '.png')))
    $h = [Math]::Max($a.Height,$b.Height)
    $out = [Drawing.Bitmap]::new(($a.Width+$b.Width+72),($h+160))
    $g = [Drawing.Graphics]::FromImage($out)
    $f1 = [Drawing.Font]::new('Georgia',22)
    $f2 = [Drawing.Font]::new('Segoe UI',13)
    $ink = [Drawing.SolidBrush]::new([Drawing.Color]::FromArgb(242,237,231))
    $sub = [Drawing.SolidBrush]::new([Drawing.Color]::FromArgb(208,187,153))
    try {
        $g.Clear([Drawing.Color]::FromArgb(23,23,22))
        $g.TextRenderingHint = [Drawing.Text.TextRenderingHint]::AntiAliasGridFit
        $g.DrawString($Title,$f1,$ink,24,15)
        $g.DrawString('First rendering',$f2,$sub,24,62)
        $g.DrawString('Revised rendering',$f2,$sub,($a.Width+48),62)
        $g.DrawImage($a,[Drawing.Rectangle]::new(24,[int](99+($h-$a.Height)/2),$a.Width,$a.Height),0,0,$a.Width,$a.Height,[Drawing.GraphicsUnit]::Pixel)
        $g.DrawImage($b,[Drawing.Rectangle]::new(($a.Width+48),[int](99+($h-$b.Height)/2),$b.Width,$b.Height),0,0,$b.Width,$b.Height,[Drawing.GraphicsUnit]::Pixel)
        $g.DrawString($Note,$f2,$ink,24,($h+113))
        $out.Save((Join-Path $folder ('compare_'+$Stem+'.png')),[Drawing.Imaging.ImageFormat]::Png)
    } finally {
        foreach ($i in @($g,$a,$b,$out,$f1,$f2,$ink,$sub)) { $i.Dispose() }
    }
}
Write-HouseComparison 'door' "The door to Nana's room" 'joinery_brass' 'final_brass' 'One surface across the stamped plate. Paint wear follows the lock edge and the joints between rails and stiles.'
Write-HouseComparison 'paper' 'The hall switch' 'before_paper' 'detail_paper' 'Rolled ivory plate, finger marks and a 3 mm mismatch in the wallpaper. The side light catches the raised lap.'
Write-HouseComparison 'floor' 'The path from the front door' 'before_planks' 'detail_planks' 'The oak is laid in 57 mm strips. Two nails hold a repair by the runner. Both pictures use the same raking light.'
Write-HouseComparison 'ceiling' 'Above the entrance' 'before_ceiling' 'final_ceiling' 'Matte calcimine around a small mineral ring. A single fracture reaches the repaired area.'
Write-HouseComparison 'hall' 'Entrance and stair' 'proof_entry' 'night_entry' 'At eye height from the front door. Cycles preview lights in both frames. The furnishings come from separate publications.'


Write-HouseComparison 'bath' 'Below the medicine cabinet' 'extra_bathwall' 'repaired_bathwall' 'The recess ends above the tile cap. Removing two unnecessary cuts keeps the tile faces intact below it.'
