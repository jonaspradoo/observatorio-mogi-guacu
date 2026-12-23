import tempfile
import json
import unittest
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from scripts.status_coletas import summarize


class TestStatusSnapshots(unittest.TestCase):
    def test_sem_arquivos_nao_inventa_sucesso(self):
        with tempfile.TemporaryDirectory() as temp:
            result = summarize(Path(temp), datetime(2026, 12, 23, tzinfo=ZoneInfo("America/Sao_Paulo")))
        self.assertEqual(result["fontes"]["pncp_2026"]["situacao"], "sem_snapshot")
        self.assertEqual(result["fontes"]["financeiro_2026"]["situacao"], "sem_snapshot")

    def test_retrocoleta_historica_nao_se_passa_por_atraso_recente(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "pncp").mkdir()
            (root / "pncp" / "retrocoleta_2026.json").write_text(json.dumps({
                "schema": 1, "ano": 2026, "meses_concluidos": [7, 8, 9, 10, 11],
                "ultima_janela_concluida": {"inicio": "2026-07-01", "fim": "2026-07-31"}
            }))
            (root / "pncp" / "contratacoes_municipais.json").write_text(json.dumps({
                "schema": 1, "janela_ultima_consulta": {"inicio": "2026-07-01", "fim": "2026-07-31"},
                "total_registros_historico": 260,
                "registros": [{"publicado_em": "2026-12-22"}]
            }))
            status = summarize(root, datetime(2026, 12, 23, tzinfo=ZoneInfo("America/Sao_Paulo")))
        self.assertEqual(status["fontes"]["pncp_2026"]["situacao"], "janela_historica_consultada")
        self.assertEqual(status["fontes"]["pncp_2026"]["ultima_publicacao_no_acervo"], "2026-12-22")

    def test_relatorio_mostra_mes_pendente_sem_acusar_prefeitura(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "pncp").mkdir()
            (root / "pncp" / "retrocoleta_2026.json").write_text(json.dumps({
                "schema": 1, "ano": 2026, "meses_concluidos": [8, 9, 10, 11]
            }))
            (root / "pncp" / "contratacoes_municipais.json").write_text(json.dumps({
                "schema": 1, "janela_ultima_consulta": {"inicio": "2026-12-09", "fim": "2026-12-22"},
                "total_registros_historico": 211
            }))
            report = summarize(root, datetime(2026, 12, 23, tzinfo=ZoneInfo("America/Sao_Paulo")))
        self.assertEqual(report["fontes"]["pncp_2026"]["situacao"], "recente")
        self.assertIn(7, report["fontes"]["retrocoleta_2026"]["meses_pendentes"])
        self.assertNotIn(12, report["fontes"]["retrocoleta_2026"]["meses_pendentes"])


if __name__ == "__main__":
    unittest.main()
