# Descarga el rendimiento real a 10 anos (DFII10) desde GitHub y lo guarda para el robot OroDolarEA.
# Motivo: el servidor de MT4 no llega a FRED, pero si a GitHub (un flujo de GitHub Actions lo actualiza cada dia).
# Destino por defecto: %APPDATA%\MetaQuotes\Terminal\Common\Files\DFII10.csv
# Uso manual:  powershell -ExecutionPolicy Bypass -File actualizar_ry.ps1
# Con tarea programada como SYSTEM hay que indicar la carpeta:  -Dest "C:\Users\Administrator\AppData\Roaming\MetaQuotes\Terminal\Common\Files"
param(
    [string]$Url  = "https://raw.githubusercontent.com/Vegeta2323/macro-scanner/main/oro/mt4/DFII10.csv",
    [string]$UrlRespaldo = "https://raw.githubusercontent.com/Vegeta2323/macro-scanner/ccr-57f62d56-wqq1bt/oro/mt4/DFII10.csv",
    [string]$Dest = (Join-Path $env:APPDATA "MetaQuotes\Terminal\Common\Files")
)
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
New-Item -ItemType Directory -Force -Path $Dest | Out-Null
$tmp = Join-Path $Dest "DFII10.tmp"
$out = Join-Path $Dest "DFII10.csv"
try {
    try { Invoke-WebRequest -Uri $Url -OutFile $tmp -UseBasicParsing -TimeoutSec 90 }
    catch { Invoke-WebRequest -Uri $UrlRespaldo -OutFile $tmp -UseBasicParsing -TimeoutSec 90 }
    $first = Get-Content $tmp -TotalCount 1
    if ((Get-Item $tmp).Length -gt 50000 -and $first -like "*DFII10*") {
        Move-Item -Force $tmp $out
        $last = Get-Content $out -Tail 1
        Write-Output ("OK " + (Get-Date) + " -> " + $out + " | ultima fila: " + $last)
    } else {
        Remove-Item $tmp -ErrorAction SilentlyContinue
        Write-Output "ERROR: el archivo descargado no es valido (demasiado pequeno o sin cabecera DFII10)"
    }
} catch {
    Remove-Item $tmp -ErrorAction SilentlyContinue
    Write-Output ("ERROR: " + $_.Exception.Message)
}
