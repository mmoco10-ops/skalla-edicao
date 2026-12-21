---
name: edit-legendas
description: "Etapa 9: legendas queimadas nos dois formatos — até 3 palavras, uma linha, logo abaixo do queixo, Outfit 700 branca com palavra-chave roxa; não repete frase-chave que já está numa animação. Use em /edit-legendas."
---
# edit-legendas
Ler antes `../editar/regras-comuns.md`, `perfis/skalla/identidade.md` (estilo de legenda) e o guia `etapa-legendas.md` da skill fluxo-de-edicao.

1. Confirmar que o vídeo leva legendas (este leva, nos dois formatos).
2. Partir das palavras com tempo **já remapeadas para o corte**. Blocos de até 3 palavras, uma linha, quebrando em pausas e grupos de sentido. Grafia certa (Skalla, WhatsApp).
3. Posição: logo abaixo do queixo de quem fala (dos rostos da edit-camara), dentro da área segura no vertical.
4. Estilo: Outfit 700 branco, sombra leve, palavra-chave em #8b5cf6; entra rápido, sem fade de saída.
5. Esconder a legenda enquanto uma animação mostra a mesma frase.
6. `scripts/legendas.py` gera os blocos (não acaba bloco em palavra de ligação: a, de, que…); a `scripts/montar.py` desenha-as com PIL (mais fiel ao perfil do que ASS). No H fogem da coluna das animações; no V ficam junto ao queixo, acima da faixa das animações. `legendas=concluido`, pedir "avança".
