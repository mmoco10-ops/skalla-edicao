---
name: edit-preparar
description: "Etapa 2: inventário da mídia, transcrição local com WhisperX (tempo por palavra, português), mapa de silêncios e deteção das fronteiras entre takes. Use em /edit-preparar ou depois da edit-iniciar."
---
# edit-preparar
Ler antes `../editar/regras-comuns.md`.

1. **Ambiente (sessão nova):** `python3 -m venv /home/user/.edicao-venv` e `pip install whisperx` (puxa o torch que precisa; ~5 min). Já testado (21/12/2026), por isso não é preciso pedir "sim" de novo.
   - Dados de frases do NLTK: `curl` de `raw.githubusercontent.com/nltk/nltk_data/gh-pages/packages/tokenizers/punkt_tab.zip` para `/root/nltk_data/tokenizers/` (o `nltk.download` recusa o proxy).
   - Correr com `PYANNOTE_METRICS_ENABLED=0` (desliga telemetria bloqueada).
   - Sites que a rede precisa (já permitidos no ambiente skalla): huggingface.co, cdn-lfs.hf.co, cas-bridge.xethub.hf.co, cas-server.xethub.hf.co, us.aws.cdn.hf.co, download.pytorch.org, download-r2.pytorch.org.
   - Script: `scripts/transcrever.py` (large-v3 int8 levou 97 s para 1:40 de vídeo).
2. **Inventário:** ffprobe de cada ficheiro (duração, resolução, fps real, áudio). Extrair áudio mono 16 kHz para `_CLAUDE/audio/`.
3. **Transcrição:** WhisperX, `language=pt`, modelo `large-v3` se a CPU aguentar o tempo (medir 30 s primeiro; senão `medium`), alinhamento por palavra. Prompt inicial com os termos: Skalla, WhatsApp, Mariana, Pedro. Comparar com o roteiro só para corrigir grafia — nunca inventar palavras que não foram ditas.
4. **Buracos:** trechos com som mas sem palavras → transcrever de novo só esse trecho.
5. **Silêncios** (ffmpeg silencedetect, limiar relativo ao ruído do ficheiro) e **fronteiras de take:** o material já vem limpo, com takes seguidos; a fronteira é a pausa longa + mudança de frase. Marcar cada take (`t01`…) com início/fim e texto.
6. **Quem fala:** `scripts/quem_fala.py` (movimento na zona da boca de cada pessoa; câmara fixa). Os casos com `?` confirmam-se olhando para recortes dos rostos nesses momentos (o Claude vê as imagens); só perguntar ao Pedro se continuar a dúvida.
7. Gravar transcrição (`_CLAUDE/transcricao.json` + `.txt` legível), takes e silêncios no estado. Guardar no repositório (só texto). `preparar=concluido`, pedir "avança".
