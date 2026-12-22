# Montagem do fluxo de edição

Fase atual: 5 concluída → Fase 6 (teste com o vídeo Conhecer)

## Ambiente
- Sistema: Linux (sessão na nuvem, temporária) · Python 3.13 · FFmpeg 6.1 · Node.js 22 · Git 2.43
- CPU: Intel Xeon 2,3 GHz, 4 núcleos · RAM: 15 GB · GPU: nenhuma · Codificadores de hardware: nenhum utilizável (só libx264/libx265)
- Instalado nesta montagem: nada ainda
- A sessão na nuvem é temporária: tudo fica guardado neste repositório (skalla-edicao).

## Decisões
- Revisão: vídeo pronto (o Claude renderiza e entrega no Google Drive; o Pedro revê e pede ajustes pelo chat)
- Tipo e formato: apresentadores (Pedro e Mariana) à mesa a falar para a câmara + imagens do ecrã da app; ~75 s. Duas saídas: horizontal 16:9 (site /conhecer) e vertical 9:16 (Reels/Stories), recortada da mesma gravação (gravar com margem dos lados). Vertical: respeitar a área segura (nada essencial nas bordas, nos botões laterais nem na barra de baixo). Câmara e fps: ver no primeiro vídeo.
- Pastas: vídeos no Google Drive, uma pasta por vídeo (ex.: `Skalla Vídeos/Conhecer`), todos os ficheiros na raiz; o Claude só cria `_CLAUDE/` lá dentro e nunca mexe nos originais. Ferramentas (skills, scripts, perfil, este caderno): repositório GitHub `mmoco10-ops/skalla-edicao` (público: nada privado aqui; vídeos nunca no repositório).
- Transcrição: WhisperX local (grátis), em português, na CPU, com tempo por palavra. Sites autorizados no ambiente: huggingface.co, cdn-lfs.hf.co, cas-bridge.xethub.hf.co, download.pytorch.org (PyTorch para CPU). Passar lista de termos: Skalla, WhatsApp, Mariana, Pedro. Depois de transcrever, procurar trechos com som e sem palavras e retranscrevê-los.
- Processamento: tudo na CPU (sem GPU) · final libx264
- Notas faladas: não se usam. O Pedro entrega o vídeo já pré-cortado (erros fora), com os takes seguidos (take 1, 2, 3…) sem sinal falado; o fim de um take e o início do próximo percebem-se pela pausa. Os cortes são ajuste fino nessas passagens.
- Cortes: ritmo natural no horizontal (pausa curta entre frases, como numa conversa); no vertical um pouco mais apertado. Cortar "ééé" e respirações fortes nas passagens; na dúvida não corta e avisa.
- Roteiro: existe (doc "Script do vídeo Skalla — página Conhecer"); serve para reconhecer as cenas e a grafia, nunca para mudar o que foi dito.
- Animação: sim, densidade ALTA para começar (o Pedro quer experimentar; se não gostar, passa à versão simples: ecrã da app, 3–4 frases-chave e final com logótipo). Mais no gancho (início), contínua no corpo. Ferramenta: HyperFrames (HTML/CSS/GSAP → vídeo com transparência, por npx). Tipos: tela cheia (ecrã da app com moldura de telemóvel, final com logótipo) e sobreposição (frases-chave, ícones, setas sobre vocês). Cores e letra do perfil skalla.
- Câmara: feita depois das animações e casada com elas. Horizontal: zoom leve (~10%) alternando nos cortes; zoom de ênfase limitado para os dois ficarem sempre no quadro (aproximar só de quem fala se o Pedro pedir). Vertical 9:16: seguir quem fala (deteção de caras, ex.: YuNet do OpenCV), um de cada vez com a cara grande; quando falam os dois juntos, abrir para os dois.
- Cenário padrão: luz a subir do chão atrás da mesa, azul à esquerda e roxa à direita, sem tubos de LED e sem efeito de profundidade (`montar.py` já o usa sem opções; `--leds`, `--sem-leds` e `--profundo` são os outros).
- Imagem: clarear os tons médios e corrigir o amarelo da luz da sala, sem lavar os pretos (`CLARO=0.75` é o padrão; 0 = como foi gravado).
- Som: só voz + efeitos sonoros, SEM música de fundo. Efeitos discretos por baixo da voz, alinhados às animações (whoosh na entrada do ecrã da app, pop nas frases escritas, notificação no WhatsApp, impacto no logótipo). Fonte: Artlist do Pedro (search_sfx); mostrar e pedir "sim" antes de descarregar. Voz: nivelar e limpar ruído leve.
- Legendas: sim, nos dois formatos (horizontal e vertical). Até 3 palavras, uma linha, logo abaixo do queixo de quem fala; Outfit grossa, branca, sombra leve; palavra-chave a roxo #8b5cf6; entrada rápida, sem fade de saída. Não duplicar: quando uma frase-chave animada está no ecrã, a legenda dessa frase não aparece. Vertical: dentro da área segura.
- Revisões: só no fim (versão final, nos dois formatos). Sem prévias intermédias. As etapas seguem uma de cada vez, com um "avança" curto do Pedro no chat entre elas (sem vídeo para rever). Correções pelo chat com o tempo ("no 0:32…"). Risco aceite: um erro de cortes visto só no fim obriga a refazer animações, câmara, som e legendas desse trecho.
- Nomes: prefixo `edit-` (ex.: /edit-cortes); skill mestra /editar

## Perfil
- skalla (`perfis/skalla/`): identidade, motion, câmara, cortes e som escritos a partir da entrevista, sem referências. Completar com referências e com o caderno de aprendizados.

## Fluxo aprovado
(ainda não)

## Skills escritas
- [ ] regras comuns

## Próximo passo
Fase 4: aprovar o plano do fluxo.


## Fluxo aprovado (21/12/2026)
/editar (mestra) + regras comuns → edit-iniciar → edit-preparar → edit-cortes → edit-animacoes-plano → edit-materiais → edit-animacoes → edit-camara → edit-som → edit-legendas → edit-entregar

## Skills escritas
Todas (21/12/2026), em `skills/`. Scripts ainda por escrever: nascem na Fase 6, no primeiro vídeo real (estado.py, tempo.py, render.py…).

## Próximo passo
Fase 6: Pedro põe o vídeo em `Skalla Vídeos/Conhecer` no Drive → /editar → edit-iniciar.
