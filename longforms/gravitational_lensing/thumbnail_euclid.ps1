# Draw the typography and the normalized coordinate system above the Euclid cutout.
using namespace System.Drawing
using namespace System.Drawing.Drawing2D
using namespace System.Drawing.Imaging
using namespace System.Drawing.Text
$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$dest=Join-Path $PSScriptRoot '../../exports/gravitational_lensing_euclid.jpg'
$source=[Bitmap]::new((Join-Path $PSScriptRoot 'NGC6505.jpg'))
$canvas=[Bitmap]::new(3840,2160,[PixelFormat]::Format24bppRgb)
$g=[Graphics]::FromImage($canvas)
$g.ScaleTransform(2,2)
$g.SmoothingMode='AntiAlias'
$g.InterpolationMode='HighQualityBicubic'
$g.TextRenderingHint='AntiAliasGridFit'
function inkColor([string]$hex,[int]$alpha=255){
 [Color]::FromArgb($alpha,[ColorTranslator]::FromHtml('#'+$hex))
}
function drawLine($x,$y,$u,$v,$hex,$width,$opacity=255){
 $pen=[Pen]::new((inkColor $hex $opacity),$width)
 $g.DrawLine($pen,[single]$x,[single]$y,[single]$u,[single]$v)
 $pen.Dispose()
}
function drawLabel($t,$x,$y,$size,$family,$style,$hex,$opacity=255,$anchor='L'){
 $font=[Font]::new($family,[single]$size,[FontStyle]$style,[GraphicsUnit]::Pixel)
 $brush=[SolidBrush]::new((inkColor $hex $opacity))
 $fmt=[StringFormat]::GenericTypographic
 $w=$g.MeasureString($t,$font,2048,$fmt).Width
 if($anchor -eq 'C'){$x-=$w/2}
 if($anchor -eq 'R'){$x-=$w}
 $g.DrawString($t,$font,$brush,[PointF]::new($x,$y),$fmt)
 $font.Dispose();$brush.Dispose();$fmt.Dispose()
}
$navy='0E1521'; $ivory='FAF6EE'; $gold='ECCE92'; $silver='BBC9D6'
$g.Clear((inkColor $navy))
$cx=1346; $cy=527; $r=358
$scale=$r/200
$rect=[RectangleF]::new(($cx-395.87*$scale),($cy-401.59*$scale),($source.Width*$scale),($source.Height*$scale))
$g.DrawImage($source,$rect)
# The fade only crosses the margin of the photograph.
$fade=[LinearGradientBrush]::new([Point]::new(592,0),[Point]::new(1020,0),(inkColor $navy),(inkColor $navy 0))
$mix=[Blend]::new(6)
$mix.Factors=[single[]]@(0,0,.19,.77,.97,1)
$mix.Positions=[single[]]@(0,.16,.37,.7,.9,1)
$fade.Blend=$mix
$g.FillRectangle($fade,594,0,425,1080)
$fade.Dispose()
# Mark the axes in units of the model Einstein radius.
$axis='182432'
foreach($m in -2,-1,1,2){
 $x=$cx+$m*$r/2;$y=$cy+$m*$r/2
 drawLine $x 82 $x 973 $axis 1 49
 drawLine 877 $y 1823 $y $axis 1 49
}
drawLine 868 $cy 1827 $cy $axis 1.8 167
drawLine $cx 69 $cx 983 $axis 1.8 167
foreach($k in -12..12){
 if($k -eq 0){continue}
 $d=$k*$r/10;$size=if($k%5){4.5}else{10}
 drawLine ($cx+$d) ($cy-$size) ($cx+$d) ($cy+$size) $axis 1.8 170
 drawLine ($cx-$size) ($cy+$d) ($cx+$size) ($cy+$d) $axis 1.8 170
}
foreach($k in -1,1){
 drawLine 1827 $cy 1812 ($cy+$k*6) $axis 2.2 210
 drawLine $cx 69 ($cx+$k*6) 84 $axis 2.2 210
}
drawLabel 'x' 1840 498 45 'Times New Roman' Italic $ivory 237
drawLabel 'y' 1367 45 45 'Times New Roman' Italic $ivory 237
foreach($k in -1,1){
 $label=if($k -eq 1){'1'}else{'−1'}
 drawLabel $label ($cx+$r*$k+19) ($cy+13) 35 'Cambria' Regular $axis 245
 drawLabel $label ($cx-19) ($cy-$r*$k-44) 35 'Cambria' Regular $axis 245 'R'
}
$circlePen=[Pen]::new((inkColor 'FBE7B9' 225),2.7)
$circlePen.DashPattern=[single[]]@(4.1,3.6)
$g.DrawEllipse($circlePen,($cx-$r),($cy-$r),($r*2),($r*2))
$circlePen.Dispose()
$rad=-.55;$px=$cx+$r*[math]::Cos($rad);$py=$cy+$r*[math]::Sin($rad)
drawLine $cx $cy $px $py '755522' 2.6 211
foreach($point in @(@($cx,$cy),@($px,$py))){
 $x=$point[0];$y=$point[1]
 $g.FillEllipse([SolidBrush]::new((inkColor $axis)),[single]($x-8),[single]($y-8),16,16)
 $g.FillEllipse([SolidBrush]::new((inkColor 'FFE2A3')),[single]($x-5.5),[single]($y-5.5),11,11)
}
drawLabel 'z' ($px+14) ($py-55) 50 'Times New Roman' Italic 'FFF0C6'
drawLabel '0' ($cx-43) ($cy+8) 35 'Cambria' Regular $axis
# Set Korean title as print type with accented second line.
drawLine 112 226 185 226 $gold 3
drawLabel '중력렌즈의 수학' 208 194 48 '한컴 고딕' Regular $gold
drawLabel '하나의 원이' 100 311 124 '함초롬바탕' Bold $ivory
drawLabel '한 점' 100 483 124 '함초롬바탕' Bold $gold
drawLabel '이 될 때' 377 483 124 '함초롬바탕' Bold $ivory
drawLine 119 731 119 788 $silver 3.2
drawLabel 'z' 131 716 67 'Cambria' Italic $silver
drawLine 173 731 173 788 $silver 3.2
drawLabel '= 1' 191 716 67 'Cambria' Regular $silver
drawLine 323 761 427 761 $gold 2.6
drawLine 427 761 411 750 $gold 2.6
drawLine 427 761 411 772 $gold 2.6
drawLabel 'F(z)' 460 716 67 'Cambria' Italic $silver
drawLabel '= 0' 599 716 67 'Cambria' Regular $silver
drawLabel 'EUCLID    /    NGC 6505' 113 922 26 'Segoe UI' Bold $silver 220
drawLabel 'ESA/Euclid/Euclid Consortium/NASA' 113 962 23 'Segoe UI' Regular $silver 185
drawLabel 'Image processing by J.-C. Cuillandre, G. Anselmi, T. Li' 113 994 23 'Segoe UI' Regular $silver 185
$g.Dispose()
function Save-Layout($width,$height,$path){
 $out=[Bitmap]::new($width,$height,[PixelFormat]::Format24bppRgb)
 $dc=[Graphics]::FromImage($out)
 $dc.InterpolationMode='HighQualityBicubic'
 $dc.PixelOffsetMode='HighQuality'
 $dc.DrawImage($canvas,0,0,$width,$height)
 $dc.Dispose()
 $enc=[ImageCodecInfo]::GetImageEncoders() | Where-Object MimeType -eq 'image/jpeg'
 $params=[EncoderParameters]::new(1)
 $params.Param[0]=[EncoderParameter]::new([System.Drawing.Imaging.Encoder]::Quality,[long]96)
 $out.Save($path,$enc,$params)
 $params.Dispose();$out.Dispose()
}
Save-Layout 1920 1080 $dest
Save-Layout 1056 594 (Join-Path $PSScriptRoot '../../media/gravitational_lensing/cover_check.jpg')
Save-Layout 384 216 (Join-Path $PSScriptRoot '../../media/gravitational_lensing/cover_small.jpg')
$canvas.Dispose();$source.Dispose()
