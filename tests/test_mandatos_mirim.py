import unittest
from bs4 import BeautifulSoup
from scripts.mandatos_mirim import extrair,BASE
class Mandatos(unittest.TestCase):
    def test_extrair(self):
        html='''<h3>Sessões - 1ª Sessão Ordinária de 2026</h3><p>Data: 02/02/2026</p><h3>Frequências</h3><div><p><strong>Presentes (1)</strong> - TESTE A</p><p><strong>Ausentes (1)</strong> - TESTE B</p></div><div class="data-list-item"><p><strong><a href="/Documentos/Documento/1">Indicação Nº 1/2026</a></strong></p><p><strong>Autoria:</strong> TESTE A</p><p><strong>Coautoria:</strong> TESTE B</p><p><strong>Assunto:</strong> Teste</p><p><strong>Fase:</strong> Leitura</p><p><strong>Votação:</strong> Simbólica</p><p><strong>A favor:</strong> 1</p><p><strong>Contra:</strong> 0</p><p><strong>Ausentes:</strong> 1</p></div>'''
        meta={"titulo":"1ª Sessão Ordinária de 2026","data":"2026-02-02","url":BASE+"/Sessoes/Sessao/1"}
        for tipo in ["Simbólica","Nominal"]:
            s=extrair(meta,BeautifulSoup(html.replace("Simbólica",tipo).replace("A favor:</strong> 1","A favor:</strong> 1 - TESTE A"),"html.parser"))
            self.assertEqual(s["presenca"],{"TESTE A":"Presentes","TESTE B":"Ausentes"})
            self.assertEqual(s["materias"][0]["coautores"],["TESTE B"])
            self.assertEqual(s["votacoes"][0]["votos"],{} if tipo=="Simbólica" else {"TESTE A":"A favor"})
        with self.assertRaises(ValueError):extrair({**meta,"data":"2026-02-03"},BeautifulSoup(html,"html.parser"))
