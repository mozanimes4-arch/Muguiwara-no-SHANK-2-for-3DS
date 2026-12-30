# Instala o que falta para montar o jogo. PRECISA DE INTERNET. Pergunta antes de cada instalacao (-Sim responde sim a tudo).
# Installs what is missing. NEEDS THE INTERNET. Asks before each step (-Sim answers yes to all).
param([switch]$Sim, [string]$DevkitPro)
$ErrorActionPreference = 'Stop'; $falhou = $false; $B = "$PSScriptRoot\baixados"; $ProgressPreference = 'SilentlyContinue'; [Net.ServicePointManager]::SecurityProtocol = 'Tls12'
function Pergunta($t) { if ($Sim) { Write-Host "$t sim"; return $true }; (Read-Host "$t [S/N]") -match '^[sSyY]' }
function Tem($c) { [bool](Get-Command $c -ErrorAction SilentlyContinue) }
function Tem-Rede($u) { for ($i = 0; $i -lt 2; $i++) { try { Invoke-WebRequest $u -Method Head -UseBasicParsing -TimeoutSec 15 | Out-Null; return $true } catch { if ($_.Exception.Response) { return $true } } }; $false }
Write-Host 'A conferir a ligacao a internet / checking the internet connection...'
$sem = @('https://github.com', 'https://pypi.org' | Where-Object { -not (Tem-Rede $_) })
if ($sem.Count) { Write-Host "ERRO: sem ligacao a internet ($($sem -join ', ') nao responde). Esta fase baixa as ferramentas e nao funciona sem rede. Ligue o PC a internet e corra este script outra vez.`nERROR: no internet connection. This step downloads the tools and cannot run offline. Connect and run it again."; exit 1 }
function Corre-Python { & python @args 2>$null; $LASTEXITCODE -eq 0 }
function Instala($nome, $id) { if (-not (Tem winget)) { Write-Host "Falta $nome. Instale a mao."; return }; if (Pergunta "Falta $nome. Instalar com o winget?") { winget install --id $id -e --source winget } }
function Baixa($url, $soma) {   # so aceita o arquivo se a soma de controlo for a esperada
  New-Item -ItemType Directory -Force $B | Out-Null; $f = "$B\" + ($url -split '/')[-1]
  if (-not (Test-Path $f) -or (Get-FileHash $f).Hash -ne $soma) { Write-Host "a baixar $url"; Invoke-WebRequest $url -OutFile $f -UseBasicParsing }
  if ((Get-FileHash $f).Hash -ne $soma) { Write-Host "ERRO: $f veio diferente do esperado. Nao vou usar. / Checksum mismatch, file refused."; exit 1 }; $f }
$py = $false; try { $py = [bool](Corre-Python -c 'import sys; sys.exit(sys.version_info < (3, 9))') } catch {}
if (-not $py) { Instala 'Python 3.12' 'Python.Python.3.12' }
if (-not (Tem node)) { Instala 'Node.js' 'OpenJS.NodeJS.LTS' }
if (-not (Tem ffmpeg)) { Instala 'FFmpeg' 'Gyan.FFmpeg' }
$env:Path = [Environment]::GetEnvironmentVariable('Path', 'Machine') + ';' + [Environment]::GetEnvironmentVariable('Path', 'User')
try { $lib = [bool](Corre-Python -c 'import numpy, PIL') } catch { $lib = $false }
if (-not $lib -and (Pergunta 'Faltam bibliotecas do Python (numpy, pillow). Instalar com o pip?')) { python -m pip install -r "$PSScriptRoot\requisitos.txt" }
try { $lib = [bool](Corre-Python -c 'import numpy, PIL') } catch { $lib = $false }
if (-not $lib) { Write-Host 'Falta: bibliotecas do Python (numpy, pillow)'; $falhou = $true }

