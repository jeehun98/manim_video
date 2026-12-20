# Original zebra generated with built-in image_gen. Prompt:
# Square editorial wildlife photograph for a mathematics journal cover. One real-looking Grevy's zebra in striking close-up profile facing LEFT. A very tight graphic composition featuring an exquisite warm dark eye in the left third looking toward viewer and the zebra's sweeping ivory-on-ink-black diagonal stripes across the cheek and broad arched neck filling the right and bottom edges of the photograph. The forehead and nose bridge run diagonally down toward lower left corner, muzzle and ears deliberately out of frame. The eye is at 32% from left and 41% from top. Rich fine fur, crisp individual hairs, beautiful raking side light, near-monochrome with cool blue-black shadows and ivory highlights. Upper left negative space is solid deep midnight navy fading to pure black. Restrained high contrast fine-art photograph. Full bleed. Absolutely no words, no typography, no graphics, no border, no other objects.
$ErrorActionPreference="Stop"
Add-Type -AssemblyName System.Drawing
Push-Location $PSScriptRoot
try {
& ../../.venv/Scripts/python.exe -c "from model import field,work;field(5)[0][148].tofile(work/'cover.f32')"
if($LASTEXITCODE){throw "Simulation failed"}
$dir=(Resolve-Path ../../media/turing01).Path
Add-Type -TypeDefinition @"
using System;
public class Chart {
 public static int[] Plot(byte[] bytes){
 float[] f=new float[25600]; Buffer.BlockCopy(bytes,0,f,0,bytes.Length);
 int[] a=new int[1080*840];
 for(int j=0;j<840;j++)for(int i=0;i<1080;i++){
 double x=12+i/8.1,y=23+j/8.1;int n=(int)x+160*(int)y;
 double u=x%1,v=y%1;
 double z=((1-u)*f[n]+u*f[n+1])*(1-v)+((1-u)*f[n+160]+u*f[n+161])*v;
 double q=Math.Max(0,Math.Min(1,(z-.18)/2.18));
 double line=Math.Exp(-Math.Pow((z-.62)*62,2))*.65+Math.Exp(-Math.Pow((z-.44)*75,2))*.3;
 double m=Math.Pow(q,1.65);
 int r=(int)Math.Min(255,7+208*m+102*line),g=(int)Math.Min(255,17+210*Math.Pow(q,.76)+178*line),b=(int)Math.Min(255,30+174*Math.Pow(q,.63)+158*line);
 a[j*1080+i]=(-1<<24)+(r<<16)+(g<<8)+b;
 }
 return a;
 }
}
"@
$bitmap=[Drawing.Bitmap]::new(1080,1920)
$g=[Drawing.Graphics]::FromImage($bitmap)
$g.SmoothingMode='None'
$g.TextRenderingHint='AntiAliasGridFit'
$g.InterpolationMode='HighQualityBicubic'
$navy=[Drawing.Color]::FromArgb(7,17,30)
$g.Clear($navy)
$zebra=[Drawing.Image]::FromFile("$PSScriptRoot/zebra.png")
$g.DrawImage($zebra,0,-33,1080,1080)
$zebra.Dispose()
$panel=[Drawing.Bitmap]::new(1080,840)
$bits=$panel.LockBits([Drawing.Rectangle]::new(0,0,1080,840),'WriteOnly','Format32bppArgb')
$data=[Chart]::Plot([IO.File]::ReadAllBytes("$dir/cover.f32"))
[Runtime.InteropServices.Marshal]::Copy($data,0,$bits.Scan0,$data.Length)
$panel.UnlockBits($bits)
$g.DrawImageUnscaled($panel,0,1080)
function Shade($y,$height,$startAlpha,$endAlpha){
 $rect=[Drawing.Rectangle]::new(0,$y,1080,$height)
 $brush=[Drawing.Drawing2D.LinearGradientBrush]::new($rect,[Drawing.Color]::FromArgb($startAlpha,$navy),[Drawing.Color]::FromArgb($endAlpha,$navy),90.0)
 $brush.WrapMode="TileFlipY"
 for($row=0;$row -lt $height;$row++){
  $b=[Drawing.SolidBrush]::new([Drawing.Color]::FromArgb([int]($startAlpha+($endAlpha-$startAlpha)*$row/($height-1)),$navy));$g.FillRectangle($b,0,($y+$row),1080,1);$b.Dispose()
 }
}
Shade 484 351 0 255
$g.FillRectangle([Drawing.SolidBrush]::new($navy),0,834,1080,325)
Shade 1158 305 255 0
Shade 1680 240 0 166
$fmt=[Drawing.StringFormat]::new()
$fmt.Alignment='Center'
$fmt.LineAlignment='Center'
function Label($t,$x,$y,$size,$family,$color){
 $font=[Drawing.Font]::new($family,$size,[Drawing.FontStyle]::Regular,[Drawing.GraphicsUnit]::Pixel)
 $pen=[Drawing.SolidBrush]::new([Drawing.ColorTranslator]::FromHtml($color))
 $g.DrawString($t,$font,$pen,[Drawing.PointF]::new($x,$y),$fmt)
}
$gold='#E4C484'
$pen=[Drawing.Pen]::new([Drawing.ColorTranslator]::FromHtml($gold),2)
$g.DrawLine($pen,116,803,353,803)
$g.DrawLine($pen,717,803,954,803)
Label '튜 링   패 턴' 535 802 51 'Malgun Gothic' $gold
Label '얼룩말 문양의 수학' 535 958 108 'HCR Batang' '#F8F1DE'
$g.TranslateTransform(0,21)
Label '∂u' 228 1090 61 'Cambria Math' '#A0E2D8'
Label '∂t' 228 1166 61 'Cambria Math' '#A0E2D8'
$g.DrawLine($pen,173,1129,283,1129)
Label '=' 358 1127 65 'Cambria Math' '#F8F1DE'
Label 'u²' 475 1090 61 'Cambria Math' '#F8F1DE'
Label 'v' 475 1166 61 'Cambria Math' '#F8F1DE'
$g.DrawLine($pen,426,1129,524,1129)
Label '− u  +' 653 1127 66 'Cambria Math' '#F8F1DE'
Label '∇²u' 847 1127 67 'Cambria Math' '#A0E2D8'
$g.Dispose()
$bitmap.Save("$PSScriptRoot/../../exports/turing01_thumbnail.png",'Png')
$small=[Drawing.Bitmap]::new($bitmap,432,768)
$small.Save("$dir/covercheck.png",'Png')
} finally {Pop-Location}



