"""Script demonstrativo / smoke test do Jogo da Velha (corrigido a partir do prototipo original).

O prototipo original continha erros de sintaxe (linhas 88, 91 e 123) e duplicacao
de condicoes no placar. Esta versao executa uma partida simulada usando `oficial.py`.
"""

from __future__ import annotations

import oficial


def executar_demonstracao() -> int:
    """Simula uma partida completa com vitoria na coluna B e valida o estado final."""
    matriz = oficial.criar_tabuleiro()
    sequencia = [
        ("X", "B1"),
        ("O", "A1"),
        ("X", "B2"),
        ("O", "C3"),
        ("X", "B3"),
    ]
    vencedor = 0
    for simbolo, jogada in sequencia:
        assert oficial.tde(simbolo, jogada, matriz) == 0, f"Jogada valida rejeitada: {jogada}"
        oficial.jogada1(simbolo, jogada, matriz)
        if oficial.teste(matriz, 0) != 0:
            vencedor = 1 if simbolo == "X" else 2
            break

    oficial.resultado(matriz)
    oficial.placar(1 if vencedor == 1 else 0, 1 if vencedor == 2 else 0, "X", "O", vencedor_rodada=vencedor)
    return vencedor


if __name__ == "__main__":
    v = executar_demonstracao()
    assert v == 1
