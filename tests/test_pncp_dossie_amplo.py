import unittest

from scripts.pncp_dossie import validate, render


def completo():
    return {
        "schema": 1,
        "status": "catalogo_municipal_experimental",
        "fonte": "https://pncp.gov.br/api/consulta/v1/contratacoes/publicacao",
        "municipio_ibge": 3530706,
        "modalidades_consultadas": list(range(1, 14)),
        "registros": [{
            "id": "59015438000196-1-000010/2026",
            "tipo": "contratacao_publicada_pncp",
            "municipio_ibge_unidade": 3530706,
            "poder": "E",
            "publicado_em": "2026-12-10",
            "orgao": "Hospital Municipal",
            "objeto": "Aquisição de materiais",
            "url_documental": "https://pncp.gov.br/app/editais/59015438000196/2026/10",
        }],
    }


class TestDossiePncPAuditado(unittest.TestCase):
    def test_catalogo_amplo_substitui_piloto(self):
        rows = validate(completo())
        out = render(rows, "2026-12-01", "2026-12-31", str)
        self.assertIn("contratações municipais", out)
        self.assertIn("Aquisição de materiais", out)
        self.assertNotIn("Somente modalidade 6", out)

    def test_rejeita_coleta_sem_modalidades_completas(self):
        source = completo()
        source["modalidades_consultadas"] = [6]
        with self.assertRaises(ValueError):
            validate(source)


if __name__ == "__main__":
    unittest.main()
