import requests,re
base='https://sistema.camaramogiguacu.sp.gov.br/@@'
for key in ['frequencia_parlamentar','votacao_nominal_materias','materia_ano_autor_tipo','materia_autor']:
 r=requests.get(base+key+'_relatorio_json?ano=2026&pagina=1&itens_por_pagina=25',timeout=35)
 print(key,r.status_code,r.text[:2100])
 if 'frequencia' in key:print([(x['cod_parlamentar'],x['nome_exibicao'],x['sgl_partido']) for x in r.json()['parlamentares']])
s=requests.get('https://camaramogiguacu.sp.gov.br/vereadores/').text
print(list(dict.fromkeys(re.findall(r'https://camaramogiguacu.sp.gov.br/wp-content/uploads/\d+/\d+/[\w.-]+(?:png|jpg|webp)',s)))[:50])
