# Descarga el rendimiento real a 10 anos (FRED, serie DFII10) y lo guarda para el robot OroDolarEA.
# Destino: %APPDATA%\MetaQuotes\Terminal\Common\Files\DFII10.csv
# Uso manual:  powershell -ExecutionPolicy Bypass -File actualizar_ry.ps1
# Uso diario:  ver LEEME_MT4.md (Programador de tareas).
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
$dest = Join-Path $env:APPDATA "MetaQuotes\Terminal\Common\Files"
New-Item -ItemType Directory -Force -Path $dest | Out-Null
$url = "https://fred.stlouisfed.org/graph/fredgraph.csv?id=DFII10"
$tmp = Join-Path $dest "DFII10.tmp"
try {
    Invoke-WebRequest -Uri $url -OutFile $tmp -UseBasicParsing -TimeoutSec 90
    if ((Get-Item $tmp).Length -gt 1000) {
        Move-Item -Force $tmp (Join-Path $dest "DFII10.csv")
        Write-Output ("OK " + (Get-Date) + " -> " + (Join-Path $dest "DFII10.csv"))
    } else {
        Remove-Item $tmp -ErrorAction SilentlyContinue
        Write-Output "ERROR: archivo vacio o demasiado pequeno"
    }
} catch {
    Remove-Item $tmp -ErrorAction SilentlyContinue
    Write-Output ("ERROR: " + $_.Exception.Message)
}
