# Ajoute la geometrie de reference du Phoenix au depot, en Git LFS.
# A lancer UNE SEULE FOIS, depuis Windows, a la racine du depot
#
# Pourquoi ce script : git-lfs n'est pas installe dans le shell distant qui a
# monte le depot. Sans lui, ces deux fichiers (21 Mo) seraient figes dans
# l'historique comme des blobs ordinaires. Git for Windows embarque git-lfs.

$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot

git lfs version
git lfs install

git add geometrie/CAO_Phoenix/reference/Phoenix_geometrie_complete.stl
git add geometrie/CAO_Phoenix/reference/Phoenix_geometrie_complete_STEP.zip

# Controle : les deux fichiers doivent apparaitre comme pointeurs LFS
git lfs ls-files

git commit -m "Geometrie de reference Phoenix en Git LFS (STL etanche 57476 triangles, STEP)"
Write-Host ""
Write-Host "Fait. Poussez ensuite avec :  git push -u origin main" -ForegroundColor Green
