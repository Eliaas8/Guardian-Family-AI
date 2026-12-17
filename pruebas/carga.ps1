param([string]$JMeter="jmeter.bat")
$ErrorActionPreference = "Stop"
Set-Location "$PSScriptRoot\.."
$destino="evidencias\carga-$(Get-Date -Format yyyyMMdd-HHmmss)"
New-Item -Type Directory -Path $destino -Force | Out-Null
$prop=[IO.Path]::GetTempFileName()
try {
  $clave=((Get-Content .env | Where-Object { $_ -like 'TOKEN=*' }) -split '=')[1]
  Set-Content $prop "guardian.token=$clave" -Encoding ascii
  & $JMeter -n -q $prop -t pruebas/Guardian.jmx -l "$destino\datos.jtl" -j "$destino\registro.log" -e -o "$destino\html"
  if ($LASTEXITCODE -ne 0) { throw "Revisa el registro de JMeter" }
  Start-Process "$destino\html\index.html"
} finally { Remove-Item $prop }
