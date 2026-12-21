# skalla-edicao

Fluxo de edição de vídeo do Skalla com o Claude Code.

- `montagem.md` — o caderno da montagem: decisões e em que fase está.
- `skills/` — as skills. `fluxo-de-edicao` é a skill que monta o fluxo (licença MIT, de LuizFLB a partir do trabalho de Lucas Leite; ver `skills/fluxo-de-edicao/LICENSE`). As skills próprias do fluxo vão ficar aqui também.

## Numa sessão nova
Copiar as skills para a pasta de skills do Claude Code:

```bash
mkdir -p ~/.claude/skills && cp -r skills/* ~/.claude/skills/
```

Depois escrever `/fluxo-de-edicao` para continuar a montagem (ou a skill mestra, quando existir).

## Regras
- Este repositório é público: nada de dados privados (números de telefone, códigos, chaves).
- Os vídeos ficam no Google Drive, nunca aqui.
