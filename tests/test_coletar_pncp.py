import unittest
from unittest.mock import patch
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory

from scripts.coletar_pncp import collect, normalize


def item():
    return {
        "numeroControlePNCP": "45301264000113-1-000357/2026",
        "numeroCompra": "PE36/2026", "anoCompra": 2026, "sequencialCompra": 357,
        "modalidadeId": 6, "modalidadeNome": "Pregão - Eletrônico",
        "dataPublicacaoPncp": "2026-11-16", "dataAtualizacao": "2026-11-18",
        "objetoCompra": "Aquisição de playgrounds",
        "processo": "1234/2026", "situacaoCompraNome": "Divulgada",
        "valorTotalEstimado": 120000.5, "valorTotalHomologado": None,
        "orgaoEntidade": {"cnpj":"45301264000113", "razaoSocial":"MUNICIPIO DE MOGI-GUACU", "poderId":"E","esferaId":"M"},
        "unidadeOrgao": {"codigoIbge":3530706,"ufSigla":"SP","nomeUnidade":"Compras"},
    }


class PncpTests(unittest.TestCase):
    def test_campo_valor_nao_e_pagamento(self):
        result = normalize(item())
        self.assertEqual(result["valor_estimado"], "120000.5")
        self.assertIsNone(result["valor_homologado"])
        self.assertEqual(result["tipo"], "contratacao_publicada_pncp")
        self.assertIn("não comprova", result["alerta"])

    def test_api_retorna_data_com_hora(self):
        row = item()
        row["dataPublicacaoPncp"] = "2026-11-25T15:10:06"
        parsed = normalize(row)
        self.assertEqual(parsed["publicado_em"], "2026-11-25")

    def test_exclui_outra_cidade_e_outra_esfera(self):
        wrong = item()
        wrong["unidadeOrgao"]["codigoIbge"] = 3530607
        with self.assertRaises(ValueError):
            normalize(wrong)
        wrong = item()
        wrong["orgaoEntidade"]["esferaId"] = "F"
        self.assertIsNone(normalize(wrong))

    def test_esfera_nao_reconhecida_e_isolada(self):
        row = item()
        row["orgaoEntidade"]["esferaId"] = "N"
        self.assertIsNone(normalize(row))

    def test_poder_municipal_nao_reconhecido_e_isolado(self):
        row = item()
        row["orgaoEntidade"]["poderId"] = "X"
        self.assertIsNone(normalize(row))

    def test_paginas_consultadas_e_arquivo_gerado(self):
        with TemporaryDirectory() as tmp:
            response = {"data":[item()],"totalPaginas":1}
            with patch("scripts.coletar_pncp.request_page",return_value=response) as called:
                out = collect(date(2026, 11, 16), date(2026, 11, 20), Path(tmp)/"pncp.json")
            self.assertEqual(out["registros_na_ultima_consulta"], 1)
            self.assertEqual(out["registros"][0]["poder"], "E")
            self.assertEqual(called.call_count, 1)

    def test_esquema_incompativel_bloqueia_salvamento(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp)/"pncp.json"
            with patch("scripts.coletar_pncp.request_page",return_value={"data":{},"totalPaginas":1}):
                with self.assertRaises(ValueError):
                    collect(date(2026, 11, 16), date(2026, 11, 20),path)
            self.assertFalse(path.exists())


if __name__ == "__main__":
    unittest.main()
