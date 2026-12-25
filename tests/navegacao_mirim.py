from playwright.sync_api import sync_playwright, expect
with sync_playwright() as pw:
    browser=pw.chromium.launch(channel="chrome")
    # Fixture isolada do portal: valida a integração da interface sem depender da rede.
    base="https://mogimirim.siscam.com.br"
    doc={"url":base+"/Documentos/Documento/1","titulo":"Indicação Nº 1/2026","texto":"Teste de matéria","autores":["Cinoê Duzo"],"coautores":[]}
    voto={"url":doc["url"],"titulo":doc["titulo"],"texto":doc["texto"],"fase":"Única","modalidade":"Simbólica","resultado":"Aprovado","totais":{"A favor":16},"votos":{}}
    fixture={"schema":1,"municipio_ibge":3530805,"ano":2026,"fonte":base+"/sessoes","consultado_em":"2026-12-24","total_catalogo":2,"pendentes":[],"sessoes":[{"url":base+"/Sessoes/Sessao/"+str(i),"titulo":"Sessão "+str(i),"data":"2026-12-0"+str(i),"presenca":{"CINOÊ DUZO":"Presentes" if i==1 else "Ausentes"},"materias":[doc],"votacoes":[voto]} for i in (1,2)]}
    prefeitura="PREFEITURA MUNICIPAL DE MOGI MIRIM"
    camara="CÂMARA MUNICIPAL DE MOGI MIRIM"
    tce={"municipio":"Mogi Mirim","exercicio":2026,"fonte":"https://transparencia.tce.sp.gov.br/sites/default/files/csv/despesas-mogi-mirim-2026.zip","quantidade_registros":4,"agregados":[{"mes":m,"orgao":o,"tipo_original":f,"quantidade_linhas":1,"valor_somado_reais":v} for m,o,f,v in [(1,prefeitura,"Valor Pago","1000.00"),(2,prefeitura,"Valor Pago","2000.00"),(1,prefeitura,"Empenhado","5000.00"),(1,camara,"Valor Pago","500.00")]]}
    def compra(n,cnpj,org,val,hom,obj):
        return {"municipio_ibge_unidade":3530805,"id":cnpj+"-1-"+str(n)+"/2026","cnpj_orgao":cnpj,"orgao":org,"unidade":org,"objeto":obj,"publicado_em":"2026-12-0"+str(n),"modalidade":"Pregão","situacao_informada":"Divulgada no PNCP","valor_estimado":val,"valor_homologado":hom,"url_documental":"https://pncp.gov.br/app/editais/"+cnpj+"/2026/"+str(n)}
    pncp={"municipio_ibge":3530805,"ano_publicacao":2026,"janela_ultima_consulta":{"inicio":"2026-12-01","fim":"2026-12-24"},"janelas_concluidas":[{"inicio":"2026-11-01","fim":"2026-12-24"}],"total_registros_historico":2,"registros":[compra(1,"45332095000189",prefeitura,"1000.0",None,"Material"),compra(2,"49626864000102",camara,"500.50","400.0","Equipamento")]}
    for width in (375,1366):
        page=browser.new_page(viewport={"width":width,"height":850})
        page.route("**/dados/mogi-mirim/2026/mandatos.json",lambda route:route.fulfill(json=fixture,headers={"Access-Control-Allow-Origin":"*"}))
        page.route("**/dados/mogi-mirim/2026/tce.json",lambda route:route.fulfill(json=tce,headers={"Access-Control-Allow-Origin":"*"}))
        page.route("**/dados/mogi-mirim/2026/pncp.json",lambda route:route.fulfill(json=pncp,headers={"Access-Control-Allow-Origin":"*"}))
        page.goto("http://localhost:3000/")
        page.locator(".city-switch").get_by_text("Mogi Mirim").click()
        page.wait_for_url("**/mogi-mirim")
        expect(page.locator(".city-switch [aria-current=page]:visible")).to_have_count(1,timeout=15000)
        expect(page.locator(".city-switch [aria-current=page]:visible")).to_have_text("Mogi Mirim",timeout=15000)
        page.wait_for_load_state("networkidle")
        expect(page.locator("#vereadores:visible .mg-card")).to_have_count(17)
        assert "17 vereadores" in page.locator("#subsidios:visible").inner_text()
        page.locator("#vereadores:visible input").fill("Cinoe")
        expect(page.locator("#vereadores:visible .mg-card")).to_have_count(1)
        page.locator("#vereadores:visible .mg-btn").click()
        expect(page.locator("#vereadores:visible .mg-btn")).to_have_attribute("aria-expanded","true")
        expect(page.locator("#vereadores:visible").get_by_text("Ficha oficial na Câmara ↗")).to_be_visible()
        card=page.locator("#vereadores:visible .mg-card")
        expect(card.locator("dl div").filter(has_text="Propostas").locator("dd")).to_have_text("1")
        expect(card.locator("dl div").filter(has_text="Presenças").locator("dd")).to_have_text("1/2")
        expect(card.locator("dl div").filter(has_text="Votos nominais identificados").locator("dd")).to_have_text("—")
        page.locator("#atividade:visible").get_by_label("Tipo de atividade").select_option("votacoes")
        expect(page.locator("#atividade:visible")).to_contain_text("2 registros de votação")
        page.locator("#atividade:visible details").first.locator("summary").click()
        expect(page.locator("#atividade:visible").get_by_text("A fonte não identifica votos individuais neste registro.").first).to_be_visible()
        gastos=page.locator("#despesas:visible")
        expect(gastos).to_contain_text("4 lançamentos contábeis")
        gastos.get_by_label("Órgão da despesa").select_option(prefeitura)
        gastos.get_by_label("Mês da despesa").select_option("1")
        expect(gastos.locator(".mirim-kpi")).to_contain_text("1.000,00")
        gastos.get_by_label("Fase da despesa").select_option("Empenhado")
        expect(gastos.locator(".mirim-kpi")).to_contain_text("5.000,00")
        pn=page.locator("#licitacoes:visible")
        expect(pn).to_contain_text("01/11/2026 a 24/12/2026")
        pn.get_by_label("Órgão da compra").select_option("45332095000189")
        expect(pn.locator(".mirim-table details")).to_have_count(1)
        expect(pn.locator(".mirim-table details")).to_contain_text("Material")
        pn.locator(".mirim-table summary").click()
        expect(pn.locator(".mirim-table details dd").last).to_have_text("—")
        exe=page.locator("#executivo:visible")
        expect(exe.locator(".mirim-roster article")).to_have_count(18)
        exe.get_by_label("Buscar secretaria ou responsável").fill("Mauro Zeuri")
        expect(exe.locator(".mirim-roster article")).to_have_count(2)
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        page.locator(".city-switch:visible").get_by_text("Mogi Guaçu").click()
        page.wait_for_url("http://localhost:3000/")
        expect(page.locator(".city-switch [aria-current=page]:visible")).to_have_count(1,timeout=15000)
        expect(page.locator(".city-switch [aria-current=page]:visible")).to_have_text("Mogi Guaçu",timeout=15000)
        expect(page.locator("#subsidios:visible").get_by_text("13 vereadores",exact=False).first).to_be_visible(timeout=15000)
    browser.close()
