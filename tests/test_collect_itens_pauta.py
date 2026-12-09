import unittest

from scripts.collect_itens_pauta import extract_items


class ItensPautaTests(unittest.TestCase):
    def setUp(self):
        self.source = {
            "id": "pauta-2026-12-09",
            "data_sessao": "2026-12-09",
            "documento_url": "https://camaramogiguacu.sp.gov.br/arquivo.pdf",
        }

    def test_registra_autoria_e_ementa_sem_inferir_votacao(self):
        text = """
        Câmara Municipal de Mogi Guaçu
        41ª SESSÃO ORDINÁRIA - 09/12/2026
        ORDEM DO DIA
        Item 01 - Projeto de Lei n° 53/2026 - Eliete de Souza Borges - PSD - Institui
        medidas de prevenção à exploração sexual no transporte por aplicativos.
        Turno: Turno Único | Quorum: Maioria simples
        Item 02 - Projeto de Resolução n° 8/2026 - Marçal Georges Damião - PSDB -
        Altera a Resolução da Câmara e dá outras providências.
        Turno: Turno Único
        """
        found = extract_items(text, self.source, "abc")
        self.assertEqual(len(found), 2)
        self.assertEqual(found[0]["autor_informado"], "Eliete de Souza Borges")
        self.assertEqual(found[0]["partido_informado"], "PSD")
        self.assertEqual(found[0]["numero"], 53)
        self.assertEqual(found[0]["situacao"], "incluido_na_pauta")
        self.assertIn("aplicativos", found[0]["ementa"])
        self.assertEqual(found[1]["tipo_materia"], "Projeto de Resolução")
        self.assertEqual(found[1]["numero"], 8)

    def test_ignora_texto_com_projeto_sem_item_da_ordem_do_dia(self):
        text = "PROJETO DE LEI Nº 53/2026 da autoria de alguém"
        self.assertEqual(extract_items(text, self.source, "hash"), [])

    def test_repeticao_e_deterministica(self):
        text = "ORDEM DO DIA Item 1 - Projeto de Lei n° 4/2026 - Ana Maria - PL - Altera regras de uso da praça. Turno: Único"
        a = extract_items(text, self.source, "digest1")
        b = extract_items(text, self.source, "digest2")
        self.assertEqual(a[0]["id"], b[0]["id"])
        self.assertNotEqual(a[0]["documento_sha256"], b[0]["documento_sha256"])


if __name__ == "__main__":
    unittest.main()
