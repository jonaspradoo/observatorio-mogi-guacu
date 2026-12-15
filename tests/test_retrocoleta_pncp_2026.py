import unittest
from datetime import date
from scripts.retrocoleta_pncp_2026 import month_to_fetch


class RetrocoletaTests(unittest.TestCase):
    def test_inicia_pelo_ultimo_mes_fechado(self):
        progress = {"schema": 1, "ano": 2026, "meses_concluidos": []}
        self.assertEqual(month_to_fetch(progress, date(2026, 12, 15)), 11)

    def test_nao_reconsulta_mes_concluido(self):
        progress = {"schema": 1, "ano": 2026, "meses_concluidos": [11, 10]}
        self.assertEqual(month_to_fetch(progress, date(2026, 12, 15)), 9)

    def test_completo_nao_faz_consulta(self):
        progress = {"schema": 1, "ano": 2026, "meses_concluidos": list(range(1, 13))}
        self.assertIsNone(month_to_fetch(progress, date(2027, 1, 1)))

    def test_duplos_e_mes_invalidos_bloqueiam(self):
        with self.assertRaises(ValueError):
            month_to_fetch({"schema": 1, "ano": 2026, "meses_concluidos": [11, 11]}, date(2026, 12, 15))
        with self.assertRaises(ValueError):
            month_to_fetch({"schema": 1, "ano": 2026, "meses_concluidos": [0]}, date(2026, 12, 15))


if __name__ == "__main__":
    unittest.main()
