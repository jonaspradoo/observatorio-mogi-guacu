import csv
import io
import unittest

from scripts.collect_financeiro_zip import aggregate, parse_month


HEAD = ("ano_exercicio;ds_municipio;ds_orgao;mes_referencia;tp_despesa;"
        "nr_empenho;dt_emissao_despesa;vl_despesa\n")


def row(month, value, kind="Empenhado"):
    return f"2026;MOGI GUAÇU;CAMARA MUNICIPAL;{month};{kind};1-2026;15/11/2026;{value}\n"


def calculate(body):
    return aggregate(csv.DictReader(io.StringIO(HEAD + body), delimiter=";"))


class TceZipTests(unittest.TestCase):
    def test_agrupa_mes_orgao_e_tipo_sem_somar_fases(self):
        count, groups, kinds = calculate(row(11, "1.250,50") + row(11, "200,00", "Pago"))
        self.assertEqual(count, 2)
        self.assertEqual(kinds, {"Empenhado": 1, "Pago": 1})
        self.assertEqual({g["tipo_original"]: g["valor_somado_reais"] for g in groups},
                         {"Empenhado": "1250.50", "Pago": "200.00"})

    def test_bloqueia_municipio_divergente(self):
        with self.assertRaises(ValueError):
            calculate(row(11, "20,00").replace("MOGI GUAÇU", "OUTRA CIDADE"))

    def test_bloqueia_mes_invalido(self):
        with self.assertRaises(ValueError):
            calculate(row(13, "20,00"))

    def test_bloqueia_valor_invalido(self):
        with self.assertRaises(ValueError):
            calculate(row(11, "texto"))

    def test_bloqueia_arquivo_vazio(self):
        with self.assertRaises(ValueError):
            calculate("")


if __name__ == "__main__":
    unittest.main()
