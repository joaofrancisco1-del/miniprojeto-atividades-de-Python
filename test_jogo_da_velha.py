import py_compile
import unittest
from pathlib import Path

import oficial
import resto


class TestJogoDaVelha(unittest.TestCase):
    def test_vitoria_coluna_b_corrigida(self):
        # Regressao critica: linha 84 original comparava matriz[0][0] == matriz[2][1]
        tab = [
            ["O", "X", " "],
            [" ", "X", "O"],
            [" ", "X", " "],
        ]
        self.assertEqual(oficial.teste(tab, 0), 1)

    def test_todas_as_8_combinacoes_vencedoras(self):
        linhas = [
            [(0, 0), (0, 1), (0, 2)],
            [(1, 0), (1, 1), (1, 2)],
            [(2, 0), (2, 1), (2, 2)],
            [(0, 0), (1, 0), (2, 0)],
            [(0, 1), (1, 1), (2, 1)],
            [(0, 2), (1, 2), (2, 2)],
            [(0, 0), (1, 1), (2, 2)],
            [(0, 2), (1, 1), (2, 0)],
        ]
        for coords in linhas:
            tab = oficial.criar_tabuleiro()
            for r, c in coords:
                tab[r][c] = "X"
            self.assertEqual(oficial.teste(tab, 0), 1, f"Falhou vitoria em {coords}")

    def test_validacao_coordenadas_sem_crash(self):
        tab = oficial.criar_tabuleiro()
        for invalida in ["", " ", "A", "1", "9A", "AA", "11", "A4", "D1", "A10"]:
            self.assertEqual(oficial.tde("X", invalida, tab), 1, f"Deveria rejeitar {invalida!r}")
            self.assertFalse(oficial.jogada1("X", invalida, tab))

        self.assertEqual(oficial.tde("X", "b2", tab), 0)
        self.assertTrue(oficial.jogada1("X", "2B", tab))
        self.assertEqual(tab[1][1], "X")
        # Casa ocupada deve ser rejeitada
        self.assertEqual(oficial.tde("O", "B2", tab), 1)

    def test_placar_anuncia_vencedor_real_da_rodada(self):
        # Jogador 1 ja tinha 2 pontos acumulados, mas Jogador 2 venceu esta rodada
        txt_j2 = oficial.formatar_placar(2, 1, "X", "O", vencedor_rodada=2)
        self.assertIn("JOGADOR 2 VENCEU A RODADA", txt_j2)

        # Empate com placar acumulado 2 x 1 nao pode anunciar J1 como vencedor da rodada
        txt_empate = oficial.formatar_placar(2, 1, "X", "O", vencedor_rodada=0)
        self.assertIn("A RODADA EMPATOU", txt_empate)

    def test_validacao_simbolos_e_replay(self):
        self.assertFalse(oficial.validar_simbolo("")[0])
        self.assertFalse(oficial.validar_simbolo("  ")[0])
        self.assertFalse(oficial.validar_simbolo("XX")[0])
        self.assertTrue(oficial.validar_simbolo("X")[0])
        self.assertFalse(oficial.validar_simbolo("x", outro="X")[0])

        # Enter vazio nao pode sair do jogo como antes ("" in "n" == True)
        self.assertIsNone(oficial.perguntar_continuar(""))
        self.assertTrue(oficial.perguntar_continuar("S"))
        self.assertFalse(oficial.perguntar_continuar("n"))

    def test_resto_helper_e_compilacao_todos_arquivos(self):
        tab = oficial.criar_tabuleiro()
        aceita, venceu = resto.simular_turno(tab, "X", "A1")
        self.assertTrue(aceita)
        self.assertFalse(venceu)

        root = Path(__file__).resolve().parent
        for py_file in root.glob("*.py"):
            py_compile.compile(str(py_file), doraise=True)

    def test_linha_vencedora_destaque_e_painel_lateral(self):
        tab = [
            ["X", "O", " "],
            [" ", "X", "O"],
            [" ", " ", "X"],
        ]
        win = oficial.obter_linha_vencedora(tab)
        self.assertEqual(win, {(0, 0), (1, 1), (2, 2)})

        rendered = oficial.formatar_tabuleiro(
            tab,
            historico=["#1 J1(X) -> A1", "#2 J2(O) -> B1", "#5 J1(X) -> C3"],
            placar_atual=(2, 1, "X", "O"),
        )
        self.assertIn("[ X ]", rendered)
        self.assertIn("PAINEL DA PARTIDA", rendered)
        self.assertIn("#5 J1(X) -> C3", rendered)
        self.assertIn("c1", rendered)  # dica discreta de coordenada em celula vazia


if __name__ == "__main__":
    unittest.main()
