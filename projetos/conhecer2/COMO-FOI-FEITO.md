# conhecer2: receita do vídeo (estilo aprovado pelo Pedro na amostra)
1. Base: cortes em imagens inteiras a partir do 4K, 1080p, com a voz tratada (-14 LUFS).
2. Recorte: `recortar.py` (resnet50, downsample 0.375), em duas metades ao mesmo tempo com 2 threads cada.
3. Cenas: `motion/video.html` + `motion/cenas.js`. Os tempos escrevem-se na gravação e `s()` converte-os.
4. Legendas: `scripts/legendas_frases.py` (não deixa "de", "a", "que" pendurados no fim).
5. Captura: `node video.js <h|v> cfg.json <pasta> 2`. Som: `scripts/video_som.py`.
6. Montagem: `scripts/video.py <pasta> <h|v> <saida> 3`, em blocos de 100 imagens; retoma se parar.

Regras do estilo: título gigante atrás dos dois; frase curta em serifa por cima; um objeto 3D por ideia;
a luz do cenário baixa no problema e acende na solução. Na horizontal, o que fica à direita tem de começar
depois de x=1460 (cabelo da Mariana) e, abaixo de y=550, só há espaço livre à esquerda (x<390).

## Cabelo da Mariana (v02)
O recorte automático deixa uma mancha lisa no cabelo comprido. `scripts/parede.py` reconstrói a parede sem pessoas
(câmara parada) e `scripts/cabelo.py` calcula o recorte fio a fio; `video.py` usa-o se existir `parede.npz`.
`scripts/cor_chave.py` corrige a imagem com cores manchadas que o telemóvel grava de 120 em 120 imagens.
Fazer os dois passos SEMPRE antes da primeira montagem. `VER=v02_` separa os blocos de cada versão.
