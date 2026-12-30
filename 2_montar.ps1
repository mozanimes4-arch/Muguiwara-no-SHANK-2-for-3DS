# Monta o jogo para a consola. Uso: 2_montar.ps1 [-Jogo "C:\pasta\do\jogo"] [-DevkitPro "D:\devkitPro"] [-Processos 2] [-DoZero]
param([string]$Jogo, [string]$DevkitPro, [int]$Processos, [switch]$DoZero)
$A = @('-X', 'utf8', "$PSScriptRoot\montar.py"); if ($Jogo) { $A += '--jogo', $Jogo.TrimEnd('\') }; if ($DevkitPro) { $A += '--devkitpro', $DevkitPro.TrimEnd('\') }; if ($Processos) { $A += '--processos', $Processos }; if ($DoZero) { $A += '--do-zero' }
python @A; exit $LASTEXITCODE
