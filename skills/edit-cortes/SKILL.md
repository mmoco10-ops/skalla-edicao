---
name: edit-cortes
description: "Etapa 3: cortes finos no material já limpo — ritmo natural no horizontal, mais apertado no vertical; tira 'ééé', respirações e pausas longas; escolhe entre takes repetidos. Use em /edit-cortes."
---
# edit-cortes
Ler antes `../editar/regras-comuns.md` e `perfis/skalla/estilo-cortes.md`.

1. Partir da transcrição e dos takes. Se a mesma frase aparece em 2 takes, ficar com o mais limpo (sem tropeço, energia melhor) e dizer qual.
2. **Cortes finos:** hesitações ("ééé", "hum"), respirações altas, pausas acima do limite do perfil. Cortar no silêncio entre palavras, nunca a meio de sílaba; folga de ~2–3 frames antes da primeira letra e depois da última.
3. **Duas listas de cortes** (EDL em `_CLAUDE/cortes_v01.json`, tempos da origem): `h` ritmo natural; `v` mais apertado (pausas menores). Mesmo conteúdo nos dois.
4. **Na dúvida, não cortar** e anotar em `alertas` para o Pedro ver no fim.
   Script: `scripts/cortes.py` — pausas da transcrição afinadas pelo nível do áudio a cada 10 ms (silêncio < -60 dB; som forte até 0,4 s depois da última palavra conta como cauda da palavra). H: pausas > 0,70 s ficam com 0,45 s; V: > 0,45 s ficam com 0,25 s.
5. Verificar: render de áudio só (rápido) e ouvir as junções pelo espectro/nível (sem estalos, crossfade 2 frames); duração final de cada versão. **Teste principal:** `scripts/rascunho_cortes.py` + transcrever o rascunho e comparar as palavras com o original (nenhuma pode faltar).
6. Dizer: duração antes/depois, nº de cortes, takes escolhidos. `cortes=concluido`, guardar, pedir "avança".
