---
name: edit-som
description: "Etapa 8: só voz e efeitos sonoros (sem música). Limpa e nivela a voz e escolhe efeitos do Artlist do Pedro alinhados às animações, mostrando as opções e pedindo 'sim' antes de descarregar. Use em /edit-som."
---
# edit-som
Ler antes `../editar/regras-comuns.md` e `perfis/skalla/estilo-som.md`.

1. **Voz:** redução de ruído leve (afftdn ou similar, sem som de "lata"), EQ suave, compressão leve, nível final ~-14 LUFS para redes (true peak ≤ -1 dB). Medir antes/depois.
2. **Efeitos:** `scripts/som.py` sintetiza pop, tick, clique, tecla, whoosh, sino, brilho e erro (sem gastar nada) e mistura com a voz. Artlist só se o Pedro pedir: a partir dos eventos de som das animações. Procurar no Artlist (`search_sfx`), escolher 1–2 opções por tipo (whoosh, pop, clique, notificação), mostrar ao Pedro numa lista curta e **esperar "sim" antes de descarregar**. Agrupar todos os pedidos numa vez.
3. Efeitos discretos, abaixo da voz (o perfil diz o nível); nunca por cima de uma palavra importante.
4. **Sem música.**
5. Gravar a mistura em `_CLAUDE/som_v01.json` (o quê, onde, nível). `som=concluido`, pedir "avança".
