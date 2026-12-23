from playwright.sync_api import sync_playwright
from urllib.parse import urlencode
import json, datetime, pathlib, time
from zoneinfo import ZoneInfo
pasta=pathlib.Path("saida")
pasta.mkdir(exist_ok=True)
perfis=json.loads(pathlib.Path("lib/perfis.json").read_text())
hoje=datetime.datetime.now(ZoneInfo("America/Sao_Paulo")).date()
ano=2026
fim=min(hoje,datetime.date(ano,12,31)).strftime("%d/%m/%Y")
with sync_playwright() as pw:
 b=pw.chromium.launch(channel="chrome")
 p=b.new_page()
 p.goto('https://sistema.camaramogiguacu.sp.gov.br/relatorios_administrativos/materiaAutor/materiaAutor_novo_index_html',wait_until='domcontentloaded')
 def api(name,**params):
  url='/@@'+name+'_json?'+urlencode(params)
  data=p.evaluate('url=>fetch(url).then(r=>r.json())',url)
  assert data['ok']
  return data
 f=api('frequencia_parlamentar_relatorio',ano=ano)
 presenca={x['cod_parlamentar']:dict(**x['totais_ano'],suplente=bool(x['ind_suplente'])) for x in f['parlamentares']}
 votos=[]
 pagina=1
 while True:
  r=api('votacao_nominal_materias_relatorio',ano=ano,ordenar='data',direcao='desc',pagina=pagina,itens_por_pagina=25)
  for x in r['itens']:
   votos.append(dict(id=x['identificacao'],data=x['data'],texto=x['ementa'],sessao=x['sessao']+' · '+x['turno'],url=x['href'],sim=x['sim'],nao=x['nao'],abs=x['abstencao'],ausentes=x['ausentes'],resultado=x['resultado'],votos={y['nom_parlamentar']:y['voto'] for y in x['votos']},codigo=x['cod_votacao']))
  if pagina>=r['total_paginas']: break
  pagina+=1
 assert len(set(x['codigo'] for x in votos))==len(votos)==r['total_itens']
 print('Votações',len(votos))
 args=dict(dat_inicio="01/01/2026",dat_fim=fim)
 resumo=api("materia_autor_relatorio",**args)["resumos_por_autor"]
 materias={}
 for v in perfis:
  assert v["id"] in presenca
  autor,=[x for x in resumo if x["nom_autor"].strip()==v["nome"]]
  total=sum(x["qtde"] for x in autor["por_tipo"])
  vistos=set()
  for pagina in range(1,(total+99)//100+1):
   time.sleep(.5)
   d=api("materia_autor_relatorio",**args,hdn_cod_autor=autor["cod_autor"],incluir_detalhe=1,pagina=pagina,itens_por_pagina=100)["detalhe_paginado"]
   assert d["total_materias"]==total and d["pagina"]==pagina
   for x in d["materias"]:
    chave=x["cod_materia"]
    vistos.add(chave)
    item=materias.setdefault(chave,dict(id=f"{x['sgl_tipo_materia']} {x['num_ident_basica']}/{x['ano_ident_basica']}",tipo=x["des_tipo_materia"],texto=x["txt_ementa"] or "",url=x["href_materia"],autores=[]))
    item["autores"].append(v["id"])
  print(v["nome"],len(vistos),total)
  assert len(vistos)==total
 for x in list(materias.values())+votos:
  assert x["url"].startswith("https://sistema.camaramogiguacu.sp.gov.br/")
 print("Total único",len(materias))
 payload=dict(ano=ano,data=fim,presenca=presenca,materias=[materias[k] for k in sorted(materias,reverse=True)],votacoes=votos)
 (pasta/"2026.json").write_text(json.dumps(payload,ensure_ascii=False,separators=(",",":")))
