---
name: edit-animacoes
description: "Etapa 6: constrói e renderiza cada animação do plano com HyperFrames (HTML → vídeo), no estilo do perfil, nos dois formatos, e regista os eventos de som de cada uma. Use em /edit-animacoes."
---
# edit-animacoes
Ler antes `../editar/regras-comuns.md`, `perfis/skalla/estilo-motion.md`, `perfis/skalla/identidade.md`, e os guias `hyperframes.md` e `oficio-motion.md` da skill fluxo-de-edicao.

1. Uma animação de cada vez (ou por trecho). HTML com fonte Outfit, cores do perfil, curvas e durações do perfil.
2. **Render:** HyperFrames via `npx` (pesquisar a versão atual na primeira vez); fps igual ao do vídeo; fundo transparente para sobreposições (ProRes 4444 ou WebM com alfa), opaco para ecrã inteiro. Versões 16:9 e 9:16.
3. **Verificar cada uma:** frames-chave (entrada, meio, saída) vistos pelo Claude: texto legível, nada fora da área segura, sem cortes de letra, cores certas.
4. Registar em cada animação os **eventos de som** (momento exato de cada entrada/impacto) para a etapa de som.
5. Ficheiros em `_CLAUDE/animacoes/mo01_16x9_v01.mov` etc. `animacoes=concluido`, pedir "avança".
