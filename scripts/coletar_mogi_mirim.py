"""Coleta de Mogi Mirim; preserva cobertura de datas efetivamente consultadas."""
import argparse
import calendar
import json
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo
from scripts.coletar_pncp_amplo import collect_all
from scripts.collect_financeiro_zip import collect

ANO=2026
MUNICIPIO=3530805

def consolidar(janelas):
    spans=[]
    for j in janelas:
        a,b=date.fromisoformat(j["inicio"]),date.fromisoformat(j["fim"])
        if a.year!=ANO or b.year!=ANO or b<a:
            raise ValueError("Janela incompatível")
        spans.append((a,b))
    out=[]
    for a,b in sorted(spans):
        if out and a<=out[-1][1]+timedelta(days=1):
            out[-1]=(out[-1][0],max(out[-1][1],b))
        else:
            out.append((a,b))
    return [{"inicio":a.isoformat(),"fim":b.isoformat()} for a,b in out]

def pendentes(janelas,today):
    ultimo=12 if today.year>ANO else today.month-1
    for m in range(ultimo,0,-1):
        a=date(ANO,m,1); b=date(ANO,m,calendar.monthrange(ANO,m)[1])
        if not any(j["inicio"]<=a.isoformat() and j["fim"]>=b.isoformat() for j in janelas):
            yield a,b

def coletar_pncp(saida,today,inicio=None,fim=None,retro=2,fetch=collect_all):
    old=json.loads(saida.read_text()) if saida.exists() else {}
    if old and (old.get("municipio_ibge")!=MUNICIPIO or old.get("ano_publicacao")!=ANO):
        raise ValueError("Histórico incompatível")
    janelas=consolidar(old.get("janelas_concluidas",[old["janela_ultima_consulta"]] if old else []))
    def janela(a,b):
        nonlocal janelas
        result=fetch(a,b,saida,municipio=MUNICIPIO)
        expected={"inicio":a.isoformat(),"fim":b.isoformat()}
        if result.get("janela_ultima_consulta")!=expected or result.get("municipio_ibge")!=MUNICIPIO or result.get("ano_publicacao")!=ANO:
            raise ValueError("Consulta divergente")
        janelas=consolidar([*janelas,expected])
        result["janelas_concluidas"]=janelas
        tmp=saida.with_suffix(".tmp")
        tmp.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n")
        tmp.replace(saida)
    if inicio is not None:
        janela(inicio,fim)
    else:
        end=min(today,date(ANO,12,31))
        if end.year!=ANO:raise ValueError("Exercício ainda não iniciado")
        janela(max(date(ANO,1,1),end-timedelta(days=29)),end)
        for a,b in list(pendentes(janelas,today))[:retro]:
            janela(a,b)
    print("Janelas PNCP verificadas:",janelas,flush=True)

def main():
    p=argparse.ArgumentParser()
    p.add_argument("fonte",choices=["tce","pncp"])
    p.add_argument("--saida",type=Path,required=True)
    p.add_argument("--inicio",type=date.fromisoformat)
    p.add_argument("--fim",type=date.fromisoformat)
    p.add_argument("--retro",type=int,default=2)
    args=p.parse_args()
    today=datetime.now(ZoneInfo("America/Sao_Paulo")).date()
    if args.fonte=="tce":
        collect(args.saida,year=ANO,municipio="Mogi Mirim")
    else:
        if bool(args.inicio)!=bool(args.fim):p.error("informe as duas datas")
        if not 0<=args.retro<=12:p.error("retro deve estar entre 0 e 12")
        coletar_pncp(args.saida,today,args.inicio,args.fim,args.retro)
if __name__=="__main__":main()
