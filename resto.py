"""Rascunho auxiliar do Jogo da Velha — corrigido para sintaxe Python valida.

O arquivo original possuia erros de sintaxe (`input(1a)` na linha 4 e
`luiz[][]` na linha 6) que impediam a compilacao e a indexacao AST no Graphify.
Este modulo reutiliza as funcoes validadas de `oficial.py`.
"""

from __future__ import annotations

from oficial import criar_tabuleiro, jogada1, resultado, tde, teste


def simular_turno(matriz: list[list[str]], simbolo: str, coordenada: str) -> tuple[bool, bool]:
    """Executa um turno seguro e retorna (jogada_aceita, venceu)."""
    if tde(simbolo, coordenada, matriz) != 0:
        return False, False
    jogada1(simbolo, coordenada, matriz)
    return True, teste(matriz, 0) != 0


if __name__ == "__main__":
    tab = criar_tabuleiro()
    aceita, venceu = simular_turno(tab, "X", "A1")
    resultado(tab)
    print(f"Jogada aceita={aceita} | Venceu={venceu}")
