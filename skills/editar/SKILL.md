---
name: editar
description: "Ponto de entrada das skills de edição de vídeo do Pedro (Skalla): mostra em que etapa o vídeo está (etapas, pendências, alertas, aprendizados anotados) e abre a skill da etapa certa. Também aplica os aprendizados (/editar aprendizados). Use em /editar, ao abrir ou retomar um vídeo, depois de um /clear, ou quando o Pedro perguntar em que pé está o vídeo."
---

# editar

Fluxo: edit-iniciar → edit-preparar → edit-cortes → edit-animacoes-plano → edit-materiais → edit-animacoes → edit-camara → edit-som → edit-legendas → edit-entregar

Antes de tudo, ler `regras-comuns.md` (nesta pasta), uma vez por sessão.

## /editar
0. **Sessão nova?** Se `/home/user/skalla-edicao` não existir, pedir para anexar o repositório `mmoco10-ops/skalla-edicao` e cloná-lo. Se `/home/user/videos/<projeto>` não existir mas houver `projetos/<projeto>/` no repositório, repor `_CLAUDE/` a partir daí e descarregar do Drive os ficheiros do vídeo (só os que as etapas seguintes precisam).
1. **Sem projeto:** se não houver nenhum vídeo começado, dizer isso e oferecer a `/edit-iniciar`. Com vários, perguntar qual.
2. **Status:** `python3 /home/user/skalla-edicao/scripts/estado.py <pasta> status` e mostrar curto: etapas, pendências, alertas e quantos aprendizados estão anotados.
3. **Próximo passo:** dizer qual é e perguntar se segue ("avança"). Com o "sim", abrir a skill da etapa e seguir as instruções dela.
   - Etapa a meio ou à espera do Pedro: continuar essa mesma, nunca saltar.
   - Alerta de algo desatualizado (ex.: o corte mudou depois do plano de animações): mostrar primeiro e esperar a decisão.
   - O Pedro pediu outra etapa ou um trecho ("só o gancho"): abrir essa e passar o trecho.
4. **Uma etapa de cada vez.** Não encadear etapas sozinho e não fazer `/clear` (isso é sempre do Pedro).
5. **Modelo:** lembrar numa linha o modelo sugerido (o mais leve para iniciar, materiais e entregar; intermédio para preparar; o mais capaz para cortes, animações e câmara; o mais capaz com esforço médio para som e legendas).

## Etapas opcionais
- Nada em falta para as animações: `materiais` fica `nao_precisa`.
- Vídeo sem animação (se o Pedro pedir): `animacoes_plano`, `materiais` e `animacoes` podem ficar `nao_precisa`.
- Vídeo sem legenda: a `/edit-legendas` pergunta primeiro e fica `nao_precisa` se o Pedro não quiser.

## /editar aprendizados
Seguir a secção 5 das regras comuns.

## Regras
- Não editar vídeo nem correr scripts de etapa: isso é das skills de cada etapa.
- Nunca mover, renomear ou apagar ficheiros do Pedro.
