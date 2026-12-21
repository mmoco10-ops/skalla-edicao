---
name: edit-preparar
description: "Etapa 2: inventário da mídia, transcrição local com WhisperX (tempo por palavra, português), mapa de silêncios e deteção das fronteiras entre takes. Use em /edit-preparar ou depois da edit-iniciar."
---
# edit-preparar
Ler antes `../editar/regras-comuns.md`.

1. **Ambiente (sessão nova):** criar `/home/user/.edicao-venv`; instalar torch **CPU** (índice download.pytorch.org/whl/cpu) e whisperx. Na primeira vez de todas, explicar e pedir "sim" antes de instalar. Correr em segundo plano.
2. **Inventário:** ffprobe de cada ficheiro (duração, resolução, fps real, áudio). Extrair áudio mono 16 kHz para `_CLAUDE/audio/`.
3. **Transcrição:** WhisperX, `language=pt`, modelo `large-v3` se a CPU aguentar o tempo (medir 30 s primeiro; senão `medium`), alinhamento por palavra. Prompt inicial com os termos: Skalla, WhatsApp, Mariana, Pedro. Comparar com o roteiro só para corrigir grafia — nunca inventar palavras que não foram ditas.
4. **Buracos:** trechos com som mas sem palavras → transcrever de novo só esse trecho.
5. **Silêncios** (ffmpeg silencedetect, limiar relativo ao ruído do ficheiro) e **fronteiras de take:** o material já vem limpo, com takes seguidos; a fronteira é a pausa longa + mudança de frase. Marcar cada take (`t01`…) com início/fim e texto.
6. **Quem fala:** pela posição na imagem + energia do áudio (sem diarização pesada); confirmar 2–3 casos com o Pedro só se houver dúvida.
7. Gravar transcrição (`_CLAUDE/transcricao.json` + `.txt` legível), takes e silêncios no estado. Guardar no repositório (só texto). `preparar=concluido`, pedir "avança".
