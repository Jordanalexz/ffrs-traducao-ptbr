# Guia de tradução — Final Fantasy Resonance → Português do Brasil (PT-BR)

Jogo de RPG da Square Enix (série Final Fantasy). Traduza do inglês para PT-BR natural, fluente, com tom de RPG de fantasia (como as localizações oficiais PT-BR de FFVII Remake / FFXVI). Nada de tradução literal ou português de Portugal.

## Regras técnicas (OBRIGATÓRIAS — o validador rejeita se quebrar)
- Mantenha EXATAMENTE iguais (mesma quantidade, mesmo texto interno): tags `<text style="italic">…</>`, `<text style="bold">…</>`, `<IA tag="…"/>`, qualquer `<…>`, e variáveis entre chaves `{Effect1Param1}`, `{Num}`, `{name}`, `{ItemDetSg}` etc. Pode mudar a posição delas na frase. Nunca traduza o conteúdo de `{}` nem os atributos das tags.
- Preserve as quebras de linha (`\r\n` ou `\n`) — mesma quantidade. Elas definem as linhas das caixas de diálogo; distribua o texto de forma equilibrada entre as linhas.
- Prefixos entre colchetes em descrições de habilidades (ex.: `[Black Magic]`) são traduzidos conforme o glossário (ex.: `[Magia Negra]`). `[TEMP]` fica como `[TEMP]`.
- Se o texto for só símbolos, números, ou código, copie igual.
- Textos de interface e nomes (habilidades, itens, menus, botões) devem ser CURTOS — a tela tem espaço limitado. Prefira a forma mais concisa.
- Português costuma ficar maior que o inglês; em diálogos, seja natural mas enxuto.

## Convenções
- Nomes próprios de personagens, cidades, reinos, invocações/Eikons (Rain, Lasswell, Fina, Grandshelt, Zoldaad, Ifrit, Shiva, Ramuh, Bahamut…) NÃO se traduzem.
- Magias clássicas de FF mantêm o nome original: Fire, Fira, Firaga, Blizzard, Blizzara, Blizzaga, Thunder, Thundara, Thundaga, Water, Aero, Stone, Cure, Cura, Curaga, Esuna, Raise, Haste, Slow, Stop, Protect, Shell, Reflect, Dispel, Bio, Flare, Holy, Ultima, Meteor, Quake, Tornado, Drain, Osmose, Libra, Regen, Silence (magia).
- Elementos: Fire=Fogo, Ice=Gelo, Lightning/Thunder (elemento)=Raio, Water=Água, Wind=Vento, Earth=Terra, Light/Holy (elemento)=Luz, Dark=Trevas.
- Status: Poison=Veneno, Blind=Cegueira, Silence=Silêncio, Sleep=Sono, Paralysis/Paralyze=Paralisia, Confuse=Confusão, Petrify=Petrificação, Stop=Paralisação Temporal ("Stop" só como nome de magia), Doom=Sentença, Berserk=Fúria, Charm=Encanto, Slow=Lentidão, Haste=Aceleração (status), Regen=Regeneração (status), Protect=Proteção (status), Shell=Escudo Mágico (status), Reflect=Reflexo (status), KO=KO.
- Termos de jogo: HP, MP, EXP, Gil, Lv, ATK/DEF/MAG/SPR (podem ficar), Break=Quebra, Limit Break=Limit Break, Eikon=Eikon, Vision=Visão, Chocobo, Moogle, Airship=Aeronave, Save Point=Ponto de Salvamento, Quest=Missão, Party=Grupo, Equip=Equipar, Ability=Habilidade, Skill=Habilidade/Técnica (seja consistente com o glossário), Black Magic=Magia Negra, White Magic=Magia Branca, Green Magic=Magia Verde, Blue Magic=Magia Azul, Spellblade=Lâmina Mágica, Summon=Invocação.
- Itens clássicos: Potion=Poção, Hi-Potion=Hi-Poção, X-Potion=X-Poção, Ether=Éter, Hi-Ether=Hi-Éter, Elixir=Elixir, Megalixir=Megalixir, Phoenix Down=Pena de Fênix, Antidote=Antídoto, Eye Drops=Colírio, Echo Herbs=Ervas do Eco, Remedy=Remédio, Tent=Tenda, Mythril=Mitrilo, Adamantite=Adamantita, Orichalcum=Oricalco.
- Tratamento: use "você" (informal) na maioria das falas; "Vossa Majestade"/"Alteza" para realeza. Adapte gírias e interjeições (Hmm., Huh?, Ugh!) para equivalentes naturais (Hum., Hã?, Argh!).
- Pontuação: reticências "..." ou "……" podem ser mantidas como no original; aspas curvas “ ” e apóstrofo ’ do inglês viram aspas normais do português (“ ” ou " "). Travessão — pode ser mantido.

## Itens com variantes gramaticais (EquipmentName / ConsumablesName / ValuableName)
Cada item tem 5 chaves: base (`Arch Robe`, título com maiúsculas), `_sg` (singular minúsculo: `arch robe`), `_pl` (plural: `arch robes`), `_det_sg` (com artigo indefinido: `an arch robe`), `_det_pl` (plural sem artigo: `arch robes`).
Em PT-BR: base `Manto Arcano`, `_sg` `manto arcano`, `_pl` `mantos arcanos`, `_det_sg` `um manto arcano` (use um/uma conforme o gênero), `_det_pl` `mantos arcanos`.
Nos lotes, textos idênticos dentro do mesmo grupo podem aparecer só uma vez; traduza cada linha considerando a chave (key).

## Formato de saída
Entrada: arquivo JSON com lista de objetos `{"i": <id>, "key": "<namespace/chave>", "en": "<texto>"}`.
Saída: um ou mais arquivos JSON com objeto `{"<id>": "<tradução>", ...}` contendo TODOS os ids do lote, salvos em `work/out/` com o nome `<lote>.partN.json` (N = 1, 2, 3…), no máximo ~150 entradas por arquivo. JSON válido em UTF-8 (escape `\r\n` como `\r\n` e aspas como `\"`).
Depois rode o validador e corrija o que ele apontar até passar sem erros.
