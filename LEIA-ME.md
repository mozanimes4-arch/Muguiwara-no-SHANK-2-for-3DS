# Muguiwara no SHANK 2 for New 3DS

Adaptação não oficial de **Shank 2** para o New 3DS.
Adaptação: **Nameless99_Afro, Malolo**.

[English instructions](README.md)

> **Este repositório não traz nada do jogo**: nem imagens, nem sons, nem música, nem filmes, nem fases, nem um CIA pronto. Traz só código. Precisa da sua própria cópia. Os scripts leem essa cópia, sem a alterar, e montam a versão de New 3DS no seu computador.

## O que tem

- A campanha completa para um jogador: 8 fases, com filmes, música, chefes, armas e agarrões
- Gravação, Continuar, níveis de dificuldade e um menu de testes
- Menus em português e inglês (*Opções > Idioma*)

O modo de vários jogadores (sobrevivência) não está incluído.

## O que é preciso

- **Shank 2** para PC, instalado da Steam (a sua cópia)
- **New 3DS, New 3DS XL ou New 2DS XL** desbloqueado (o 3DS original não serve), com 1,2 GB durante a instalação, 600 MB depois livres
- Windows 10 ou 11 de 64 bits, com 8 GB livres
- **Ligação à internet no passo 1**, que baixa as ferramentas

Todas as ferramentas e kits de desenvolvimento, com versões: **[REQUISITOS.md](REQUISITOS.md)**.

## Montar (Windows)

Baixe este repositório (*Code > Download ZIP*), extraia-o e abra o PowerShell nessa pasta.

**1. Preparar o computador** (só na primeira vez, precisa de internet):

```powershell
powershell -ExecutionPolicy Bypass -File .\1_preparar.ps1
```

Confere primeiro a ligação e para se não houver rede. Depois instala o que faltar: Python, Node.js, FFmpeg e devkitPro (marque **3DS Development** no instalador), makerom e bannertool. Pergunta antes de cada um; responda `S`.

**2. Montar o jogo** (já não precisa de internet):

```powershell
powershell -ExecutionPolicy Bypass -File .\2_montar.ps1
```

O script procura o jogo na Steam. Se não o achar, diga onde está:

```powershell
powershell -ExecutionPolicy Bypass -File .\2_montar.ps1 -Jogo "D:\Games\Shank 2"
```

Demora 20 a 90 minutos, conforme o PC. Se parar a meio, corra outra vez: continua de onde ficou.

**3. Instalar:** Copie `PARA_O_3DS\cias` para o cartão SD e instale `Shank2.cia` com o FBI. O som precisa de `sdmc:/3ds/dspfirm.cdc`; se o jogo ficar mudo, corra o DSP1 uma vez. Prefere o Homebrew Launcher? Copie antes a pasta `3ds` que está em `PARA_O_3DS\PASTA_so_se_nao_usar_o_CIA`.

Os comandos estão em [COMO_JOGAR.txt](COMO_JOGAR.txt).

## Como funciona

1. **Conferir.** O `montar.py` acha o jogo e compara-o com o `original.json`, que só tem nomes, tamanhos e somas de controlo.
2. **Extrair.** Os scripts leem os formatos originais para a pasta local `trabalho/`. A sua cópia só é lida, nunca alterada.
3. **Converter.** Os cenários são juntos, reduzidos para uma tela de 400 x 240 (até 800 x 240) e cortados em páginas carregadas à medida que a câmara anda. O som passa a ADPCM e os filmes são recodificados para a consola.
4. **Traduzir.** A lógica do jogo está em JavaScript; o `js2c.js` passa-a para C, para a consola correr código nativo.
5. **Compilar.** O código C é compilado com devkitPro (`arm-none-eabi-gcc`) no CIA final.

| Pasta | Conteúdo |
|---|---|
| `codigo/shank2/tools` | Leitores dos formatos originais: fases, animações, texturas, regras, sons |
| `codigo/shank2/conv` | Conversores e o tradutor de JavaScript para C |
| `codigo/shank2/jogo` | Lógica do jogo em JavaScript |
| `codigo/portateis/motor` | Motor comum às versões portáteis |
| `codigo/shank2/3ds/motor` | Parte própria da consola: vídeo, som, comandos, gravações |

## O que foi testado

- A montagem completa foi feita do zero com este repositório, num PC com Windows (33 minutos).
- A versão assim montada abriu e correu as 8 fases no Azahar, e o CIA instalou e arrancou.
- No Azahar, o modo nítido de 800 colunas mostra só metade da imagem. É um limite do emulador: toque na tela de baixo para passar ao modo normal.
- O jogo foi conferido no emulador PPSSPP (PSP) e no Azahar (New 3DS).
- Não foram testados: outros PCs, Windows 10, Linux e macOS, nem a busca automática na Steam noutros PCs.

## Se algo falhar

- A mensagem diz qual o passo; os detalhes estão em `trabalho/registros/<passo>.txt`.
- «A pasta não tem todos os arquivos do jogo»: indique a pasta que tem dentro `data` e `data-pc`. Na Steam: botão direito no jogo, *Gerir > Procurar arquivos locais*, e copie esse caminho.
- «A cópia do jogo está incompleta»: na Steam, use *Propriedades > Arquivos instalados > Verificar integridade*.
- Aviso de arquivos diferentes: a sua edição não é igual à dos testes. A montagem tenta na mesma.
- Pouca memória? Use menos passos ao mesmo tempo: `.\2_montar.ps1 -Processos 2`.

## Não partilhe o resultado

`trabalho/`, `PARA_O_3DS/` e o jogo montado têm material da sua cópia e são só para si. O `.gitignore` deixa-os de fora. `python confere_pacote.py --jogo "pasta do jogo"` confere que nenhum ficheiro original entrou.

## Créditos

Shank 2 é uma obra e marca de Klei Entertainment. Esta adaptação não é oficial, nem tem ligação ou apoio da Klei ou do fabricante da consola.
