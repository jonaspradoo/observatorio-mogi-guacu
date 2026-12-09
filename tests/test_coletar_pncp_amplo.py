import tempfile
import unittest
from datetime import date
from pathlib import Path
from unittest.mock import patch

from scripts.coletar_pncp_amplo import collect_all
def item():
    return {
        "numeroControlePNCP": "45301264000113-1-000357/2026",
        "numeroCompra": "PE36/2026", "anoCompra": 2026, "sequencialCompra": 357,
        "modalidadeId": 6, "modalidadeNome": "Pregão - Eletrônico",
        "dataPublicacaoPncp": "2026-11-16", "dataAtualizacao": "2026-11-18",
        "objetoCompra": "Aquisição de playgrounds", "processo": "1234/2026",
        "situacaoCompraNome": "Divulgada", "valorTotalEstimado": 100.0,
        "valorTotalHomologado": None,
        "orgaoEntidade": {"cnpj": "45301264000113", "razaoSocial": "PREFEITURA MUNICIPAL",
                         "poderId": "E", "esferaId": "M"},
        "unidadeOrgao": {"codigoIbge": 3530706, "ufSigla": "SP", "nomeUnidade": "Compras"},
    }



class ColetorAmploTests(unittest.TestCase):
    def test_todas_as_modalidades_e_orgaos_distintos(self):
        def result(start, end, page, modalidade):
            if modalidade == 6:
                row = item()
                return {"data": [row], "totalPaginas": 1}
            if modalidade == 8:
                row = item()
                row["modalidadeId"] = 8
                row["numeroControlePNCP"] = "59015438000196-1-000168/2026"
                row["orgaoEntidade"]["cnpj"] = "59015438000196"
                row["orgaoEntidade"]["razaoSocial"] = "HOSPITAL MUNICIPAL"
                return {"data": [row], "totalPaginas": 1}
            if modalidade == 9:
                row = item()
                row["modalidadeId"] = 9
                row["orgaoEntidade"]["esferaId"] = "F"
                return {"data": [row], "totalPaginas": 1}
            return {"data": [], "totalPaginas": 0}
        with tempfile.TemporaryDirectory() as tmp:
            with patch("scripts.coletar_pncp_amplo.request_page", side_effect=result) as req:
                out = collect_all(date(2026, 11, 16), date(2026, 11, 20), Path(tmp)/"records.json")
        self.assertEqual(req.call_count, 13)
        self.assertEqual(out["registros_ultima_consulta"], 2)
        self.assertEqual(len(out["orgaos_encontrados"]), 2)
        self.assertEqual(out["consulta_por_modalidade"][8]["registros_outras_esferas"], 1)

    def test_nao_persiste_resultado_parcial_em_falha(self):
        def broken(start, end, page, modalidade):
            if modalidade == 9:
                raise RuntimeError("API temporariamente indisponível")
            return {"data": [], "totalPaginas": 0}
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"records.json"
            with patch("scripts.coletar_pncp_amplo.request_page", side_effect=broken):
                with self.assertRaises(RuntimeError):
                    collect_all(date(2026, 11, 16), date(2026, 11, 20), path)
            self.assertFalse(path.exists())


if __name__ == "__main__":
    unittest.main()
