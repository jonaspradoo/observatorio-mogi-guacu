import unittest
from unittest.mock import patch
from urllib.error import HTTPError

from scripts.monitor_prefeitura import extract_updates, fetch_updates, PortalMunicipalHttpError


class TestPortalPrefeitura(unittest.TestCase):
    def test_ler_datas_distintas_sem_inferir_competencias(self):
        html = """<html><body>
        <div>Despesas <a>Detalhar</a> Despesa Gráfico Despesa Atualização Atualizado em: 07/12/2026 11:36:58</div>
        <div>Receita Receita Gráfico Atualização Atualizado em: 07/12/2026 12:30:34</div>
        <div>Folha de Pagamento Folha Gráfico Atualização Atualizado em: 04/12/2026 13:46:25</div>
        <div>Compras Compras Gráfico Atualização Atualizado em: 07/12/2026 11:38:58</div>
        </body></html>"""
        result = extract_updates(html)
        self.assertEqual(result["Despesas"], "2026-12-07T11:36:58")
        self.assertEqual(result["Receita"], "2026-12-07T12:30:34")
        self.assertEqual(result["Folha de Pagamento"], "2026-12-04T13:46:25")
        self.assertEqual(result["Compras"], "2026-12-07T11:38:58")

    def test_nao_inventa_data_ausente(self):
        html = """<p>Portal de transparência municipal público para acompanhar datas oficiais de atualizações.</p><p>Despesas sem informação</p><p>Receita Atualizado em: 07/12/2026 12:00:00</p>
        <p>Folha de Pagamento</p><p>Compras</p>"""
        result = extract_updates(html)
        self.assertIsNone(result["Despesas"])

    def test_bloqueia_pagina_inesperada(self):
        with self.assertRaises(ValueError):
            extract_updates("<body>acesso não autorizado</body>")

    def test_http_401_e_identificado_sem_tentar_burlar_acesso(self):
        with patch("scripts.monitor_prefeitura.urlopen", side_effect=HTTPError(
            "https://example.invalid", 401, "Unauthorized", {}, None)):
            with self.assertRaises(PortalMunicipalHttpError) as ex:
                fetch_updates()
        self.assertEqual(ex.exception.status, 401)

    def test_http_403_e_identificado_sem_confundir_com_falta_de_dados(self):
        with patch("scripts.monitor_prefeitura.urlopen", side_effect=HTTPError(
            "https://example.invalid", 403, "Forbidden", {}, None)):
            with self.assertRaises(PortalMunicipalHttpError) as ex:
                fetch_updates()
        self.assertEqual(ex.exception.status, 403)


if __name__ == "__main__":
    unittest.main()
