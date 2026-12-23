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

    def test_tce_timeout_tenta_tres_vezes_sem_gravar(self):
        from unittest.mock import patch
        from urllib.error import URLError
        from pathlib import Path
        from scripts.collect_financeiro_zip import collect

        with patch("scripts.collect_financeiro_zip.time.sleep") as sleep:
            with patch("scripts.collect_financeiro_zip.urlopen", side_effect=URLError(TimeoutError("timed out"))) as request:
                with self.assertRaisesRegex(RuntimeError, "após três tentativas"):
                    collect(Path("/tmp/tce-not-created-2026.json"))
        self.assertEqual(request.call_count, 3)
        self.assertIn(10, [call.args[0] for call in sleep.call_args_list])

    def test_bloqueia_arquivo_vazio(self):
        with self.assertRaises(ValueError):
            calculate("")


if __name__ == "__main__":
    unittest.main()
