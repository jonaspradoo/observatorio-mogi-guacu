import unittest

from scripts.collect_noticias import parse_feed


class NoticiasTests(unittest.TestCase):
    def test_coleta_so_metadados_e_nao_transforma_noticia_em_votacao(self):
        sample = b'''<?xml version="1.0" encoding="UTF-8"?>
        <rss version="2.0"><channel><title>Camara</title><item>
        <title>Projeto em pauta</title>
        <link>https://camaramogiguacu.sp.gov.br/projeto-em-pauta/</link>
        <pubDate>Tue, 08 Dec 2026 14:30:00 -0300</pubDate>
        <description>Vereadores aprovaram a lei, afirma o texto</description>
        </item></channel></rss>'''
        parsed = parse_feed(sample)
        self.assertEqual(len(parsed), 1)
        self.assertEqual(parsed[0]["tipo"], "noticia_institucional")
        self.assertNotIn("description", parsed[0])
        self.assertNotIn("resultado", parsed[0])

    def test_rejeita_link_externo(self):
        sample = b'''<rss version="2.0"><channel><item>
        <title>Titulo</title><link>https://example.com/a</link>
        <pubDate>Tue, 08 Dec 2026 14:30:00 -0300</pubDate>
        </item></channel></rss>'''
        with self.assertRaises(ValueError):
            parse_feed(sample)

    def test_rejeita_feed_vazio(self):
        with self.assertRaises(ValueError):
            parse_feed(b'<rss version="2.0"><channel/></rss>')


if __name__ == "__main__":
    unittest.main()
