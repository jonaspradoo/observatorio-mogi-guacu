from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
 b=pw.chromium.launch()
 for name in ['materiaAnoAutorTipo','votacaoNominalMaterias','frequenciaParlamentar','materiaAutor','fotos']:
  p=b.new_page()
  def show(r):
   if r.request.resource_type in ('xhr','fetch') and 'camaramogiguacu' in r.url:
    print(r.url, r.status, str(r.request.post_data)[:200],r.text()[:750])
  p.on('requestfinished',lambda req:show(req.response()))
  url='https://sistema.camaramogiguacu.sp.gov.br/relatorios_administrativos/'+name+'/'+name+'_novo_index_html'
  try:
   p.goto(url if name!='fotos' else 'https://camaramogiguacu.sp.gov.br/vereadores/',wait_until='domcontentloaded')
   p.wait_for_timeout(2000)
   print(name,p.locator('body').inner_text()[:650])
   if name=='fotos':print(p.locator('img').evaluate_all('els=>els.map(e=>[e.alt,e.src])')[:32])
   else:print(p.locator('select,button,input').evaluate_all('els=>els.map(e=>[e.id,e.innerText.slice(0,25),e.value])')[:20])
  except Exception as e:print(str(e)[:250])
  p.close()
