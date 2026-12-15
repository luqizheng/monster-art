Add-Type -AssemblyName System.Drawing
$shots = "D:\kudi-godot\doubao-harness\shots"
$gdir  = "D:\kudi-project\monster-art\assets\source\_working\world-map-pilot-v1\MAP-PILOT-04\validation\godot"

function Load-Img([string]$p) { return [System.Drawing.Bitmap]::FromFile($p) }

# 三向对比：G / D(正常) / Dm(低饱和)，世界默认视角 + 1:1，各占一行两块
$W = 900; $H = 506
$labels = @(
  @{ p = "$gdir\G-z0.3125.png";        t = "G  1024 tile seamless   zoom 0.3125" },
  @{ p = "$gdir\G-z1.0000.png";        t = "G  zoom 1.0" },
  @{ p = "$shots\D-z0.3125.png";       t = "DOUBAO 2048 detail + base   zoom 0.3125" },
  @{ p = "$shots\D-z1.0000.png";       t = "DOUBAO  zoom 1.0" },
  @{ p = "$shots\muted\Dm-z0.3125.png"; t = "DOUBAO muted(-18% sat)   zoom 0.3125" },
  @{ p = "$shots\muted\Dm-z1.0000.png"; t = "DOUBAO muted  zoom 1.0" }
)
$out = New-Object System.Drawing.Bitmap(($W*2+18), ($H*3+36))
$g = [System.Drawing.Graphics]::FromImage($out)
$g.InterpolationMode = 'HighQualityBicubic'
$g.Clear([System.Drawing.Color]::FromArgb(18,18,20))
$f = New-Object System.Drawing.Font("Consolas", 15, [System.Drawing.FontStyle]::Bold)
$b = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(240,240,240))
$row = 0
foreach ($pair in @(@($labels[0],$labels[1]), @($labels[2],$labels[3]), @($labels[4],$labels[5]))) {
  $col = 0
  foreach ($it in $pair) {
    $im = Load-Img $it.p
    $g.DrawImage($im, (New-Object System.Drawing.Rectangle(($col*($W+18)), ($row*($H+12)), $W, $H)))
    $bg = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(185,0,0,0))
    $g.FillRectangle($bg, ($col*($W+18)+6), ($row*($H+12)+6), 460, 24)
    $g.DrawString($it.t, $f, $b, ($col*($W+18)+10), ($row*($H+12)+8))
    $bg.Dispose(); $im.Dispose()
    $col++
  }
  $row++
}
$g.Dispose()
$out.Save("$shots\compare-3way-world-and-1to1.png", [System.Drawing.Imaging.ImageFormat]::Png)
$out.Dispose()
"ok"
