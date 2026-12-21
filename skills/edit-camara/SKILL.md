---
name: edit-camara
description: "Etapa 7: movimentos de câmara depois das animações — no horizontal zoom leve (~10%) alternado nos cortes sem tirar ninguém de enquadramento; no vertical segue quem fala (deteção de rosto YuNet) e abre para os dois quando falam juntos. Use em /edit-camara."
---
# edit-camara
Ler antes `../editar/regras-comuns.md` e `perfis/skalla/estilo-camera.md`.

1. **Rostos:** `scripts/rostos.py` (Haar do OpenCV 4 no ambiente de edição; o OpenCV 5 do sistema não tem) a 5 fps, mediana de 1 s. Guardar em `_CLAUDE/rostos.json`. Planos: `scripts/camara.py`.
2. **Horizontal:** plano aberto + zoom ~10% alternado nos cortes (esconde a junção); ênfase rara e limitada para os dois continuarem no quadro. Nada de zoom durante animação de ecrã inteiro.
3. **Vertical 9:16:** recorte que segue quem fala (da edit-preparar), com transição suave (~8–12 frames) ou corte seco na junção; quando falam os dois ou há reação, abrir (recorte mais largo ou ecrã dividido — decidir pelo que fica melhor e anotar).
4. Respeitar área segura e as zonas das animações sobrepostas.
5. Gravar keyframes em `_CLAUDE/camara_v01.json`; verificar com frames de amostra (rostos centrados, nada cortado). `camara=concluido`, pedir "avança".
