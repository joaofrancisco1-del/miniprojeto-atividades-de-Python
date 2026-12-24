"""Jogo da Velha (Terminal Workbench Edition) — arena Unicode 2 painéis.

Equipe original: Joao Lucas, Luiz Neto.
Melhorias estruturais e correcoes:
- Vitoria da coluna B (matriz[0][1] == matriz[1][1] == matriz[2][1]).
- Validacao robusta de coordenadas (A1..C3 ou 1A..3C, sem IndexError/TypeError).
- Validacao de simbolos de 1 caractere distintos e nao vazios.
- Arena Unicode espaçosa com dicas sutis a1..c3 e destaque [ X ] na trinca vencedora.
- Painel lateral integrado com placar acumulado e historico cronologico de lances.
- Atualizacao limpa em tela cheia quando executado em terminal TTY.
"""

from __future__ import annotations

import sys

COLUNAS = {"a": 0, "b": 1, "c": 2}
LINHAS = {"1": 0, "2": 1, "3": 2}
NOMES_COLUNAS = ("A", "B", "C")

COMBINACOES_VENCEDORAS: tuple[tuple[tuple[int, int], tuple[int, int], tuple[int, int]], ...] = (
    # Linhas
    ((0, 0), (0, 1), (0, 2)),
    ((1, 0), (1, 1), (1, 2)),
    ((2, 0), (2, 1), (2, 2)),
    # Colunas (inclui correcao da coluna B: (0,1), (1,1), (2,1))
    ((0, 0), (1, 0), (2, 0)),
    ((0, 1), (1, 1), (2, 1)),
    ((0, 2), (1, 2), (2, 2)),
    # Diagonais
    ((0, 0), (1, 1), (2, 2)),
    ((0, 2), (1, 1), (2, 0)),
)


def criar_tabuleiro() -> list[list[str]]:
    return [[" ", " ", " "] for _ in range(3)]


def parse_jogada(jogada: str) -> tuple[int, int] | None:
    """Converte 'A1', '1A', 'b2', '3c' em (linha, coluna) ou None se invalida."""
    if not isinstance(jogada, str):
        return None
    limpa = jogada.strip().lower()
    if len(limpa) != 2:
        return None
    c1, c2 = limpa[0], limpa[1]
    if c1 in COLUNAS and c2 in LINHAS:
        return LINHAS[c2], COLUNAS[c1]
    if c1 in LINHAS and c2 in COLUNAS:
        return LINHAS[c1], COLUNAS[c2]
    return None


def validar_simbolo(simbolo: str, outro: str = "") -> tuple[bool, str]:
    """Garante simbolo de exatamente 1 caractere visivel e distinto do adversario."""
    if not isinstance(simbolo, str):
        return False, "Digite um caractere valido."
    s = simbolo.strip()
    if len(s) != 1 or s.isspace():
        return False, "O simbolo deve ter exatamente 1 caractere visivel (ex.: X ou O)."
    if outro and s.lower() == outro.strip().lower():
        return False, "Escolha um simbolo diferente do Jogador 1."
    return True, s


def tde(a: str, b: str, matriz: list[list[str]]) -> int:
    """Mantem contrato original: retorna 0 se a jogada for valida, 1 caso contrario."""
    _ = a
    coord = parse_jogada(b)
    if coord is None:
        return 1
    i, j = coord
    if matriz[i][j] != " ":
        return 1
    return 0


def jogada1(a: str, b: str, matriz: list[list[str]]) -> bool:
    """Aplica a jogada na matriz se for valida e a casa estiver vazia."""
    coord = parse_jogada(b)
    if coord is None:
        return False
    i, j = coord
    if matriz[i][j] == " ":
        matriz[i][j] = a
        return True
    return False


def obter_linha_vencedora(matriz: list[list[str]]) -> set[tuple[int, int]]:
    """Retorna o conjunto com as 3 coordenadas vencedoras ou conjunto vazio."""
    for c1, c2, c3 in COMBINACOES_VENCEDORAS:
        v = matriz[c1[0]][c1[1]]
        if v != " " and v == matriz[c2[0]][c2[1]] == matriz[c3[0]][c3[1]]:
            return {c1, c2, c3}
    return set()


