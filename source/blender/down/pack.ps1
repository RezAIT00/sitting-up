# Re-encode generated texture sources for LIGHT's power-of-two handoff.
Add-Type -AssemblyName System.Drawing
function Write-GameTexture([string] $Label, [int] $Width, [int] $Height) {
    $src = "$PSScriptRoot/../../reference/DOWN/$Label.png"
    if (-not (Test-Path -LiteralPath $src)) {return}
    $im = [Drawing.Image]::FromFile($src)
    $b = [Drawing.Bitmap]::new($Width,$Height)
    $g = [Drawing.Graphics]::FromImage($b)
    $g.InterpolationMode = [Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
    $g.DrawImage($im,0,0,$Width,$Height)
    $g.Dispose()
    $b.Save("$PSScriptRoot/tex/$Label.jpg",[Drawing.Imaging.ImageFormat]::Jpeg)
    $b.Dispose()
    $im.Dispose()
}
Write-GameTexture relatives 2048 2048
Write-GameTexture runner 1024 4096
Write-GameTexture rose 1024 1024
foreach ($id in 'card_front','p1','p2','p3','p4','p5'){
    $src="$PSScriptRoot/../../game/assets/paper/$id.jpg"
    if ($id -eq 'card_front') {$src="$PSScriptRoot/../../game/assets/paper/card_front.png"}
    $w=1024
    $h=512
    if ($id -eq 'card_front') {$w=2048;$h=1024}
    $b=[Drawing.Bitmap]::new($w,$h)
    $g=[Drawing.Graphics]::FromImage($b)
    $g.InterpolationMode=[Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
    if(Test-Path -LiteralPath $src){
        $im=[Drawing.Image]::FromFile($src)
        $g.DrawImage($im,0,0,$w,$h)
    } else {
        $im=[Drawing.Image]::FromFile("$PSScriptRoot/../../reference/DOWN/relatives.png")
        $index=@(0,6,1,7,3,8)[[int] $id.Substring(1)]
        $size=[int] ($im.Width/3)
        $g.DrawImage($im,[Drawing.Rectangle]::new(0,0,$w,$h),[int](($index%3)*$size+10),[int]([math]::Floor($index/3)*$size+43),[int]($size-20),[int]($size*.663),[Drawing.GraphicsUnit]::Pixel)
    }
    $im.Dispose();$g.Dispose()
    $b.Save("$PSScriptRoot/tex/$id.jpg",[Drawing.Imaging.ImageFormat]::Jpeg)
    $b.Dispose()
}
Write-GameTexture blanket 1024 1024
Write-GameTexture oilcloth 1024 1024
$im = [Drawing.Image]::FromFile("$PSScriptRoot/../../reference/DOWN/landscape.jpg")
$b = [Drawing.Bitmap]::new($im,1024,512)
$b.Save("$PSScriptRoot/tex/landscape.jpg",[Drawing.Imaging.ImageFormat]::Jpeg)
$b.Dispose(); $im.Dispose()
Write-GameTexture frontmat 2048 2048
foreach($key in "alps","lily"){
    $im=[Drawing.Image]::FromFile("$PSScriptRoot/../../reference/DOWN/$key.jpg")
    $b=[Drawing.Bitmap]::new($im,1024,1024)
    $b.Save("$PSScriptRoot/tex/$key.jpg",[Drawing.Imaging.ImageFormat]::Jpeg)
    $b.Dispose();$im.Dispose()
}
