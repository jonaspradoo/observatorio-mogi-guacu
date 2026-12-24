"""Coletas independentes, sem publicar fornecedores ou misturar cidades."""
import argparse
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo
from scripts.coletar_pncp_amplo import collect_all
from scripts.collect_financeiro_zip import collect

p=argparse.ArgumentParser()
p.add_argument("fonte", choices=["tce","pncp"])
p.add_argument("--saida",type=Path,required=True)
p.add_argument("--inicio",type=date.fromisoformat)
p.add_argument("--fim",type=date.fromisoformat)
args=p.parse_args()
today=datetime.now(ZoneInfo("America/Sao_Paulo")).date()
if args.fonte=="tce":
    collect(args.saida,year=2026,municipio="Mogi Mirim")
else:
    if bool(args.inicio)!=bool(args.fim):
        p.error("informe as duas datas")
    end=args.fim or min(today,date(2026,12,31))
    start=args.inicio or max(date(2026,1,1),end-timedelta(days=29))
    collect_all(start,end,args.saida,municipio=3530805)
