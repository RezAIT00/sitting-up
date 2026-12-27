# Export full frames or exact contact-sheet cells to JPEG for the game.
param([string]$Id, [string]$Source, [int]$Columns=1, [int]$Rows=1, [int]$Offset=0, [int]$Trim=0)
Add-Type -AssemblyName System.Drawing
$project=(Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
$inputFile=Join-Path $project $Source
$print=[Drawing.Image]::FromFile($inputFile)
$enc=[Drawing.Imaging.ImageCodecInfo]::GetImageEncoders()|Where-Object {$_.MimeType -eq 'image/jpeg'}
$quality=[Drawing.Imaging.EncoderParameters]::new(1)
$quality.Param[0]=[Drawing.Imaging.EncoderParameter]::new([Drawing.Imaging.Encoder]::Quality,[long]93)
$width=[math]::Floor($print.Width/$Columns)
$height=[math]::Floor($print.Height/$Rows)
for($i=0; $i -lt ($Columns*$Rows); $i++) {
 $num=$i+$Offset
 $suffix=if($num){'_'+$num}else{''}
 $name="$Id$suffix.jpg"
 $cell=([int][math]::Floor([math]::Min(($width-2*$Trim)/3,($height-2*$Trim)/2)))
 $w=$cell*3
 $h=$cell*2
 $x=($i%$Columns)*$width+[int](($width-$w)/2)
 $y=[math]::Floor($i/$Columns)*$height+[int](($height-$h)/2)
 $r=[Drawing.Rectangle]::new($x,$y,$w,$h)
 $bitmap=$print.Clone($r,[Drawing.Imaging.PixelFormat]::Format24bppRgb)
 $out=Join-Path $project "game/assets/paper/$name"
 $bitmap.Save($out,$enc,$quality)
 $bitmap.Dispose()
 Write-Output "$out $w x $h"
}
$print.Dispose()
$quality.Dispose()
