---
name: edit-entregar
description: "Etapa 10: render final com FFmpeg (libx264) nos formatos 16:9 e 9:16, verificação técnica e envio para a pasta do Google Drive; recolhe a revisão do Pedro e aplica as correções. Use em /edit-entregar."
---
# edit-entregar
Ler antes `../editar/regras-comuns.md` e o guia `entrega-no-editor.md` (Caminho C) da skill fluxo-de-edicao.

1. **Montar** com `scripts/montar.py <pasta> <h|v> <saida> [--rascunho] [--ate s]`: cortes → fundo novo (se houver `_CLAUDE/alfa_v01.mkv`, de `scripts/recortar.py`) → câmara → animações → legendas → som. Testar primeiro `--rascunho --ate 15`.
2. **Rascunho rápido** a 720p para o Claude ver antes do final (frames-chave + duração + sincronia de lábios).
3. **Final:** libx264, CRF ~18, preset slow, yuv420p, AAC 192 k, `+faststart`. 1920×1080 (16:9) e 1080×1920 (9:16). Verificar com ffprobe (duração, fps, áudio) e loudness.
4. **Enviar** para a pasta do Drive em `_CLAUDE/` (`Conhecer_16x9_v01.mp4`, `Conhecer_9x16_v01.mp4`) e dar o link. `entregar=aguardando_pedro`.
5. **Revisão do Pedro** (por chat, com o tempo: "0:12 tira isto"): agrupar os pedidos, aplicar na etapa certa, nova versão `_v02`. Anotar aprendizados.
6. Quando o Pedro aprovar: `entregar=concluido`, guardar tudo no repositório, sugerir `/editar aprendizados`.
