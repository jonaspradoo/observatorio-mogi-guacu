"""Coleta sessões do SISCAM com autoria, frequência e resultados documentados."""
from urllib.request import Request, urlopen
from urllib.parse import urlencode, urljoin, urlparse
from datetime import datetime, date
from pathlib import Path
from zoneinfo import ZoneInfo
from bs4 import BeautifulSoup
import json, re, sys, time

BASE = "https://mogimirim.siscam.com.br"
ANO = 2026
FONTE = BASE + "/sessoes"
def ler(url):
    if urlparse(url).hostname != "mogimirim.siscam.com.br":
        raise ValueError("Fonte divergente")
    with urlopen(Request(url, headers={"User-Agent":"ObservatorioMunicipal (consulta publica)"}), timeout=40) as r:
        raw=r.read(8000001)
        if r.status != 200 or len(raw)>8000000 or urlparse(r.url).hostname!="mogimirim.siscam.com.br":
            raise ValueError("Resposta inválida")
    return BeautifulSoup(raw,"html.parser")

def texto(el):
    return " ".join(el.stripped_strings)

def data_iso(s):
    return datetime.strptime(s,"%d/%m/%Y").date().isoformat()

def url_oficial(href, prefixo):
    u=urljoin(BASE,href)
    if not re.fullmatch(re.escape(BASE)+prefixo+r"/\d+",u,re.I):
        return None
    return u

def listar(fetch=ler):
    params={"Classe":"Sessao","ano":ANO,"pagina":1,"numero":"","dataInicial":"","dataFinal":"","observacoes":"","documentos":"","assunto":"","tipo":""}
    total=None
    encontrados={}
    for pagina in range(1,15):
        params["pagina"]=pagina
        b=fetch(BASE+"/Sessoes/Pesquisa?"+urlencode(params))
        m=re.search(r"(\d+)\s+registro\(s\) encontrado\(s\)",texto(b),re.I)
        if not m: raise ValueError("Total da pesquisa ausente")
        n=int(m.group(1))
        if not 0<n<=200 or (total is not None and n!=total):
            raise ValueError("Total da pesquisa mudou ou é incompatível")
        total=n
        count=0
        for item in b.select(".data-list-item"):
            for a in item.select("a[href]"):
                url=url_oficial(a["href"],"/Sessoes/Sessao")
                if not url: continue
                titulo=texto(a)
                data=re.search(r"Data:\s*(\d{2}/\d{2}/2026)",texto(item))
                if not titulo.endswith("2026") or not data:
                    raise ValueError("Sessão fora do exercício ou sem data")
                registro={"titulo":titulo,"data":data_iso(data.group(1)),"url":url}
                if url not in encontrados: count+=1
                encontrados[url]=registro
        if len(encontrados)==total: return list(encontrados.values())
        if len(encontrados)>total or not count: raise ValueError("Paginação incompleta")
        time.sleep(.4)
    raise ValueError("Limite de paginação excedido")

def campos(el):
    out={}
    for p in el.select("p"):
        s=p.find("strong",recursive=False)
        if s:
            k=texto(s)
            v=texto(p)[len(k):].strip().lstrip("-").strip()
            if k.endswith(":"): out[k[:-1]]=v
    return out

def nomes(s):
    return list(dict.fromkeys(x.strip() for x in s.split(",") if x.strip()))

def presenca(b):
    # Primeiro bloco oficial de frequência. Expediente e ordem do dia não contam duas vezes.
    for p in b.select("p"):
        s=p.find("strong",recursive=False)
        if not s or not re.fullmatch(r"Presentes \(\d+\)",texto(s)): continue
        bloco=p.parent; out={}
        for q in bloco.find_all("p",recursive=False):
            label=q.find("strong",recursive=False)
            if not label:continue
            m=re.fullmatch(r"(Presentes|Ausentes|Justificados|Ausências justificadas) \((\d+)\)",texto(label),re.I)
            if not m:continue
            lista=nomes(texto(q)[len(texto(label)):].strip().lstrip("-").strip())
            if len(lista)!=int(m.group(2)):return None
            for nome in lista:
                if nome in out:return None
                out[nome]=m.group(1)
        if out:return out
    return None

