---
name: edit-iniciar
description: "Etapa 1 da edição de vídeo do Pedro: abre um vídeo novo a partir da pasta no Google Drive, descarrega os ficheiros para a cópia de trabalho, identifica quem é quem e regista o briefing (objetivo, formatos, roteiro). Use em /edit-iniciar ou quando o Pedro disser que pôs um vídeo novo no Drive."
---
# edit-iniciar
Ler antes `../editar/regras-comuns.md`. Perfil: `perfis/skalla/`.

1. **Pasta no Drive:** procurar a pasta que o Pedro indicou (ex.: `Skalla Vídeos/Conhecer`) pelo conector Google Drive. Listar os ficheiros (nome, tamanho, data). Nunca mexer neles.
2. **Descarregar** para `/home/user/videos/<projeto>/` (nome do projeto = nome da pasta, minúsculas, sem espaços). Se o conector não aguentar o tamanho, explicar e pedir ao Pedro uma alternativa (link de partilha público temporário, ou partir o ficheiro).
3. **Primeira vez:** escrever `scripts/estado.py` (ver modelo `estado-do-video` na skill fluxo-de-edicao) e `scripts/tempo.py`; testar e guardar no repositório.
4. **Criar `_CLAUDE/projeto.json`** com: projeto, perfil `skalla`, pasta do Drive, ficheiros (com taxa de frames real via ffprobe), formatos `16:9` e `9:16`, roteiro (doc "Script do vídeo Skalla — página Conhecer" ou outro que o Pedro indicar: só para reconhecer palavras e grafia), pessoas (Pedro à esquerda/direita? Mariana?) — confirmar com 1 frame que o Pedro aprova.
5. **Briefing curto** (perguntar só o que faltar): para onde é o vídeo, frase principal, chamada final (ex.: "skalla.pt · 30 dias grátis").
6. Marcar `iniciar=concluido`, guardar `_CLAUDE/` em `projetos/<projeto>/` no repositório, pedir "avança".
