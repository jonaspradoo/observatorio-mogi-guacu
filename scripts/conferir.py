from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
 b=pw.chromium.launch()
 for name in ['materiaAnoAutorTipo','votacaoNominalMaterias','frequenciaParlamentar','materiaAutor','fotos']:
  p=b.new_page()
  def show(r):
   if r.request.resource_type in ('xhr','fetch') and 'camaramogiguacu' in r.url:
    print(r.url, r.status, str(r.request.post_data)[:200],r.text()[:2450])
    if "parlamentares" in r.text(): print([(x["cod_parlamentar"],x["nome_exibicao"]) for x in r.json()["parlamentares"]])
  p.on('requestfinished',lambda req:show(req.response()))
  url='https://sistema.camaramogiguacu.sp.gov.br/relatorios_administrativos/'+name+'/'+name+'_novo_index_html'
  try:
   p.goto(url if name!='fotos' else 'https://camaramogiguacu.sp.gov.br/vereadores/',wait_until='domcontentloaded')
   p.wait_for_timeout(3700)
   if name=='materiaAutor':
    p.evaluate("document.querySelector('#mar-autor').tomselect.setValue(document.querySelector('#mar-autor').tomselect.options[Object.keys(document.querySelector('#mar-autor').tomselect.options).find(k=>document.querySelector('#mar-autor').tomselect.options[k].text.includes('TOF'))]?.value || '90')")
    p.locator('#mar-det').click()
    p.wait_for_timeout(3500)
   print(name)
   if name=='fotos':print(p.locator('img').evaluate_all('els=>els.map(e=>[e.dataset.src||e.src])')[:32])
   else:print(p.locator('button[id]').evaluate_all('els=>els.map(e=>[e.id,e.innerText.slice(0,25),e.value])')[:20])
  except Exception as e:print(str(e)[:250])
  p.close()
