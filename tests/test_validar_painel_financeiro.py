import copy
import unittest
from datetime import datetime
from zoneinfo import ZoneInfo

from scripts.validar_painel_financeiro import validate, ORGANIZATIONS, KINDS


def sample(months=3):
    groups = []
    types = {kind: 0 for kind in KINDS}
    for month in range(1, months + 1):
        for org in ORGANIZATIONS:
            for kind in KINDS:
                groups.append({
                    "mes": month, "orgao": org, "tipo_original": kind,
                    "quantidade_linhas": 2, "valor_somado_reais": "100.25",
                })
                types[kind] += 2
    return {
        "schema": 1, "status": "experimental_nao_publicar",
        "municipio": "Mogi Guaçu", "exercicio": 2026,
        "fonte": "https://transparencia.tce.sp.gov.br/sites/default/files/csv/despesas-mogi-guacu-2026.zip",
        "sha256_zip": "a" * 64, "agregados": groups,
        "quantidade_registros": len(groups) * 2, "tipos_originais_tce": types,
    }


class TestPublicacaoFinanceira(unittest.TestCase):
    def setUp(self):
        self.now = datetime(2026, 12, 15, 12, tzinfo=ZoneInfo("America/Sao_Paulo"))

    def test_publicacao_separa_hospital_e_prefeitura(self):
        data = sample()
        data["agregados"][0]["valor_somado_reais"] = "1000.25"
        result = validate(data, now=self.now)
        self.assertEqual(result["ultimo_mes"], 3)
        self.assertEqual(set(result["orgaos"]), {"prefeitura", "hospital-municipal"})
        self.assertEqual(result["orgaos"]["hospital-municipal"]["eventos"]["Valor Pago"]["valor_reais"], "300.75")
        self.assertEqual(result["orgaos"]["prefeitura"]["eventos"]["Valor Pago"]["valor_reais"], "300.75")
        self.assertNotIn("Anulação", result["orgaos"]["prefeitura"]["eventos"])

    def test_exercicio_2027_validado_separadamente(self):
        source = sample(months=1)
        source["exercicio"] = 2027
        source["fonte"] = source["fonte"].replace("2026.zip", "2027.zip")
        valid = validate(
            source,
            now=datetime(2027, 1, 15, tzinfo=ZoneInfo("America/Sao_Paulo")),
            year=2027,
        )
        self.assertEqual(valid["ano"], 2027)
        self.assertTrue(valid["fonte"].endswith("2027.zip"))

    def test_impede_dados_2026_serem_publicados_como_2027(self):
        with self.assertRaisesRegex(ValueError, "Origem"):
            validate(
                sample(months=1),
                now=datetime(2027, 1, 15, tzinfo=ZoneInfo("America/Sao_Paulo")),
                year=2027,
            )

    def test_contagem_divergente_bloqueia(self):
        data = sample()
        data["quantidade_registros"] += 1
        with self.assertRaisesRegex(ValueError, "Contagens"):
            validate(data, now=self.now)

    def test_orgao_nao_identificado_bloqueia(self):
        data = sample()
        data["agregados"][0]["orgao"] = "OUTRO"
        with self.assertRaises(ValueError):
            validate(data, now=self.now)

    def test_mes_sem_tipo_nao_vira_zero(self):
        data = sample()
        data["agregados"] = [x for x in data["agregados"] if not (
            x["mes"] == 2 and x["orgao"] == "HOSPITAL MUNICIPAL DR. TABAJARA RAMOS"
            and x["tipo_original"] == "Valor Pago"
        )]
        data["quantidade_registros"] -= 2
        data["tipos_originais_tce"]["Valor Pago"] -= 2
        with self.assertRaisesRegex(ValueError, "Cobertura parcial"):
            validate(data, now=self.now)

    def test_grupo_repetido_bloqueia(self):
        data = sample()
        data["agregados"].append(copy.deepcopy(data["agregados"][0]))
        data["quantidade_registros"] += 2
        data["tipos_originais_tce"]["Empenhado"] += 2
        with self.assertRaisesRegex(ValueError, "duplicado"):
            validate(data, now=self.now)

    def test_regressao_de_competencia_bloqueia(self):
        old = validate(sample(months=4), now=self.now)
        with self.assertRaisesRegex(ValueError, "Regressão"):
            validate(sample(months=3), previous=old, now=self.now)

    def test_correcao_de_meses_antigos_e_permitida(self):
        old = validate(sample(months=3), now=self.now)
        newer = sample(months=3)
        newer["sha256_zip"] = "b" * 64
        newer["agregados"][6]["valor_somado_reais"] = "110.25"
        result = validate(newer, previous=old, now=self.now)
        self.assertEqual(result["sha256_zip"], "b" * 64)

    def test_registro_do_futuro_bloqueia(self):
        with self.assertRaisesRegex(ValueError, "futura"):
            validate(sample(months=12), now=datetime(2026, 10, 5, tzinfo=ZoneInfo("America/Sao_Paulo")))

    def test_fase_negativa_requer_revisao(self):
        data = sample()
        data["agregados"][0]["valor_somado_reais"] = "-100.25"
        with self.assertRaisesRegex(ValueError, "negativa"):
            validate(data, now=self.now)


if __name__ == "__main__":
    unittest.main()
