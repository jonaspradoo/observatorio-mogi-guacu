from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    browser = pw.chromium.launch(channel="chrome", args=["--no-sandbox"])
    for width in (375, 1366):
        page = browser.new_page(viewport={"width": width, "height": 850})
        page.goto("http://localhost:3000/executivo")
        assert page.locator("article").count() == 23
        assert page.get_by_text("Já contado no gabinete").count() == 2
        values = page.locator(".exec-total").inner_text()
        assert all(n in values for n in ("288.800,00","290.800,00","3.465.600,00","3.489.600,00")), values
        page.wait_for_load_state("networkidle")
        busca = page.locator("#pastas input")
        busca.fill("educacao")
        assert page.locator("#pastas article").count() == 1
        busca.fill("Gabriel Revelin")
        assert "Governo" in page.locator("#pastas article").inner_text()
        busca.fill("")
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    browser.close()
