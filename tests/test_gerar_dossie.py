import unittest
from datetime import datetime
from zoneinfo import ZoneInfo

from scripts.gerar_dossie import build


def pauta(ident, day):
    return {"id": ident, "data_sessao": day, "documento_url": "https://camaramogiguacu.sp.gov.br/a.pdf"}


def item(ident, day):
    return {
        **pauta(ident, day),
        "ordem": 1,
        "tipo_materia": "Projeto de Lei",
        "numero": 23,
        "ano": 2026,
        "autor_informado": "Ana",
        "partido_informado": "PSB",
        "ementa": "Teste",
        "situacao": "incluido_na_pauta",
    }


class TestDossie(unittest.TestCase):
    def setUp(self):
        self.now = datetime(2026, 12, 8, 20, 0, tzinfo=ZoneInfo("America/Sao_Paulo"))

    def test_primeiro_relatório_e_datas_futuras(self):
        report, markdown = build(
            [pauta("a", "2026-12-09"), pauta("b", "2026-12-07")],
            [item("c", "2026-12-09")], None, self.now)
        self.assertTrue(report["primeira_linha_de_base"])
        self.assertIsNone(report["mudancas"]["pautas"])
        self.assertEqual(len(report["recorte"]["pautas_futuras"]), 1)
        self.assertEqual(len(report["recorte"]["pautas_periodo"]), 1)
        self.assertIn("não autorizado", markdown)

    def test_novo_alterado_e_ausente(self):
        baseline, _ = build([pauta("a", "2026-12-07"), pauta("b", "2026-12-06")], [], None, self.now)
        later, _ = build([pauta("a", "2026-12-08"), pauta("c", "2026-12-08")], [], baseline, self.now)
        diff = later["mudancas"]["pautas"]
        self.assertEqual(diff["novos"], ["c"])
        self.assertEqual(diff["alterados"], ["a"])
        self.assertEqual(diff["ausentes"], ["b"])

    def test_nao_aceita_url_externa(self):
        other = pauta("fake", "2026-12-08")
        other["documento_url"] = "https://exemplo.com/doc.pdf"
        with self.assertRaises(ValueError):
            build([other], [], None, self.now)

    def test_financeiro_exibe_fases_separadas_e_nao_passa_por_artigo(self):
        base = {
            "schema": 1, "status": "experimental_nao_publicar", "exercicio": 2026,
            "fonte": "https://transparencia.tce.sp.gov.br/sites/default/files/csv/despesas-mogi-guacu-2026.zip",
            "sha256_zip": "hash", "quantidade_registros": 2,
            "agregados": [
                {"mes": 11, "orgao": "Câmara", "tipo_original": "Empenhado", "valor_somado_reais": "200.00"},
                {"mes": 11, "orgao": "Câmara", "tipo_original": "Valor Pago", "valor_somado_reais": "80.00"},
            ],
        }
        report, markdown = build([], [], None, self.now, base)
        self.assertEqual(report["financeiro"]["eventos_no_mes"]["Valor Pago"], "80.00")
        self.assertEqual(report["financeiro"]["eventos_no_mes"]["Empenhado"], "200.00")
        self.assertIn("não somar entre tipos", markdown)

    def test_bloqueia_financeiro_nao_validado(self):
        with self.assertRaises(ValueError):
            build([], [], None, self.now, {"status": "publicar"})

    def test_noticias_separadas_de_votos_e_com_linha_de_base(self):
        news = [{
            "id": "n1", "tipo": "noticia_institucional",
            "titulo": "Câmara noticia projetos aprovados",
            "publicado_em": "2026-12-08T12:00:00+00:00",
            "url": "https://camaramogiguacu.sp.gov.br/noticia-teste/"
        }]
        before, _ = build([], [], None, self.now)
        report, markdown = build([], [], before, self.now, noticias=news)
        self.assertEqual(report["totais"]["noticias_institucionais"], 1)
        self.assertIsNone(report["mudancas"]["noticias"])
        self.assertIn("não equivalem a votação", markdown)
        self.assertIn("linha de base dessa fonte", markdown)

    def test_comparativo_financeiro_aparece_sem_publicacao_automatica(self):
        comparativo = {
            "status": "experimental_revisao_humana",
            "comparacoes": [{
                "ano_base": 2025, "ano_final": 2026, "orgao": "PREFEITURA MUNICIPAL DE MOGI GUAÇU",
                "meses": {"inicio": 1, "fim": 10},
                "fases_separadas": [{
                    "tipo_original": "Valor Pago", "valor_ano_base": "100.00",
                    "valor_ano_final": "120.00", "variacao_percentual": "20.00"
                }],
                "fontes": [
                    {"ano": 2025, "url": "https://transparencia.tce.sp.gov.br/sites/default/files/csv/despesas-mogi-guacu-2025.zip"},
                    {"ano": 2026, "url": "https://transparencia.tce.sp.gov.br/sites/default/files/csv/despesas-mogi-guacu-2026.zip"}
                ]
            }]
        }
        report, markdown = build([], [], None, self.now, comparativo=comparativo)
        self.assertEqual(report["comparativo_executivo"]["status"], "experimental_revisao_humana")
        self.assertIn("janeiro a mês 10", markdown)
        self.assertIn("não autorizado para publicação editorial", markdown)

    def test_monitoramento_e_apenas_observacao_documental(self):
        monitor = {
            "schema": 1, "tipo": "monitor_atualizacao_fontes",
            "ultima_consulta": {
                "consultado_em": "2026-12-08T20:00:00-03:00",
                "arquivo_tce": {
                    "ultimo_mes_com_registros": 10,
                    "mudou_desde_ultima_consulta": None,
                    "fonte": "https://transparencia.tce.sp.gov.br/sites/default/files/csv/despesas-mogi-guacu-2026.zip"
                },
                "pagina_tce": {"data_atualizacao_exibida": "2026-11-26"}
            }
        }
        report, md = build([], [], None, self.now, monitoramento=monitor)
        self.assertEqual(report["monitoramento_fontes"]["ultima_consulta"]["arquivo_tce"]["ultimo_mes_com_registros"], 10)
        self.assertIn("não comprova atraso legal", md)
        self.assertIn("2026-11-26", md)


    def test_pncp_tem_linha_de_base_e_nao_inventa_gasto(self):
        pncp = {
            "schema": 1, "status": "piloto_modalidade_6_nao_publicar",
            "fonte": "https://pncp.gov.br/api/consulta/v1/contratacoes/publicacao",
            "municipio_ibge": 3530706, "modalidade_id": 6,
            "registros": [{
                "id": "59015438000196-1-000170/2026",
                "tipo": "contratacao_publicada_pncp", "municipio_ibge_unidade": 3530706,
                "poder": "E", "orgao": "Hospital Municipal", "objeto": "Medicamentos",
                "publicado_em": "2026-12-01", "valor_estimado": "0.0",
                "url_documental": "https://pncp.gov.br/app/editais/59015438000196/2026/170"
            }]
        }
        previous, _ = build([], [], None, self.now)
        report, markdown = build([], [], previous, self.now, pncp=pncp)
        self.assertIsNone(report["mudancas"]["pncp"])
        self.assertIn("custo zero", markdown)
        self.assertIn("Medicamentos", markdown)
        self.assertIn("linha de base dessa fonte", markdown)
        self.assertIn("não autorizado para publicação editorial", markdown)

    def test_nao_inventa_aprovacao(self):
        report, md = build([], [item("x", "2026-12-08")], None, self.now)
        self.assertEqual(report["recorte"]["itens_periodo"][0]["situacao"], "incluido_na_pauta")
        self.assertIn("Pautas não comprovam votação", md)


if __name__ == "__main__":
    unittest.main()