# compilador do 3DS: devkitPro
function Acha-Dkp { foreach ($p in @($DevkitPro, $env:SHANK_DEVKITPRO, $env:DEVKITPRO) + ('CDEFG'.ToCharArray() | ForEach-Object { "${_}:\devkitPro" })) { if ($p -and (Test-Path "$p\msys2\usr\bin\pacman.exe")) { return $p } } }
$d = Acha-Dkp
if (-not $d -and (Pergunta 'Falta o devkitPro (compilador do 3DS, ocupa cerca de 2 GB). Baixar o instalador oficial e abri-lo?')) {
  $f = Baixa 'https://github.com/devkitPro/installer/releases/download/v3.0.3/devkitProUpdater-3.0.3.exe' '038a99dc84f1ca0b52e9e0e074a94a3b0672e6d7bf0988563f0ab0812dcbb38d'
  Write-Host 'No instalador, deixe a pasta C:\devkitPro e marque "3DS Development". Espero ate ele fechar.'; Start-Process $f -Wait; $d = Acha-Dkp
}
if ($d) {
  $falta = @(); foreach ($x in @(@('devkitARM\bin\arm-none-eabi-gcc.exe', '3ds-dev'), @('tools\bin\tex3ds.exe', '3ds-dev'), @('portlibs\3ds\lib\libz.a', '3ds-zlib'), @('portlibs\3ds\lib\libjpeg.a', '3ds-libjpeg-turbo'))) { if (-not (Test-Path "$d\$($x[0])")) { $falta += $x[1] } }; $falta = @($falta | Select-Object -Unique)
  if ($falta.Count -and (Pergunta "Faltam pacotes do devkitPro: $($falta -join ', '). Instalar?")) { $p = $ErrorActionPreference; $ErrorActionPreference = 'Continue'; & "$d\msys2\usr\bin\bash.exe" -lc "pacman -Sy --needed --noconfirm $($falta -join ' ')"; $ErrorActionPreference = $p }
  foreach ($x in 'devkitARM\bin\arm-none-eabi-gcc.exe', 'tools\bin\tex3ds.exe', 'portlibs\3ds\lib\libz.a', 'portlibs\3ds\lib\libjpeg.a') { if (-not (Test-Path "$d\$x")) { Write-Host "Falta no devkitPro: $x"; $falhou = $true } }
} else { Write-Host 'Falta: devkitPro (se o instalou noutra pasta, use -DevkitPro "D:\pasta")'; $falhou = $true }

# montadores do CIA e do banner: dois programas pequenos, usados so nesta pasta
foreach ($x in @(@('makerom', 'https://github.com/3DSGuy/Project_CTR/releases/download/makerom-v0.19.0/makerom-v0.19.0-win_x86_64.zip', '88df4455e60556374e202d507f54ee03fac7493ec9554ab853157524b6d69db0'), @('bannertool', 'https://github.com/carstene1ns/3ds-bannertool/releases/download/1.2.3/bannertool-1.2.3-windows.zip', 'd0f277bd875e2ad411844378155d27afe124780fcccbd81d9a594e886e2dd3c4'))) {
  if (-not (Test-Path "$B\$($x[0]).exe") -and -not (Tem $x[0])) {
    if (Pergunta "Falta o $($x[0]) (1 MB ou menos). Baixar do GitHub?") { $z = Baixa $x[1] $x[2]; $t = "$B\$($x[0])_zip"; Expand-Archive $z $t -Force; Copy-Item (Get-ChildItem $t -Recurse -Filter "$($x[0]).exe" | Select-Object -First 1).FullName "$B\$($x[0]).exe" } }
  if (-not (Test-Path "$B\$($x[0]).exe") -and -not (Tem $x[0])) { Write-Host "Falta: $($x[0])"; $falhou = $true }
}

foreach ($c in 'python', 'node', 'ffmpeg', 'ffprobe') { if (-not (Tem $c)) { Write-Host "Falta: $c (se acabou de instalar, feche esta janela e abra outra)"; $falhou = $true } }
if ($falhou) { exit 1 }; Write-Host "`nTudo pronto. Corra agora 2_montar.ps1 / All set. Now run 2_montar.ps1"
