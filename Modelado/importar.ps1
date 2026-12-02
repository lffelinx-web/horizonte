# Copies the finance models into the game: FBX to Assets/Modelos, textures to Texturas~ (identical ones shared at the root,
# differing ones in a folder named after the model).
$src = $PSScriptRoot
$dst = Join-Path (Split-Path $src) "Assets\Modelos"
$tex = "$dst\Texturas~"
$items = @(
  @{ name = 'sucursal_bancaria'; dir = 'sucursal_bancaria'; fbx = 'Sucursal_Bancaria_37.fbx' },
  @{ name = 'banco_comercial'; dir = 'banco_comercial'; fbx = 'Banco_Comercial_38.fbx' },
  @{ name = 'banco_inversion'; dir = 'banco_inversion'; fbx = 'Banco_Inversion_39.fbx' },
  @{ name = 'banco_central'; dir = 'banco_central'; fbx = 'Banco_Central_40.fbx' },
  @{ name = 'bolsa_valores'; dir = 'bolsa_valores'; fbx = 'Bolsa_Valores_41.fbx' }
)
foreach ($it in $items) {
  Copy-Item "$src\$($it.dir)\$($it.fbx)" "$dst\$($it.name).fbx" -Force
  $own = "$tex\$($it.name)"
  if (Test-Path $own) { Remove-Item -Recurse -Force $own }
  $shared = 0; $mine = 0; $new = 0
  foreach ($png in Get-ChildItem "$src\$($it.dir)\textures" -Filter *.png) {
    $root = "$tex\$($png.Name)"
    if (Test-Path $root) {
      if ((Get-FileHash $root).Hash -eq (Get-FileHash $png.FullName).Hash) { $shared++; continue }
      New-Item -ItemType Directory -Force $own | Out-Null
      Copy-Item $png.FullName "$own\$($png.Name)" -Force; $mine++
    } else { Copy-Item $png.FullName $root; $new++ }
  }
  "$($it.name): compartidas $shared, propias $mine, nuevas $new"
}
