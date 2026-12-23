import unittest
import json
from pathlib import Path
from scripts.monitor_compras import atualizar, normalize, hora


class MonitorTest(unittest.TestCase):
    def test_poder_nao_indicado(self):
        r = json.loads(Path("scripts/pncp_inicial.json").read_text())
        self.assertEqual(normalize(r)["numero_compra"],"PE37/2026")
        r["orgaoEntidade"]["cnpj"]="11111111111111"
        self.assertIsNone(normalize(r))

    def test_mudancas(self):
        d = {}
        atualizar(d,dict(id="a",fim="2026-12-23",valor_estimado="10"))
        atualizar(d,dict(id="a",fim="2027-01-01",valor_estimado="10"))
        atualizar(d,dict(id="a",fim="2027-01-01",valor_estimado="10"))
        self.assertEqual(len(d["a"]["mudancas"]),1)
        self.assertEqual(d["a"]["mudancas"][0]["antes"],"2026-12-23")
        self.assertEqual(hora("2027-01-19T09:00:00"),"2027-01-19T09:00:00-03:00")
