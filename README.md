# Jogo da Velha em Python (Terminal)

Miniprojeto em Python para dois jogadores no terminal, com validação de coordenadas, destaque da trinca vencedora, placar acumulado e histórico cronológico de lances em painel lateral.

## Recursos

- Entrada de coordenadas flexível (`A1` a `C3` ou `1A` a `3C`), sem quebra em entradas inválidas ou fora do intervalo.
- Validação de símbolos distintos de 1 caractere para cada jogador.
- Verificação das 8 combinações vencedoras (linhas, colunas e diagonais) e detecção de empate.
- Tabuleiro em texto com indicação das casas livres, destaque `[ X ]` na combinação vencedora e atualização de tela em terminais TTY.

## Como executar

Requer Python 3.10+.

```bash
python3 oficial.py
```

## Testes

```bash
python3 -m unittest discover -v
```

## Arquivos

```text
.
├── oficial.py                 # Loop principal, renderização do tabuleiro e regras do jogo
├── resto.py                   # Funções auxiliares do exercício original
├── test_jogo_da_velha.py      # 7 testes unitários (vitórias, coordenadas, símbolos, placar)
└── testes - jogo da velha.py  # Rascunho inicial de testes da disciplina
```
