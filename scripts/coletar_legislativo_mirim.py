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
        if not cells: continue
        a=cells[0].find("a",href=True)
        if not a: continue
        texto_linha=" ".join(" ".join(c.stripped_strings) for c in cells)
        m=re.fullmatch(r"(.+?\d+/2026)\s+(\d{2}/\d{2}/2026)\s+(.+)",texto_linha)
        if not m: continue
        titulo, data_str, texto=m.groups()
        try: data=datetime.strptime(data_str,"%d/%m/%Y").date()
        except ValueError: continue
        url=urljoin(FONTE,a["href"])
        if urlparse(url).scheme!="https" or urlparse(url).hostname!="mogimirim.siscam.com.br": continue
        if not texto: continue
        dados.append(dict(titulo=titulo,data=data.isoformat(),texto=texto,url=url))
    if not dados or len({d["url"] for d in dados})!=len(dados):
        raise ValueError("Tabela de propostas incompatível ou vazia")
    return dados
if __name__=="__main__":
    with urlopen(Request(FONTE,headers={"User-Agent":"ObservatorioMunicipal (consulta publica)"}),timeout=25) as r:
        html=r.read(2000001)
        if len(html)>2000000: raise ValueError("Resposta excessiva")
    dados=extrair(html)
    path=Path(sys.argv[1])
    old=json.loads(path.read_text()) if path.exists() else {}
    if old and (old.get("municipio_ibge")!=3530805 or old.get("fonte")!=FONTE):
        raise ValueError("Histórico divergente")
    registros={x["url"]:x for x in old.get("registros",[])}
    registros.update({x["url"]:x for x in dados})
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(dict(municipio_ibge=3530805,fonte=FONTE,registros=sorted(registros.values(),key=lambda x:x["data"],reverse=True)),ensure_ascii=False,indent=2)+"\n")
    print("Propostas recentes:",len(dados),"Histórico parcial:",len(registros))