def _formatar_celula(val: str, r: int, c: int, destaque: set[tuple[int, int]]) -> str:
    if val == " ":
        hint = f"{NOMES_COLUNAS[c].lower()}{r + 1}"
        return f"  {hint}   "
    if (r, c) in destaque:
        return f" [ {val} ] "
    return f"   {val}   "


def formatar_tabuleiro(
    matriz: list[list[str]],
    destaque: set[tuple[int, int]] | None = None,
    historico: list[str] | None = None,
    placar_atual: tuple[int, int, str, str] | None = None,
) -> str:
    """Renderiza arena Unicode espacosa 3x3 lado a lado com painel da partida."""
    win_cells = destaque if destaque is not None else obter_linha_vencedora(matriz)

    esq: list[str] = [
        "        A       B       C   ",
        "    ┌───────┬───────┬───────┐",
    ]
    for i in range(3):
        c0 = _formatar_celula(matriz[i][0], i, 0, win_cells)
        c1 = _formatar_celula(matriz[i][1], i, 1, win_cells)
        c2 = _formatar_celula(matriz[i][2], i, 2, win_cells)
        esq.append("    │       │       │       │")
        esq.append(f"  {i + 1} │{c0}│{c1}│{c2}│")
        esq.append("    │       │       │       │")
        if i < 2:
            esq.append("    ├───────┼───────┼───────┤")
    esq.append("    └───────┴───────┴───────┘")

    # Painel lateral integrado (Placar + Historico de lances)
    larg = 28
    dir_panel: list[str] = [
        f"┌{'─' * larg}┐",
        f"│{'PAINEL DA PARTIDA'.center(larg)}│",
        f"├{'─' * larg}┤",
    ]
    if placar_atual is not None:
        p1, p2, s1, s2 = placar_atual
        resumo = f"J1 ({s1}): {p1}  x  {p2} :({s2}) J2"
    else:
        resumo = "Coordenadas: A1..C3"
    dir_panel.append(f"│{resumo.center(larg)}│")
    dir_panel.append(f"├{'─' * larg}┤")
    dir_panel.append(f"│{'Historico de lances'.center(larg)}│")

    lances = list(historico or [])
    visiveis = lances[-6:] if lances else ["(aguardando jogada)"]
    for idx in range(6):
        texto = visiveis[idx] if idx < len(visiveis) else ""
        if len(texto) > larg - 2:
            texto = texto[: larg - 5] + "..."
        dir_panel.append(f"│ {texto.ljust(larg - 2)} │")

    estado_txt = "TRINCA VENCEDORA [ ]" if win_cells else "Use A1..C3 ou 1A..3C"
    dir_panel.append(f"├{'─' * larg}┤")
    dir_panel.append(f"│{estado_txt.center(larg)}│")
    dir_panel.append(f"└{'─' * larg}┘")

    total = max(len(esq), len(dir_panel))
    esq_w = len(esq[1])
    linhas_finais: list[str] = []
    for idx in range(total):
        l_txt = esq[idx].ljust(esq_w) if idx < len(esq) else " " * esq_w
        r_txt = dir_panel[idx] if idx < len(dir_panel) else ""
        linhas_finais.append(f"{l_txt}   {r_txt}".rstrip())
    return "\n".join(linhas_finais)


def resultado(
    matriz: list[list[str]],
    destaque: set[tuple[int, int]] | None = None,
    historico: list[str] | None = None,
    placar_atual: tuple[int, int, str, str] | None = None,
) -> None:
    print(formatar_tabuleiro(matriz, destaque=destaque, historico=historico, placar_atual=placar_atual))


def teste(matriz: list[list[str]], b: int = 0) -> int:
    """Verifica todas as 8 combinacoes vencedoras (3 linhas, 3 colunas, 2 diagonais)."""
    return b + 1 if obter_linha_vencedora(matriz) else b


