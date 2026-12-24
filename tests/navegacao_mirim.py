from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    browser=pw.chromium.launch(channel="chrome")
    for width in (375,1366):
        page=browser.new_page(viewport={"width":width,"height":850})
        page.goto("http://localhost:3000/")
        page.locator(".city-switch").get_by_text("Mogi Mirim").click()
        page.wait_for_url("**/mogi-mirim")
        assert page.locator(".city-switch [aria-current=page]").inner_text()=="Mogi Mirim"
        assert page.locator("#vereadores .mg-card").count()==17
        assert "17 vereadores" in page.locator("#subsidios").inner_text()
        page.locator("#vereadores input").fill("Cinoe")
        assert page.locator("#vereadores .mg-card").count()==1
        page.locator("#vereadores .mg-btn").click()
        assert page.get_by_text("Indicadores em apuração.",exact=True).is_visible()
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        page.locator(".city-switch").get_by_text("Mogi Guaçu").click()
        assert page.locator("#subsidios").get_by_text("13 vereadores",exact=False).first.is_visible()
    browser.close()