def extrair(meta,b):
    titulo=b.find(lambda e:e.name in ("h1","h2","h3","h4") and texto(e)=="Sessões - "+meta["titulo"])
    if not titulo or not re.search(r"Data:\s*"+datetime.strptime(meta["data"],"%Y-%m-%d").strftime("%d/%m/%Y"),texto(b)):
        raise ValueError("Identificação da sessão não confere")
    items=[];votacoes=[]
    for item in b.select(".data-list-item"):
        a=next((a for a in item.select("a[href]") if url_oficial(a["href"],"/Documentos/Documento")),None)
        if not a:continue
        doc=url_oficial(a["href"],"/Documentos/Documento")
        c=campos(item)
        titulo=texto(a)
        if not titulo or not c.get("Assunto"):continue
        if re.search(r"\d+/2026\b",titulo):
            items.append({"url":doc,"titulo":titulo,"texto":c["Assunto"],"autores":nomes(c.get("Autoria","")),"coautores":nomes(c.get("Coautoria",""))})
        if not c.get("Votação"):continue
        totais={}; votos={}
        for k in ("A favor","Contra","Abstenções","Ausentes"):
            m=re.match(r"^(\d+)(?:\s*[-:]\s*(.*))?$",c.get(k,""))
            if not m:continue
            totais[k]=int(m.group(1))
            # Somente nomes expressos na mesma rubrica oficial, reconciliados com a quantidade.
            if "nominal" in c["Votação"].casefold() and m.group(2):
                lista=nomes(m.group(2))
                if len(lista)==totais[k] and not any(n in votos for n in lista):
                    votos.update({n:k for n in lista})
        votacoes.append({"url":doc,"titulo":titulo,"texto":c["Assunto"],"fase":c.get("Fase",""),"modalidade":c["Votação"],"resultado":c.get("Resultado",""),"totais":totais,"votos":votos})
    if not b.find(string=re.compile(r"Frequências|Votações")) and not items:
        raise ValueError("Estrutura legislativa ausente")
    return dict(meta,presenca=presenca(b),materias=items,votacoes=votacoes)

def coletar(path):
    old=json.loads(path.read_text()) if path.exists() else {}
    if old and (old.get("municipio_ibge")!=3530805 or old.get("ano")!=ANO):
        raise ValueError("Histórico incompatível")
    catalogo=listar()
    anteriores={s["url"]:s for s in old.get("sessoes",[])}
    sessoes=[];falhas=[]
    for i,meta in enumerate(catalogo):
        try:
            # Atualiza as últimas dez sessões e preenche sessões históricas ainda não coletadas.
            s=anteriores.get(meta["url"]) if i>=10 else None
            if not s:
                s=extrair(meta,ler(meta["url"]))
                time.sleep(.5)
            sessoes.append(s)
        except (ValueError,OSError,TimeoutError) as e:
            falhas.append(meta["url"])
            if meta["url"] in anteriores:sessoes.append(anteriores[meta["url"]])
            print("Sessão pendente:",meta["titulo"],type(e).__name__,str(e)[:150],flush=True)
    if not sessoes:raise ValueError("Nenhuma sessão validada")
    dados=dict(schema=1,municipio_ibge=3530805,ano=ANO,fonte=FONTE,consultado_em=datetime.now(ZoneInfo("America/Sao_Paulo")).isoformat(),total_catalogo=len(catalogo),pendentes=falhas,sessoes=sorted(sessoes,key=lambda s:(s["data"],s["url"]),reverse=True))
    path.parent.mkdir(parents=True,exist_ok=True)
    temp=path.with_suffix(".tmp")
    temp.write_text(json.dumps(dados,ensure_ascii=False,separators=(",",":"))+"\n")
    temp.replace(path)
    materias={m["url"] for s in sessoes for m in s["materias"]}
    print("Sessões:",len(sessoes),"/",len(catalogo),"frequência:",sum(s["presenca"] is not None for s in sessoes),"matérias únicas:",len(materias),"votações:",sum(len(s["votacoes"]) for s in sessoes),"nominais com nomes:",sum(bool(v["votos"]) for s in sessoes for v in s["votacoes"]),"pendências:",len(falhas),flush=True)
if __name__=="__main__":coletar(Path(sys.argv[1]))
