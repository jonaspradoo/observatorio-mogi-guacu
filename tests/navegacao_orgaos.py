from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    browser = pw.chromium.launch(channel="chrome")
    for width in [375, 1366]:
        page = browser.new_page(viewport={"width":width,"height":850})
        for slug in ["hospital-municipal","prefeitura","camara-municipal"]:
            page.goto("http://localhost:3000/orgaos/"+slug)
            page.locator(".og-row").first.wait_for(timeout=30000)
            assert page.locator(".og-row").count()==3
            for aba in ["licitacoes","fontes","atividade" if slug=="camara-municipal" else "despesas","resumo"]:
                page.locator('.og-nav a[href="#'+aba+'"]').click()
                page.locator('.og-nav a[href="#'+aba+'"][aria-current]').wait_for()
                if aba=="licitacoes":
                    page.locator(".og-row summary").first.click()
                    page.locator(".og-more a").first.wait_for()
                    page.get_by_label("Buscar compra").fill("zzz_sem_resultado_zzz")
                    assert page.locator(".og-row").count()==0
                    page.get_by_text("Limpar filtros").click()
                    page.locator(".og-row").first.wait_for()
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), (width,slug,aba)
            print("OK",width,slug,page.locator(".og-cards").inner_text())
        page.close()
