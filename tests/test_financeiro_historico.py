import csv
import io
import unittest
from scripts.collect_financeiro_zip import aggregate, collect


def sample(year):
    return (
        "ano_exercicio;ds_municipio;ds_orgao;mes_referencia;tp_despesa;"
        "nr_empenho;dt_emissao_despesa;vl_despesa\n"
        f"{year};MOGI GUAÇU;PREFEITURA MUNICIPAL DE MOGI GUAÇU;4;Valor Pago;"
        f"15-{year};03/04/{year};1.234,56\n"
    )


class HistoricoTceTests(unittest.TestCase):
    def test_exercicios_2024_e_2025_sem_rotular_errado(self):
        for year in (2024, 2025):
            with self.subTest(year=year):
                reader = csv.DictReader(io.StringIO(sample(year)), delimiter=";")
                total, groups, codes = aggregate(reader, year=year)
                self.assertEqual(total, 1)
                self.assertEqual(groups[0]["valor_somado_reais"], "1234.56")
                self.assertEqual(codes, {"Valor Pago": 1})

    def test_bloqueia_ano_divergente(self):
        with self.assertRaises(ValueError):
            aggregate(csv.DictReader(io.StringIO(sample(2025)), delimiter=";"), year=2024)

    def test_bloqueia_exercicio_invalido_antes_de_download(self):
        with self.assertRaises(ValueError):
            collect(year=2023)


if __name__ == "__main__":
    unittest.main()
