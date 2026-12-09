"""Diagnóstico limitado de acessibilidade de portais públicos, sem contornar controles.

Imprime somente código HTTP, destino (apenas host), tipo de conteúdo, tamanho
de cabeçalho e erros da conexão; não segue endpoints privados nem autentica.
"""
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse

URLS = {
    "portal_municipal": "https://gpmodmogiguacu.intertecsolucoes.com.br/GPMODMGG/f?p=109:1:::::id_entidade:1",
    "raiz_intertec": "https://gpmodmogiguacu.intertecsolucoes.com.br/",
    "pagina_municipio": "https://digital.mogiguacu.sp.gov.br/",
    "tce_sp": "https://transparencia.tce.sp.gov.br/municipio/mogi-guacu/2026",
}
def probe(name, url):
    request = Request(url, headers={
        "User-Agent": "ObservatorioMogiGuacu/1.0 (consulta de metadados publicos)",
        "Accept": "text/html",
    })
    try:
        with urlopen(request, timeout=18) as response:
            response.read(128)
            return {
                "fonte": name,
                "http": response.status,
                "host_destino": urlparse(response.url).hostname,
                "tipo": response.headers.get("content-type", "").split(";")[0],
                "redirecionado": response.url != url,
            }
    except HTTPError as exc:
        return {
            "fonte": name, "http": exc.code,
            "host_destino": urlparse(exc.url).hostname,
            "erro": "HTTPError",
        }
    except URLError as exc:
        return {"fonte": name, "erro": "URLError", "motivo": type(exc.reason).__name__}
    except Exception as exc:
        return {"fonte": name, "erro": type(exc).__name__}
if __name__ == "__main__":
    for k, v in URLS.items():
        print(probe(k, v), flush=True)
