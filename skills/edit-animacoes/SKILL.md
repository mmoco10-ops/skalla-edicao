---
name: edit-animacoes
description: "Etapa 6: constrói e renderiza cada animação do plano com HyperFrames (HTML → vídeo), no estilo do perfil, nos dois formatos, e regista os eventos de som de cada uma. Use em /edit-animacoes."
---
# edit-animacoes
Ler antes `../editar/regras-comuns.md`, `perfis/skalla/estilo-motion.md`, `perfis/skalla/identidade.md`, e os guias `hyperframes.md` e `oficio-motion.md` da skill fluxo-de-edicao.

1. Uma animação de cada vez (ou por trecho). HTML com fonte Outfit, cores do perfil, curvas e durações do perfil.
2. **Render:** motor próprio no repositório (mesma ideia do HyperFrames, sem instalar nada): `motion/cena.html` (uma função por animação, GSAP, fonte Outfit local) gravado fotograma a fotograma por `motion/render.js` (Playwright/Chromium já instalado) em PNG com transparência. `scripts/animar.py <pasta> <h|v> [ids] [--amostra]` converte os tempos da origem para o corte. Sessão nova: `cd motion && npm i`.
   - Verificação: `--amostra` + `scripts/folha_animacoes.py` (amostras por cima do vídeo) e o Claude vê a folha.
   - Zonas: H = coluna entre as cabeças (x 765–1115, y 70–660); V = faixa do peito (y 990–1490).
3. **Verificar cada uma:** frames-chave (entrada, meio, saída) vistos pelo Claude: texto legível, nada fora da área segura, sem cortes de letra, cores certas.
4. Registar em cada animação os **eventos de som** (momento exato de cada entrada/impacto) para a etapa de som.
5. Ficheiros em `_CLAUDE/animacoes/mo01_16x9_v01.mov` etc. `animacoes=concluido`, pedir "avança".
