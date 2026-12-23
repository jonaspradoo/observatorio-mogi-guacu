from playwright.sync_api import sync_playwright
from urllib.parse import urlencode
import json
with sync_playwright() as pw:
 b=pw.chromium.launch(channel="chrome")
 p=b.new_page()
 p.goto('https://sistema.camaramogiguacu.sp.gov.br/relatorios_administrativos/materiaAutor/materiaAutor_novo_index_html',wait_until='domcontentloaded')
 def api(name,**params):
  url='/@@'+name+'_json?'+urlencode(params)
  data=p.evaluate('url=>fetch(url).then(r=>r.json())',url)
  assert data['ok']
  return data
 a=api('materia_autor_relatorio',dat_inicio='01/01/2026',dat_fim='23/12/2026')
 print(str(a)[:2000])
 print([str(x)[:100] for x in a['resumos_por_autor']][:40])
 for x in a['resumos_por_autor'][:2]:
  d=api('materia_autor_relatorio',dat_inicio='01/01/2026',dat_fim='23/12/2026',hdn_cod_autor=x['cod_autor'],incluir_detalhe=1,pagina=1,itens_por_pagina=100)
  print(str(d['detalhe_paginado'])[:1200])
 p.goto('https://camaramogiguacu.sp.gov.br/vereadores/',wait_until='domcontentloaded')
 for i in p.locator("img").all()[2:15]:
  i.scroll_into_view_if_needed()
  p.wait_for_timeout(450)
  print(i.get_attribute("src"),i.evaluate("e=>e.naturalWidth"))
