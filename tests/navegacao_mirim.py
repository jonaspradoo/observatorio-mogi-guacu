from playwright.sync_api import sync_playwright, expect
with sync_playwright() as pw:
    browser=pw.chromium.launch(channel="chrome")
    # Fixture isolada do portal: valida a integração da interface sem depender da rede.
    base="https://mogimirim.siscam.com.br"
    doc={"url":base+"/Documentos/Documento/1","titulo":"Indicação Nº 1/2026","texto":"Teste de matéria","autores":["Cinoê Duzo"],"coautores":[]}
    voto={"url":doc["url"],"titulo":doc["titulo"],"texto":doc["texto"],"fase":"Única","modalidade":"Simbólica","resultado":"Aprovado","totais":{"A favor":16},"votos":{}}
    fixture={"schema":1,"municipio_ibge":3530805,"ano":2026,"fonte":base+"/sessoes","consultado_em":"2026-12-24","total_catalogo":2,"pendentes":[],"sessoes":[{"url":base+"/Sessoes/Sessao/"+str(i),"titulo":"Sessão "+str(i),"data":"2026-12-0"+str(i),"presenca":{"CINOÊ DUZO":"Presentes" if i==1 else "Ausentes"},"materias":[doc],"votacoes":[voto]} for i in (1,2)]}
    for width in (375,1366):
        page=browser.new_page(viewport={"width":width,"height":850})
        page.route("**/dados/mogi-mirim/2026/mandatos.json",lambda route:route.fulfill(json=fixture,headers={"Access-Control-Allow-Origin":"*"}))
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
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        page.locator(".city-switch:visible").get_by_text("Mogi Guaçu").click()
        page.wait_for_url("http://localhost:3000/")
        expect(page.locator(".city-switch [aria-current=page]:visible")).to_have_count(1,timeout=15000)
        expect(page.locator(".city-switch [aria-current=page]:visible")).to_have_text("Mogi Guaçu",timeout=15000)
        expect(page.locator("#subsidios:visible").get_by_text("13 vereadores",exact=False).first).to_be_visible(timeout=15000)
    browser.close()
