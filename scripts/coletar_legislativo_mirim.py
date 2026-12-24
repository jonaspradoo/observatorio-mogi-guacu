"""Lê apenas a tabela pública de proposituras recentes do SISCAM."""
from datetime import datetime
from urllib.request import Request,urlopen
from urllib.parse import urljoin,urlparse
from pathlib import Path
import json,re,sys
from bs4 import BeautifulSoup
FONTE="https://mogimirim.siscam.com.br/index/79/8"
def extrair(html):
    soup=BeautifulSoup(html,"html.parser")
    dados=[]
    for tr in soup.select("table tr"):
        cells=tr.find_all("td",recursive=False)
        if len(cells)<3: continue
        a=cells[0].find("a",href=True)
        if not a: continue
        titulo=" ".join(a.stripped_strings)
        if not re.search(r"\d+/2026\b",titulo): continue
        try: data=datetime.strptime(cells[1].get_text(strip=True),"%d/%m/%Y").date()
        except ValueError: continue
        if data.year!=2026: continue
        url=urljoin(FONTE,a["href"])
        if urlparse(url).scheme!="https" or urlparse(url).hostname!="mogimirim.siscam.com.br": continue
        texto=" ".join(cells[2].stripped_strings)
        if not texto: continue
        dados.append(dict(titulo=titulo,data=data.isoformat(),texto=texto,url=url))
    if not dados:
        print("Diagnóstico de tabela", [(len(tr.find_all("td",recursive=False)), [(x.get_text(" ",strip=True)[:50],x.find("a") and str(x.find("a").get("href"))[:120]) for x in tr.find_all("td",recursive=False)[:4]]) for tr in soup.select("table tr")[:8]])
    if not dados or len({d["url"] for d in dados})!=len(dados):
        raise ValueError("Tabela de propostas incompatível ou vazia")
    return dados
if __name__=="__main__":
    with urlopen(Request(FONTE,headers={"User-Agent":"ObservatorioMunicipal (consulta publica)"}),timeout=25) as r:
        html=r.read(2000001)
        if len(html)>2000000: raise ValueError("Resposta excessiva")
    try:
        dados=extrair(html)
    except ValueError:
        # A página pode montar a tabela pública após executar JavaScript.
        from playwright.sync_api import sync_playwright
        with sync_playwright() as pw:
            browser=pw.chromium.launch(channel="chrome")
            page=browser.new_page()
            response=page.goto(FONTE,wait_until="domcontentloaded",timeout=30000)
            if response is None or response.status!=200: raise ValueError("Consulta pública indisponível")
            page.get_by_text("Recentes",exact=True).first.wait_for(timeout=20000)
            page.locator("table tr td a").first.wait_for(timeout=20000)
            dados=extrair(page.content())
            browser.close()
    path=Path(sys.argv[1])
    old=json.loads(path.read_text()) if path.exists() else {}
    if old and (old.get("municipio_ibge")!=3530805 or old.get("fonte")!=FONTE):
        raise ValueError("Histórico divergente")
    registros={x["url"]:x for x in old.get("registros",[])}
    registros.update({x["url"]:x for x in dados})
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(dict(municipio_ibge=3530805,fonte=FONTE,registros=sorted(registros.values(),key=lambda x:x["data"],reverse=True)),ensure_ascii=False,indent=2)+"\n")
    print("Propostas recentes:",len(dados),"Histórico parcial:",len(registros))
