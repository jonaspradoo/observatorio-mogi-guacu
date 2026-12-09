import unittest
from decimal import Decimal

from scripts.comparar_financeiro import comparison, verify_year, build_comparisons, PREFEITURA, ORGANS


def fixture(year, months):
    groups = []
    for month in range(1, months + 1):
        for org in sorted(ORGANS):
            for kind in ("Empenhado", "Valor Liquidado", "Valor Pago"):
                groups.append({"mes": month, "orgao": org, "tipo_original": kind,
                               "quantidade_linhas": 1, "valor_somado_reais":
                                   f"{Decimal(year - 2020) * 100:.2f}"})
    return {
        "schema": 1, "status": "experimental_nao_publicar", "exercicio": year,
        "fonte": f"https://transparencia.tce.sp.gov.br/sites/default/files/csv/despesas-mogi-guacu-{year}.zip",
        "sha256_zip": "a"*64, "quantidade_registros": len(groups), "agregados": groups
    }


class ComparativoTests(unittest.TestCase):
    def test_compara_12_meses_fechados_e_10_meses_2026(self):
        result = build_comparisons({2024: fixture(2024, 12), 2025: fixture(2025, 12), 2026: fixture(2026, 10)})
        self.assertEqual([x["meses"]["fim"] for x in result["comparacoes"]], [12, 10])
        self.assertEqual(result["comparacoes"][0]["orgao"], PREFEITURA)
        self.assertEqual(len(result["comparacoes"][1]["fases_separadas"]), 3)

    def test_ignora_fonte_ausente(self):
        self.assertIsNone(build_comparisons({2026: fixture(2026, 10)}))

    def test_bloqueia_periodo_incomparavel(self):
        a, b = verify_year(fixture(2025, 12), 2025), verify_year(fixture(2026, 10), 2026)
        with self.assertRaises(ValueError):
            comparison(a, b, 12)

    def test_bloqueia_soma_invalida(self):
        data = fixture(2025, 12)
        data["agregados"][0]["valor_somado_reais"] = "NaN"
        with self.assertRaises(ValueError):
            verify_year(data, 2025)

    def test_bloqueia_dados_orgao_ausente(self):
        data = fixture(2024, 12)
        data["agregados"] = [x for x in data["agregados"] if x["orgao"] != "CÂMARA MUNICIPAL DE MOGI GUAÇU"]
        with self.assertRaises(ValueError):
            verify_year(data, 2024)


if __name__ == "__main__":
    unittest.main()
