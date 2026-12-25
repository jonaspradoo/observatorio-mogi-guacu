import unittest
from datetime import date
from scripts.coletar_mogi_mirim import consolidar,pendentes
class CoberturaMirim(unittest.TestCase):
    def test_janelas_unem_somente_datas_contiguas(self):
        self.assertEqual(consolidar([{"inicio":"2026-11-25","fim":"2026-12-24"},{"inicio":"2026-11-01","fim":"2026-11-30"},{"inicio":"2026-09-01","fim":"2026-09-30"}]),[{"inicio":"2026-09-01","fim":"2026-09-30"},{"inicio":"2026-11-01","fim":"2026-12-24"}])
    def test_prioriza_mes_fechado_faltante(self):
        result=list(pendentes([{"inicio":"2026-11-01","fim":"2026-12-24"}],date(2026,12,24)))
        self.assertEqual(result[0],(date(2026,10,1),date(2026,10,31)))
        self.assertEqual(len(result),10)
    def test_rejeita_ano_diferente(self):
        with self.assertRaises(ValueError):consolidar([{"inicio":"2025-12-01","fim":"2026-01-31"}])
