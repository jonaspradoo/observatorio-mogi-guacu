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
    inicio = HOJE - timedelta(days=29)
    for pagina in range(1, 21):
        params = dict(dataInicial=inicio.strftime("%Y%m%d"), dataFinal=HOJE.strftime("%Y%m%d"),
                      codigoModalidadeContratacao=modalidade, pagina=pagina, tamanhoPagina=50, **filtro)
        time.sleep(3)
        req = Request(BASE+"?"+urlencode(params), headers={"Accept":"application/json",
                      "User-Agent":"ObservatorioMogiGuacu/1.0 (consulta de dados publicos PNCP)"})
        with urlopen(req, timeout=35) as resp:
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

def main():
    antigo = json.loads(ARQ.read_text()) if ARQ.exists() else {}
    compras = {x["id"]:x for x in antigo.get("registros", [])}
    avisos = {}
    falhas = []
    municipal = antigo.get("municipal")
    consulta = antigo.get("consulta")
    registros = []
    for caminho in [PASTA/"contratacoes_municipais.json", *PASTA.glob("20??/contratacoes_municipais.json")]:
        catalogo = json.loads(caminho.read_text())
        validar(catalogo)
        registros.extend(catalogo["registros"])
    for x in registros:
        if x["id"] not in compras or ("fim_propostas" in x and "fim" not in compras[x["id"]]) or (x.get("atualizado_em") or "") > (compras[x["id"]].get("atualizado_em") or ""):
            if "fim_propostas" in x:
                x.update(inicio=hora(x.get("abertura_propostas")),fim=hora(x.get("fim_propostas")))
            atualizar(compras, x)
    # Primeira leitura pública conferida antes da ativação da rotina.
    raw = json.loads(Path("scripts/pncp_inicial.json").read_text())
    if raw["numeroControlePNCP"] not in compras:
        item = normalize(raw, 6)
        assert item and item["cnpj_orgao"] == PREF
        atualizar(compras, dict(item, inicio=hora(raw["dataAberturaProposta"]),
                               fim=hora(raw["dataEncerramentoProposta"]),conferido="2026-12-23"))
    import os
    teste = os.getenv("GITHUB_EVENT_NAME")=="pull_request"
    erros = 0
    for codigo in [6,4,8,9,1,2,3,5,7,10,11,12,13]:
        try:
            lote = list(consultar({"cnpj":PREF},codigo))
            for item in lote:
                atualizar(compras,item)
        except Exception as e:
            print("PNCP:",codigo,str(e)[:200])
            erros += 1
            if erros >= 2 or getattr(e,"code",None)==429:
                break
        if teste:
            break
    if erros:
        falhas.append("PNCP")
    elif not teste:
        consulta = QUANDO
    print("Registros",len(compras),"Prefeitura",sum(x["cnpj_orgao"]==PREF for x in compras.values()),
          "avisos",len(avisos),"prazos",sum(bool(x.get("fim")) for x in compras.values()),"falhas",falhas)
    assert compras
    ARQ.write_text(json.dumps(dict(registros=list(compras.values()), avisos=list(avisos.values()),
                    falhas=falhas, municipal=municipal, consulta=consulta), ensure_ascii=False))


if __name__ == "__main__":
    main()
