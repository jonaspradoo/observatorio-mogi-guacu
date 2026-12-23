"""Acompanhamento documental. Falhas de fonte preservam a última leitura."""
import json
import time
from datetime import datetime, timedelta
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo
from scripts.coletar_pncp import BASE, MUNICIPIO, normalize
from scripts.publicar_contratacoes_pncp import normalize as validar

PASTA = Path("historico/dados/pncp")
ARQ = PASTA / "monitor.json"
PREF = "45301264000113"
TZ = ZoneInfo("America/Sao_Paulo")
AGORA = datetime.now(TZ)
HOJE = AGORA.date()
QUANDO = AGORA.isoformat(timespec="minutes")
CAMPOS = ("valor_estimado", "valor_homologado", "situacao_informada", "inicio", "fim", "objeto")


def atualizar(anteriores, novo):
    antes = anteriores.get(novo["id"], {})
    eventos = antes.get("mudancas", []).copy()
    for campo in CAMPOS:
        if campo in antes and campo in novo and antes[campo] != novo[campo]:
            eventos.insert(0, dict(quando=QUANDO, campo=campo,
                                   antes=antes[campo], depois=novo[campo]))
    anteriores[novo["id"]] = {**antes, **novo, "mudancas": eventos}


def hora(valor):
    if not valor:
        return None
    data = datetime.fromisoformat(valor)
    if not data.tzinfo:
        data = data.replace(tzinfo=TZ)
    return data.astimezone(TZ).isoformat(timespec="seconds")


def consultar(filtro, modalidade):
    inicio = max(HOJE.replace(day=1, month=1), HOJE - timedelta(days=29))
    for pagina in range(1, 21):
        params = dict(dataInicial=inicio.strftime("%Y%m%d"), dataFinal=HOJE.strftime("%Y%m%d"),
                      codigoModalidadeContratacao=modalidade, pagina=pagina, tamanhoPagina=50, **filtro)
        time.sleep(3)
        req = Request(BASE+"?"+urlencode(params), headers={"Accept":"application/json",
                      "User-Agent":"ObservatorioMogiGuacu/1.0 (consulta de dados publicos PNCP)"})
        with urlopen(req, timeout=18) as resp:
            if resp.status == 204:
                return
            dados = json.load(resp)
        for raw in dados["data"]:
            if "cnpj" in filtro and raw["orgaoEntidade"]["cnpj"] != PREF:
                raise ValueError("CNPJ divergente")
            x = normalize(raw, modalidade)
            if x:
                assert inicio.isoformat() <= x["publicado_em"] <= HOJE.isoformat()
                yield dict(x, inicio=hora(raw.get("dataAberturaProposta")),
                           fim=hora(raw.get("dataEncerramentoProposta")), conferido=QUANDO)
        if pagina >= dados["totalPaginas"]:
            return
    raise ValueError("Limite de páginas")

def coletar_avisos(avisos):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as w:
        p = w.chromium.launch(channel="chrome").new_page()
        p.goto("https://mogiguacu.sp.gov.br/editais/",wait_until="domcontentloaded")
        p.wait_for_timeout(5000)
        links = p.locator("a[href*='/editais/']").evaluate_all("""els=>els.map(e=>({
          url:e.href,titulo:e.innerText.trim(),texto:(e.closest('article')?.innerText||'').slice(0,900)
        }))""")
        novos = [x for x in links if x["url"].startswith("https://mogiguacu.sp.gov.br/editais/")
                  and len(x["url"].rstrip('/').split('/'))==5 and len(x["titulo"])>10]
        if not novos:
            raise ValueError("Nenhum aviso reconhecido")
        for x in novos:
            avisos[x["url"]] = dict(x,data=avisos.get(x["url"],{}).get("data",QUANDO))

def main():
    antigo = json.loads(ARQ.read_text()) if ARQ.exists() else {}
    compras = {x["id"]:x for x in antigo.get("registros", [])}
    avisos = {x["url"]:x for x in antigo.get("avisos", [])}
    falhas = []
    municipal = antigo.get("municipal")
    consulta = antigo.get("consulta")
    catalogo = json.loads((PASTA/"contratacoes_municipais.json").read_text())
    validar(catalogo)
    for x in catalogo["registros"]:
        if x["id"] not in compras or (x.get("atualizado_em") or "") > (compras[x["id"]].get("atualizado_em") or ""):
            if "fim_propostas" in x:
                x.update(inicio=hora(x.get("abertura_propostas")),fim=hora(x.get("fim_propostas")))
            atualizar(compras, x)
    try:
        coletar_avisos(avisos)
        municipal = QUANDO
    except Exception as e:
        print("Avisos:", str(e)[:200])
        falhas.append("Prefeitura")
    import os
    teste = os.getenv("GITHUB_EVENT_NAME")=="pull_request"
    try:
        for codigo in [6,4,8,9,1,2,3,5,7,10,11,12,13]:
            for filtro in [{"cnpj":PREF}]:
                lote = list(consultar(filtro,codigo))
                for item in lote:
                    atualizar(compras,item)
            if teste: break
        consulta = QUANDO
    except Exception as e:
        print("PNCP:",str(e)[:200])
        falhas.append("PNCP")
    print("Registros",len(compras),"Prefeitura",sum(x["cnpj_orgao"]==PREF for x in compras.values()),
          "avisos",len(avisos),"prazos",sum(bool(x.get("fim")) for x in compras.values()),"falhas",falhas)
    assert compras
    ARQ.write_text(json.dumps(dict(registros=list(compras.values()), avisos=list(avisos.values()),
                    falhas=falhas, municipal=municipal, consulta=consulta), ensure_ascii=False))


if __name__ == "__main__":
    main()
