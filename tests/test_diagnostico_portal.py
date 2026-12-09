import unittest
from scripts.diagnostico_portal import inspect_html, same_origin_urls


class TestDiagnostico(unittest.TestCase):
    def test_restringe_urls_a_dominios_oficiais(self):
        found = same_origin_urls(
            ["/public/js/app.js", "https://malicioso.example/tracker.js", "http://sistema.camaramogiguacu.sp.gov.br/a"],
            "https://sistema.camaramogiguacu.sp.gov.br/consultas/materia/")
        self.assertEqual(found, ["https://sistema.camaramogiguacu.sp.gov.br/public/js/app.js"])

    def test_detecta_scripts_sem_interpretar_votos(self):
        data = inspect_html(
            '<script src="/static/js/app.js"></script><form action="/consulta"></form>'
            '<a href="/materias">Matérias</a><input type="password"/>',
            "https://sistema.camaramogiguacu.sp.gov.br/")
        self.assertEqual(len(data["script_urls"]), 1)
        self.assertTrue(data["has_password_control"])
        self.assertEqual(data["link_count"], 1)


if __name__ == "__main__":
    unittest.main()