def formatar_placar(
    x: int,
    z: int,
    c: str,
    d: str,
    vencedor_rodada: int = 0,
) -> str:
    """Formata o resultado da rodada atual e o placar acumulado."""
    if vencedor_rodada == 1:
        titulo = "JOGADOR 1 VENCEU A RODADA"
    elif vencedor_rodada == 2:
        titulo = "JOGADOR 2 VENCEU A RODADA"
    else:
        titulo = "A RODADA EMPATOU"

    linha_placar = f"J1 ({c}): {x}  x  {z} :({d}) J2"
    largura = max(len(titulo), len(linha_placar), 32) + 4
    borda = "─" * largura
    return "\n".join(
        [
            f"┌{borda}┐",
            f"│{titulo.center(largura)}│",
            f"├{borda}┤",
            f"│{'PLACAR ACUMULADO'.center(largura)}│",
            f"│{linha_placar.center(largura)}│",
            f"└{borda}┘",
        ]
    )


def placar(x: int, z: int, c: str, d: str, vencedor_rodada: int = 0) -> None:
    print(formatar_placar(x, z, c, d, vencedor_rodada=vencedor_rodada))


def perguntar_continuar(resp: str) -> bool | None:
    """Retorna True para continuar ('s'), False para sair ('n'), None se invalido."""
    limpa = resp.strip().lower()
    if limpa in ("s", "sim"):
        return True
    if limpa in ("n", "nao", "não"):
        return False
    return None


def _limpar_tela_se_tty() -> None:
    if sys.stdout.isatty():
        sys.stdout.write("\033[2J\033[H")
        sys.stdout.flush()


def _cabecalho() -> None:
    print("╔════════════════════════════════════════════════════════════╗")
    print("║        JOGO DA VELHA — ARENA TUI & HISTORICO DE LANCES     ║")
    print("╚════════════════════════════════════════════════════════════╝")


def main() -> None:
    _limpar_tela_se_tty()
    _cabecalho()

    pont1 = 0
    pont2 = 0
    matriz = criar_tabuleiro()
    resultado(matriz)

    while True:
        print()
        while True:
            ok1, res1 = validar_simbolo(input("Simbolo do Jogador 1 (1 caractere, ex. X): "))
            if ok1:
                a1 = res1
                break
            print(f"[!] {res1}")

        while True:
            ok2, res2 = validar_simbolo(input("Simbolo do Jogador 2 (1 caractere, ex. O): "), outro=a1)
            if ok2:
                a2 = res2
                break
            print(f"[!] {res2}")

        historico_rodada: list[str] = []
        vencedor_rodada = 0

        for turno in range(1, 10):
            jogador = 1 if turno % 2 != 0 else 2
            simbolo = a1 if jogador == 1 else a2

            _limpar_tela_se_tty()
            _cabecalho()
            resultado(matriz, historico=historico_rodada, placar_atual=(pont1, pont2, a1, a2))

            while True:
                pos = input(f"\nTurno #{turno} — Jogador {jogador} ({simbolo}) [ex. B2]: ")
                if tde(simbolo, pos, matriz) == 0:
                    break
                print("[!] Jogada invalida ou casa ja ocupada. Use A1..C3.")

            coord = parse_jogada(pos)
            jogada1(simbolo, pos, matriz)
            if coord is not None:
                etiqueta = f"{NOMES_COLUNAS[coord[1]]}{coord[0] + 1}"
                historico_rodada.append(f"#{turno} J{jogador}({simbolo}) -> {etiqueta}")

            if teste(matriz, 0) != 0:
                vencedor_rodada = jogador
                if jogador == 1:
                    pont1 += 1
                else:
                    pont2 += 1
                break

        _limpar_tela_se_tty()
        _cabecalho()
        resultado(matriz, historico=historico_rodada, placar_atual=(pont1, pont2, a1, a2))
        print()
        placar(pont1, pont2, a1, a2, vencedor_rodada=vencedor_rodada)
        print()

        while True:
            decisao = perguntar_continuar(input("Quer continuar jogando? (S/N): "))
            if decisao is not None:
                break
            print("[!] Responda com S para continuar ou N para sair.")

        if not decisao:
            break
        matriz = criar_tabuleiro()


if __name__ == "__main__":
    main()
