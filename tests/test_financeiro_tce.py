import unittest
from scripts.collect_financeiro_tce import summarize, parse_amount

URL = "https://transparencia.tce.sp.gov.br/api/json/despesas/mogi-guacu/2026/11"


def record(amount, event="Empenhado"):
    return {
        "orgao": "PREFEITURA MUNICIPAL DE MOGI GUAÇU",
        "mes": "Novembro",
        "evento": event,
        "nr_empenho": "5-2026",
        "id_fornecedor": "PESSOA FÍSICA - 123456",
        "nm_fornecedor": "NOME PRIVADO EXEMPLO",
        "dt_emissao_despesa": "15/11/2026",
        "vl_despesa": amount,
    }


class FinanceiroTests(unittest.TestCase):
    def test_valor_pt_br_exato(self):
        self.assertEqual(str(parse_amount("1.234,56")), "1234.56")
        self.assertEqual(str(parse_amount("-3,07")), "-3.07")

    def test_nao_confunde_pago_com_empenhado_e_nao_expoe_pessoas(self):
        result = summarize([record("1.234,56"), record("500,00", "Pago")], 2026, 11, URL, "sha")
        self.assertEqual(len(result["grupos"]), 2)
        self.assertEqual({r["evento"]: r["valor_total_reais"] for r in result["grupos"]},
                         {"Empenhado": "1234.56", "Pago": "500.00"})
        self.assertNotIn("NOME PRIVADO", str(result))
        self.assertNotIn("123456", str(result))

    def test_resposta_vazia_nao_e_gasto_zero(self):
        with self.assertRaises(ValueError):
            summarize([], 2026, 11, URL, "sha")

    def test_evento_desconhecido_interrompe(self):
        with self.assertRaises(ValueError):
            summarize([record("10,00", "Contratado")], 2026, 11, URL, "sha")

    def test_ano_e_mes_divergentes_interrompem(self):
        x = record("10,00")
        x["mes"] = "Outubro"
        with self.assertRaises(ValueError):
            summarize([x], 2026, 11, URL, "sha")
        x = record("10,00")
        x["dt_emissao_despesa"] = "15/11/2025"
        with self.assertRaises(ValueError):
            summarize([x], 2026, 11, URL, "sha")


if __name__ == "__main__":
    unittest.main()
