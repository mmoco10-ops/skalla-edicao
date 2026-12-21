# Regras comuns das skills edit-*

Lidas uma vez por sessão por todas as skills de edição. Mudou uma regra geral? Muda-se aqui, não em cada skill.

Ferramentas: repositório `skalla-edicao` (em `/home/user/skalla-edicao`): scripts em `scripts/`, perfil em `perfis/skalla/`, caderno da montagem em `montagem.md`. Python das ferramentas: ambiente em `/home/user/.edicao-venv` (criado na primeira vez pela `/edit-preparar`; refazer numa sessão nova).
Perfil: `perfis/skalla/` (o nome vem do estado do vídeo).

## 0. Sessão na nuvem (temporária)
- Esta máquina apaga-se no fim da sessão. Numa sessão nova: clonar `mmoco10-ops/skalla-edicao`, copiar `skills/*` para `~/.claude/skills/`, e descarregar de novo do Drive o que for preciso.
- Os vídeos (brutos e renders) vivem no **Google Drive** do Pedro, numa pasta por vídeo (ex.: `Skalla Vídeos/Conhecer`). Cópia de trabalho local: `/home/user/videos/<projeto>/` (ficheiros na raiz + `_CLAUDE/`).
- A memória do vídeo (`_CLAUDE/projeto.json`, transcrições em texto, planos, caderno de aprendizados) é guardada também no repositório em `projetos/<projeto>/` no fim de cada etapa (commit + push para `main`). Nunca vídeos, áudio ou imagens grandes no repositório: é **público**. Nada de dados privados (telefones, códigos, chaves, e-mails).
- Sem placa de vídeo: tudo na CPU (libx264/libx265). Tarefas longas (transcrição, renders) em segundo plano.

## 1. Conversa e segurança
- Falar com o Pedro em português de Portugal, curto e simples (não é programador).
- Nunca mover, renomear ou apagar os ficheiros do Pedro (no Drive ou na cópia local). Tudo o que o Claude gera fica em `_CLAUDE/`.
- Ficheiros de trabalho em `_CLAUDE/`: versão nova a cada revisão (`_v01`, `_v02`), nunca sobrescrever.
- Caminho de entrega: **vídeo pronto** (sem programa de edição). O Pedro só revê **no fim** (`/edit-entregar`). Entre etapas basta ele escrever "avança"; não há prévias intermédias, salvo se ele pedir.
- Duas saídas sempre: **horizontal 16:9** (site /conhecer) e **vertical 9:16** (Reels/Stories).
- **Área segura no vertical:** nada essencial (animação, frase, zoom, legenda) nos ~15% de baixo, nos ~12% de cima, nem na faixa da direita onde ficam os botões do Instagram.
- Dados no ecrã da app: só fictícios (igreja e nomes inventados). Nunca o número de telefone pessoal do Pedro.
- Artlist (efeitos sonoros): mostrar as opções e pedir "sim" antes de descarregar qualquer coisa.

## 2. Estado do vídeo sem ler inteiro
O `_CLAUDE/projeto.json` cresce. Ler e mudar sempre pelo script `scripts/estado.py` (escrito na primeira `/edit-iniciar`):
- `estado.py <pasta> status` mostra onde o vídeo está;
- `estado.py <pasta> <bloco>` mostra o resumo de um bloco (`--json` para o bloco inteiro);
- `--item <id>` mostra um item; `--set <caminho> <valor>` muda um campo; `--etapa <etapa>=<status>` muda o status;
- `--pendencia <etapa> "<texto>"` anota uma pendência, e `--resolver <id>` resolve-a.
Status: `pendente`, `em_andamento`, `aguardando_aprovacao`, `aguardando_pedro`, `concluido`, `nao_precisa`.
Tempos sempre no **tempo do ficheiro de origem** (a câmara); ids estáveis (`s001`, `mo04`, `cam07`, `sfx12`).
Etapas (chaves no estado): `iniciar`, `preparar`, `cortes`, `animacoes_plano`, `materiais`, `animacoes`, `camara`, `som`, `legendas`, `entregar`.

## 3. Caderno de aprendizados (`_CLAUDE/aprendizados.md`)
Anotar na hora toda correção, elogio ou preferência que vale para outros vídeos:
- "zoom mais subtil", "esse som ficou ótimo": **anota**; "tira essa frase": **não anota**; na dúvida, anota com "(talvez só deste vídeo)".
Formato: `- [ ] <etapa> · <o que foi pedido, com contexto> · <dd/mm>`. Depois de aplicado: `- [x] … → <onde entrou>`; só daquele vídeo: `- [-] …`. Nunca apagar linhas. Anotar não é mudar (ver secção 5).

## 4. Trechos, ponto salvo e fechar uma etapa
- Cortes e plano de animações olham o vídeo inteiro. Render, câmara e som podem ir por trecho ("até 0:30", "o gancho"). Um item pertence ao trecho em que começa.
- **Ponto salvo:** etapa ou trecho terminado e gravado no estado + guardado no repositório. Só aí sugerir `/clear` e `/editar`.
- **Pendência:** pedido ainda não aplicado é anotado na hora e aparece no status.
- **Fechar a etapa:** como o Pedro só revê no fim, cada etapa (menos `entregar`) fecha como `concluido` quando o trabalho está feito e verificado pelo Claude; diz em 2–3 linhas o que fez e pede "avança". Se o Pedro pedir para ver algo antes, gerar uma prévia leve (720p) e esperar.
- Se algo travado mudar depois (ex.: o corte muda depois do plano de animações), avisar o que tem de ser refeito, em vez de seguir com um plano velho.

## 5. Aplicar os aprendizados (quando o Pedro pedir: `/editar aprendizados`)
1. Ler as linhas `- [ ]` do caderno.
2. Propor onde cada uma entra: gosto → perfil (`perfis/skalla/*.md`); ofício (vale para qualquer vídeo) → skill da etapa; o que vale para todas → este ficheiro.
3. O Pedro filtra. Gravar só o aprovado, mostrar antes as mudanças maiores, marcar cada linha, guardar no repositório.

## 6. Frames e tempo
- Uma função única converte segundos ↔ frames com a taxa **real** do vídeo (29,97 ≠ 30: `frame = round(s × 30000/1001)`). Todos os scripts usam a mesma (`scripts/tempo.py`).
- Fades de áudio curtos em todas as junções (crossfade de 2 frames entre takes; 1 frame nas pontas) para não haver estalos.
