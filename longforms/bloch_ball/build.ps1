$ErrorActionPreference="Stop"
Set-Location $PSScriptRoot
foreach($j in 1,32,63,94){
 $end=@{1=32;32=63;63=94;94=133}[$j]
 python render.py $j $end
 if($LASTEXITCODE){throw "Render failed at $j"}
}
& .\mux.ps1
