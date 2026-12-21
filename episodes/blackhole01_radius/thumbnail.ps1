# Built-in image_gen prompt: Vertical 9:16 full bleed art for a refined astrophysics journal. NO lettering or symbols. A carefully balanced diptych on ONE seamless very deep midnight navy starfield. TOP: an exquisite blue planet Earth centered horizontally at 50% x and 19% y, diameter 60% of canvas width. Recognizable Asia, brilliant subtle blue atmospheric rim, delicate white clouds, sunlit from upper left, shadows on lower right. BOTTOM: a black hole centered at x 50% y 81% with black circular shadow diameter 46% of canvas width and a gorgeous thin oblique swirling warm pale gold accretion disk extending off left and right edges, gravitational lensing arching over top of the shadow, realistic intricate fine filaments, like an astrophysical simulation. ESSENTIAL the entire middle between 35% and 63% of canvas height is very dark almost blank deep navy with a few faint pinpoint stars only, reserved for future title and equations. Both subjects have strong legible silhouettes. Quiet luxury of a math textbook, scientifically inspired, cinematic detail, cool and warm contrast, no nebula, no divider, no other objects, no type, no diagram lines.
Add-Type -AssemblyName System.Drawing
$bitmap=[Drawing.Bitmap]::new(1080,1920)
$g=[Drawing.Graphics]::FromImage($bitmap)
$g.TextRenderingHint='AntiAliasGridFit'
$g.InterpolationMode='HighQualityBicubic'
$art=[Drawing.Image]::FromFile("$PSScriptRoot/cover_art.png")
$g.DrawImage($art,0,0,1080,1920)
$art.Dispose()
$fmt=[Drawing.StringFormat]::new()
$fmt.Alignment='Center'
$fmt.LineAlignment='Center'
function Label($t,$x,$y,$size,$family,$color,$style='Regular'){
 $font=[Drawing.Font]::new($family,$size,$style,[Drawing.GraphicsUnit]::Pixel)
 $pen=[Drawing.SolidBrush]::new([Drawing.ColorTranslator]::FromHtml($color))
 $g.DrawString($t,$font,$pen,[Drawing.PointF]::new($x,$y),$fmt)
}
$gold='#F2CC8C'
$ivory='#F7F4E9'
$pen=[Drawing.Pen]::new([Drawing.ColorTranslator]::FromHtml($gold),3)
Label '지구가 블랙홀이 되려면' 534 824 84 'HCR Batang' $ivory
Label 'R' 345 1033 107 'Cambria' $gold 'Italic'
Label 's' 397 1065 57 'Cambria' $gold 'Italic'
Label '=' 486 1038 80 'Cambria Math' $ivory
Label '2GM' 657 982 84 'Cambria' $ivory 'Italic'
$g.DrawLine($pen,548,1039,766,1039)
Label 'c²' 657 1094 82 'Cambria' $ivory 'Italic'
Label '슈바르츠실트 반지름' 534 1195 43 'Malgun Gothic' $gold
$g.Dispose()
$bitmap.Save("$PSScriptRoot/../../exports/blackhole01_thumbnail.png",'Png')
$small=[Drawing.Bitmap]::new($bitmap,432,768)
$small.Save("$PSScriptRoot/../../media/blackhole01/cover.jpg",'Jpeg')
