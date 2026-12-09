import unittest
from datetime import datetime
from zoneinfo import ZoneInfo

from scripts.monitor_fontes import monitor, extract_tce_update, TCE_PANEL


def finance(month=10, digest="a" * 64):
    return {
        "schema": 1, "exercicio": 2026, "status": "experimental_nao_publicar",
        "fonte": "https://transparencia.tce.sp.gov.br/sites/default/files/csv/despesas-mogi-guacu-2026.zip",
        "sha256_zip": digest, "agregados": [{"mes": i} for i in range(1, month+1)]
    }


class MonitorTests(unittest.TestCase):
    def setUp(self):
        self.today = datetime(2026, 12, 8, 19, 0, tzinfo=ZoneInfo("America/Sao_Paulo"))
        self.meta = {"url": TCE_PANEL, "data_atualizacao_exibida": "2026-11-26", "observacao": None}

    def test_coleta_data_exibida_no_portal(self):
        html = "<table><tr><td>Despesa Detalhada</td><td>26/11/2026</td><td>5,55 MB</td></tr></table>"
        self.assertEqual(extract_tce_update(html), "2026-11-26")
        self.assertIsNone(extract_tce_update("<div>Despesa Detalhada indisponível</div>"))

    def test_ultimo_mes_nao_significa_atraso(self):
        result = monitor(finance(), {}, self.today, self.meta)
        obs = result["ultima_consulta"]
        self.assertEqual(obs["arquivo_tce"]["ultimo_mes_com_registros"], 10)
        self.assertIsNone(obs["arquivo_tce"]["mudou_desde_ultima_consulta"])
        self.assertNotIn("irregular", str(obs))

    def test_detecta_mudanca_por_hash(self):
        old = monitor(finance(digest="a"*64), {}, self.today, self.meta)
        next_day = self.today.replace(day=9)
        new = monitor(finance(digest="b"*64), old, next_day, self.meta)
        self.assertTrue(new["ultima_consulta"]["arquivo_tce"]["mudou_desde_ultima_consulta"])
        self.assertEqual(len(new["observacoes"]), 2)

    def test_mes_sem_contiguidade_rejeitado(self):
        fake = finance()
        fake["agregados"] = [{"mes": 1}, {"mes": 3}]
        with self.assertRaises(ValueError):
            monitor(fake, {}, self.today, self.meta)

    def test_data_futura_rejeitada(self):
        with self.assertRaises(ValueError):
            monitor(finance(), {}, self.today, {"data_atualizacao_exibida": "2027-01-01"})


if __name__ == "__main__":
    unittest.main()
