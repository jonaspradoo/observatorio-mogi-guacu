"""Run only in a disposable CI checkout. No fixture enters the published build."""
import json
import subprocess
from pathlib import Path
from playwright.sync_api import sync_playwright

path = Path("lib/folha-executivo.json")
original = path.read_bytes()
def month(n):
    return dict(mes=f"2026-0{n}", completa=n<3, fonte="https://example.org",
        registros=[dict(pessoa="a", vinculo="1", nome="Teste A", cargo="Assessor I",
                        lotacao="gabinete",grupo="Assessores",bruto=n*10000,encargos=1000),
                   dict(pessoa="b", vinculo="2", nome="Teste B", cargo="Adjunto",
                        lotacao="administracao",grupo="Adjuntos",bruto=20000,encargos=None)])

with sync_playwright() as pw:
    browser = pw.chromium.launch(channel="chrome")
    path.write_text(json.dumps([month(i) for i in range(1,4)]))
    server = subprocess.Popen(["node_modules/.bin/next","dev","-p","3011"])
    try:
        subprocess.run(["curl","-fsS","--retry","8","--retry-connrefused","--retry-delay","1","http://localhost:3011/executivo"],stdout=subprocess.DEVNULL,check=True)
        for width in [375,1366]:
            page = browser.new_page(viewport={"width":width,"height":850})
            page.goto("http://localhost:3011/executivo",wait_until="networkidle")
            kpi = page.locator(".ex-kpis")
            assert "400,00" in kpi.inner_text() and "Pendente" in kpi.inner_text()
            assert page.locator(".ex-bar").count()==2
            page.locator(".ex-bar").first.click()
            page.locator("#folha select").last.select_option(label="Assessores")
            assert "110,00" in kpi.inner_text()
            page.locator("#folha input").fill("Teste B")
            assert page.locator(".ex-list>div").count()==0
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    finally:
        server.terminate()
        path.write_bytes(original)
        browser.close()
