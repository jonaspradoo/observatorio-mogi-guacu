"""Verifica disponibilidade do Diário Oficial de Mogi Guaçu sem extrair atos."""
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse

URLS = {
    "diario_edicoes": "https://www.imprensaoficialmunicipal.com.br/mogi_guacu",
    "diario_pesquisa": "https://www.imprensaoficialmunicipal.com.br/pesquisar.php?c=mogi_guacu",
}
def probe():
    for name, url in URLS.items():
        req = Request(url, headers={
            "Accept": "text/html", "User-Agent": "ObservatorioMogiGuacu/1.1 (acesso dados publicos)",
        })
        try:
            with urlopen(req, timeout=20) as res:
                data = res.read(600_000)
                text = data.decode("utf-8", errors="replace")
                print(name, "HTTP", res.status, "bytes_amostra", len(data),
                      "dominio", urlparse(res.url).hostname,
                      "indicacao_edicoes", "Edições" in text or "Edições Veiculadas" in text)
        except HTTPError as exc:
            print(name, "HTTP", exc.code)
        except URLError as exc:
            print(name, "rede_indisponivel", type(exc.reason).__name__)

if __name__ == "__main__":
    probe()
