import copy
import unittest

from scripts.publicar_contratacoes_pncp import normalize, SOURCE


def fixture():
    item = {
        "id": "59015438000196-1-000171/2026",
        "tipo": "contratacao_publicada_pncp",
        "municipio_ibge_unidade": 3530706, "poder": "E",
        "cnpj_orgao": "59015438000196", "orgao": "HOSPITAL MUNICIPAL DR. TABAJARA RAMOS",
        "modalidade_id": 6, "modalidade": "Pregão - Eletrônico",
        "situacao_informada": "Divulgada no PNCP", "publicado_em": "2026-11-25",
        "objeto": "Aquisição de medicamentos", "valor_estimado": "0.0",
        "valor_homologado": None,
        "url_documental": "https://pncp.gov.br/app/editais/59015438000196/2026/171",
    }
    outside = copy.deepcopy(item)
    outside.update(id="46255196000166-1-000042/2026", cnpj_orgao="46255196000166",
                   url_documental="https://pncp.gov.br/app/editais/46255196000166/2026/42")
    return {
        "schema": 1, "status": "catalogo_municipal_experimental",
        "fonte": SOURCE, "municipio_ibge": 3530706,
        "modalidades_consultadas": list(range(1, 14)),
        "janela_ultima_consulta": {"inicio": "2026-11-20", "fim": "2026-11-30"},
        "registros": [item, outside], "total_registros_historico": 2,
    }


class Tests(unittest.TestCase):
    def test_organiza_por_cnpj_sem_atribuir_samae_a_prefeitura(self):
        data = normalize(fixture())
        self.assertEqual(len(data["orgaos"]["hospital-municipal"]), 1)
        self.assertEqual(data["orgaos"]["prefeitura"], [])
        self.assertEqual(data["orgaos"]["hospital-municipal"][0]["valor_estimado"], "0.0")

    def test_controle_pncp_com_digito_variavel(self):
        data = fixture()
        data["registros"][0]["id"] = "59015438000196-2-000171/2026"
        self.assertEqual(len(normalize(data)["orgaos"]["hospital-municipal"]), 1)

    def test_ano_do_controle_pode_ser_anterior_a_publicacao(self):
        data = fixture()
        data["registros"][0]["id"] = "59015438000196-1-000171/2025"
        data["registros"][0]["url_documental"] = "https://pncp.gov.br/app/editais/59015438000196/2025/171"
        self.assertEqual(len(normalize(data)["orgaos"]["hospital-municipal"]), 1)

    def test_ano_do_link_deve_corresponder_ao_controle(self):
        data = fixture()
        data["registros"][0]["id"] = "59015438000196-1-000171/2025"
        with self.assertRaisesRegex(ValueError, "Link documental"):
            normalize(data)

    def test_publicacao_2027_em_pasta_separada(self):
        data = fixture()
        data["ano_publicacao"] = 2027
        data["janela_ultima_consulta"] = {"inicio": "2027-01-01", "fim": "2027-01-15"}
        for row in data["registros"]:
            row["publicado_em"] = "2027-01-10"
        report = normalize(data)
        self.assertEqual(report["ano"], 2027)
        self.assertEqual(len(report["orgaos"]["hospital-municipal"]), 1)

    def test_impede_catalogo_com_anos_misturados(self):
        data = fixture()
        data["ano_publicacao"] = 2027
        with self.assertRaises(ValueError):
            normalize(data)

    def test_outro_ano_rejeitado(self):
        data = fixture()
        data["registros"][0]["publicado_em"] = "2025-11-25"
        with self.assertRaises(ValueError):
            normalize(data)

    def test_url_de_outro_cnpj_rejeitada(self):
        data = fixture()
        data["registros"][0]["url_documental"] = "https://pncp.gov.br/app/editais/45301264000113/2026/171"
        with self.assertRaises(ValueError):
            normalize(data)

    def test_retorno_incompleto_nao_e_publicado(self):
        data = fixture()
        data["modalidades_consultadas"] = [6]
        with self.assertRaises(ValueError):
            normalize(data)

    def test_identificador_duplicado_rejeitado(self):
        data = fixture()
        data["registros"].append(copy.deepcopy(data["registros"][0]))
        data["total_registros_historico"] = 3
        with self.assertRaises(ValueError):
            normalize(data)


if __name__ == "__main__":
    unittest.main()
