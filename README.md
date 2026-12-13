# Final Fantasy Resonance — Tradução PT-BR (não oficial)

Tradução de fã, em **português do Brasil**, dos textos de **FINAL FANTASY RESONANCE** (PC).

> [!NOTE]
> Projeto independente, sem vínculo com a Square Enix. Você precisa ter o jogo original. Esta página não distribui nenhum arquivo do jogo além da tradução.

## O que está traduzido

Cerca de **24.600 textos**, tudo o que o jogo exibe a partir do seu arquivo de textos:

- diálogos da história principal e dos eventos secundários
- legendas das cenas (incluindo as cenas em vídeo)
- menus, opções e interface
- tutoriais e dicas
- nomes e descrições de habilidades, magias, itens e equipamentos
- resumos da história, missões e conquistas

As fontes do jogo já têm todos os acentos do português (ã, õ, ç, é...), então nenhuma fonte foi alterada.

### O que não está traduzido

- **Dublagem:** as vozes continuam no idioma original.
- **Texto desenhado dentro de vídeos ou texturas:** por exemplo, as frases da abertura e os créditos finais.
- **Cerca de 2.100 textos que estão em japonês em todos os idiomas do jogo**, inclusive no inglês. São conteúdo cortado ou de teste e não aparecem durante o jogo.

## Instalação

1. Baixe o arquivo `.zip` mais recente em [**Releases**](../../releases).
2. Extraia os 3 arquivos (`FFRS-Windows_9_P.pak`, `.utoc` e `.ucas`) para a pasta `Paks` do jogo:
   ```text
   <pasta do jogo>\FFRS\Content\Paks\
   ```
   A pasta já tem os arquivos `FFRS-Windows.pak`, `.utoc` e `.ucas`. **Não substitua nenhum deles.** Os 3 arquivos da tradução são novos.
3. Abra o jogo e vá em **Opções → Gameplay → Text Language**. Escolha **Português (Brasil)**, que fica no lugar onde antes aparecia "English".
4. Feche o jogo e abra de novo.

> [!IMPORTANT]
> Os 3 arquivos são necessários. Se faltar o `.utoc` ou o `.ucas`, o jogo ignora a tradução, porque usa Unreal Engine 5.6.

### Desinstalar

Apague os 3 arquivos `FFRS-Windows_9_P.*` da pasta `Paks`. Nenhum arquivo original do jogo é alterado.

### Depois de uma atualização do jogo

Se o jogo for atualizado, textos novos podem aparecer em inglês, ou a tradução pode deixar de funcionar. Nesse caso, confira se há uma versão nova em Releases.

## Decisões de tradução

- Nomes de personagens, Visões, invocações e lugares ficam no original (Rain, Lasswell, Fina, Ifrit, Grandshelt...).
- Magias clássicas mantêm os nomes conhecidos dos fãs (Fire, Fira, Firaga, Cure...). Os elementos são traduzidos: Fogo, Gelo, Raio, Água, Vento, Terra, Luz e Trevas.
- Os itens seguem o padrão dos Final Fantasy lançados oficialmente em PT-BR: Poção, Éter, Pena de Fênix, Mitrilo...
- O tratamento é "você".

O guia de estilo completo está em [`work/GUIA.md`](work/GUIA.md), e o glossário de termos em [`work/GLOSSARIO.md`](work/GLOSSARIO.md).

## Encontrou um erro?

Abra uma [Issue](../../issues) com:
- o texto como aparece no jogo, de preferência com uma captura de tela
- onde ele aparece (menu, cena, missão...)
- a correção sugerida

Também são úteis os relatos de textos que estouram a caixa, porque o português costuma ser mais longo que o inglês.

## Para quem quer gerar ou corrigir a tradução

As traduções ficam em `work/out/*.json`: cada número identifica um texto, e o valor é o texto em português. O texto original em inglês não está no repositório. Ele é lido do seu próprio jogo.

Requisitos: Python 3.10+, [repak](https://github.com/trumank/repak) e [retoc](https://github.com/trumank/retoc).

```bash
# 1. Extrair o arquivo de textos em inglês do jogo para ext/
repak unpack -o ext -i FFRS/Content/Localization/Game/en "<pasta do jogo>/FFRS/Content/Paks/FFRS-Windows.pak"

# 2. Gerar a lista de textos (work/units.json) a partir do original
python scripts/prep.py .

# 3. Validar tags, variáveis e quebras de linha das traduções
python scripts/check.py work b01   # repita para cada lote (b01..b26, terms1..terms3)

# 4. Montar o Game.locres traduzido
mkdir -p mod/FFRS-Windows_9_P/FFRS/Content/Localization/Game/en
python scripts/build.py . mod/FFRS-Windows_9_P/FFRS/Content/Localization/Game/en/Game.locres

# 5. Empacotar e gerar os arquivos companheiros do UE 5.6
cd mod
repak pack --version V11 --mount-point ../../../ FFRS-Windows_9_P
retoc to-zen --version UE5_6 FFRS-Windows_9_P FFRS-Windows_9_P.utoc   # use só o .utoc/.ucas gerados; mantenha o .pak do passo anterior
```

Ao corrigir uma tradução, preserve as tags (`<text style="italic">…</>`, `<IA tag="…"/>`), as variáveis (`{Num}`, `{Item1}`...) e as quebras de linha. O `check.py` verifica tudo isso.

A pasta `scripts/video/` tem as ferramentas usadas para estudar os vídeos do jogo: um leitor e montador de USM (CRI) com VP9 e a substituição de texto gravado na imagem. Elas não fazem parte da tradução distribuída.

## Licença

O código em `scripts/` está sob a licença MIT (veja [LICENSE](LICENSE)). FINAL FANTASY e FINAL FANTASY RESONANCE são marcas da Square Enix. Todos os direitos sobre o jogo e seu conteúdo original pertencem aos seus donos.
