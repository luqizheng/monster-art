Add-Type -AssemblyName System.Drawing
$shots = "D:\kudi-godot\doubao-harness\shots"
$gdir  = "D:\kudi-project\monster-art\assets\source\_working\world-map-pilot-v1\MAP-PILOT-04\validation\godot"

function Load-Img([string]$p) { $b = [System.Drawing.Bitmap]::FromFile($p); return $b }

# ---------- 1. 世界默认视角对比（G 与新方案 上下叠，等比缩放） ----------
$g  = Load-Img "$gdir\G-z0.3125.png"
$d  = Load-Img "$shots\D-z0.3125.png"
$W = 1280; $H = 720
$out = New-Object System.Drawing.Bitmap($W, ($H*2+12))
$gfx = [System.Drawing.Graphics]::FromImage($out)
$gfx.InterpolationMode = 'HighQualityBicubic'
$gfx.Clear([System.Drawing.Color]::FromArgb(20,20,22))
$gfx.DrawImage($g, (New-Object System.Drawing.Rectangle(0,0,$W,$H)))
$gfx.DrawImage($d, (New-Object System.Drawing.Rectangle(0,($H+12),$W,$H)))
$gfx.TextRenderingHint = 'AntiAliasGridFit'
$font = New-Object System.Drawing.Font("Consolas", 20, [System.Drawing.FontStyle]::Bold)
$brush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(255,255,255))
$bg = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(190,0,0,0))
$gfx.FillRectangle($bg, 8, 8, 470, 32); $gfx.DrawString("G  1 tile 1024  seamless   zoom 0.3125", $font, $brush, 12, 10)
$gfx.FillRectangle($bg, 8, ($H+20), 560, 32); $gfx.DrawString("DOUBAO  2048 detail + 4096x2304 base   zoom 0.3125", $font, $brush, 12, ($H+22))
$gfx.Dispose()
$out.Save("$shots\compare-world-default-G-vs-D.png", [System.Drawing.Imaging.ImageFormat]::Png); $out.Dispose()
$g.Dispose(); $d.Dispose()

# ---------- 2. 缩放阶梯对比（行 = G / D，列 = z1 / z2 / z4，均裁中心 640x360） ----------
$cols = @("z1.0000","z2.0000","z4.0000")
$cw = 640; $ch = 360
$out2 = New-Object System.Drawing.Bitmap(($cw*3+16), ($ch*2+48))
$gfx2 = [System.Drawing.Graphics]::FromImage($out2)
$gfx2.InterpolationMode = 'HighQualityBicubic'
$gfx2.Clear([System.Drawing.Color]::FromArgb(20,20,22))
$f2 = New-Object System.Drawing.Font("Consolas", 16, [System.Drawing.FontStyle]::Bold)
$b2 = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(235,235,235))
$i = 0
foreach ($c in $cols) {
  $gi = Load-Img "$gdir\G-$c.png"
  $di = Load-Img "$shots\D-$c.png"
  $srx = [int](($gi.Width - $cw)/2); $sry = [int](($gi.Height - $ch)/2)
  $gfx2.DrawImage($gi, (New-Object System.Drawing.Rectangle(($i*($cw+8)), 28, $cw, $ch)), (New-Object System.Drawing.Rectangle($srx,$sry,$cw,$ch)), 'Pixel')
  $srx2 = [int](($di.Width - $cw)/2); $sry2 = [int](($di.Height - $ch)/2)
  $gfx2.DrawImage($di, (New-Object System.Drawing.Rectangle(($i*($cw+8)), ($ch+40), $cw, $ch)), (New-Object System.Drawing.Rectangle($srx2,$sry2,$cw,$ch)), 'Pixel')
  $gfx2.DrawString($c.Replace("z","zoom "), $f2, $b2, ($i*($cw+8)+6), 4)
  $gi.Dispose(); $di.Dispose(); $i++
}
$gfx2.DrawString("G  row", $f2, $b2, 8, 30)
$gfx2.DrawString("DOUBAO  row", $f2, $b2, 8, ($ch+42))
$gfx2.Dispose()
$out2.Save("$shots\compare-zoom-ladder-G-vs-D.png", [System.Drawing.Imaging.ImageFormat]::Png); $out2.Dispose()

# ---------- 3. 缩略图（单图预览用） ----------
function Thumb([string]$src, [string]$dst, [int]$w, [int]$h) {
  $im = Load-Img $src
  $t = New-Object System.Drawing.Bitmap($w,$h)
  $tg = [System.Drawing.Graphics]::FromImage($t)
  $tg.InterpolationMode = 'HighQualityBicubic'
  $tg.DrawImage($im, 0, 0, $w, $h)
  $tg.Dispose(); $im.Dispose()
  $t.Save($dst, [System.Drawing.Imaging.ImageFormat]::Png); $t.Dispose()
}
Thumb "$shots\D-z0.3125.png" "$shots\thumb-D-world-default.png" 960 540
Thumb "$shots\D-z1.0000.png" "$shots\thumb-D-1to1.png" 960 540
Thumb "$shots\D-tile3x3-detail.png" "$shots\thumb-D-tile3x3.png" 768 768
"ok"
