import json
import tempfile
import unittest
from io import StringIO
from pathlib import Path
from scripts.importar_folha import importar, salvar

CSV = """mes;pessoa;vinculo;nome;cargo;lotacao;grupo;bruto;encargos
2026-01;local1;abc;Teste A;Assessor I;Gabinete;Assessores;1.200,04;
2026-01;local2;def;Teste B;Adjunto;Secretaria de Administração;Adjuntos;500,00;0,00
"""

def ler(csv=CSV):
    return importar(StringIO(csv), "2026-01", 2, "1700,04")


class TestFolha(unittest.TestCase):
    def test_conversao(self):
        dados = ler()
        self.assertNotIn("local1", json.dumps(dados))
        self.assertNotIn("abc", json.dumps(dados))
        a,b = dados["registros"]
        self.assertEqual(a["bruto"],120004)
        self.assertIsNone(a["encargos"])
        self.assertEqual(b["encargos"],0)
        self.assertEqual(b["lotacao"],"administracao")

    def test_recusas(self):
        for antes,depois in [("def","abc"),("local2","local1"),("Teste A","ID 123456"),
                             ("2026-01","2026-02"),("500,00","500,01"),("500,00","500"),
                             ("Gabinete","Outra"),("Adjuntos","outro"),("cargo;","cargo;cpf;")]:
            with self.subTest(antes=antes), self.assertRaises(ValueError):
                ler(CSV.replace(antes,depois))
        with self.assertRaises(ValueError):
            ler(CSV.split("2026-01;local2")[0])

    def test_vinculos_distintos(self):
        a,b=ler(CSV.replace("local2","local1").replace("Teste B","Teste A"))["registros"]
        self.assertEqual(a["pessoa"],b["pessoa"])
        self.assertNotEqual(a["vinculo"],b["vinculo"])

    def test_historico(self):
        with tempfile.TemporaryDirectory() as pasta:
            destino = Path(pasta) / "folha.json"
            destino.write_text('[{"mes":"2025-12"}]')
            salvar(ler(), destino)
            original = destino.read_bytes()
            self.assertEqual(len(json.loads(original)),2)
            with self.assertRaises(ValueError):
                salvar(ler(), destino)
            self.assertEqual(original,destino.read_bytes())
