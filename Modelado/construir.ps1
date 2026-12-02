# Builds one finance model in Blender: .\construir.ps1 banco_comercial "BANCO_COMERCIAL_38 | finanzas 20x20m"
param([string]$carpeta, [string]$nombre)
$env:MODELO_DIR = Join-Path $PSScriptRoot $carpeta
$env:MODELO_NOMBRE = $nombre
& "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" --background --python (Join-Path $env:MODELO_DIR "crear.py") 2>&1 |
    Select-String "ASSET_STATS|COMPLETE|Error|Traceback|line \d+" | ForEach-Object { "$carpeta  $($_.Line)" }
