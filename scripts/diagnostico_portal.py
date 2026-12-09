"""Diagnóstico limitado de fontes públicas do portal legislativo de Mogi Guaçu.

Não identifica matérias nem votos, não armazena dados pessoais, não executa JS.
Inspeciona só URLs de recursos e metadados técnicos das páginas públicas.
"""
from __future__ import annotations

import argparse
import json
import re
from html.parser import HTMLParser
from urllib.parse import urljoin, urlparse
from urllib.request import Request, urlopen

PORTAL = "https://sistema.camaramogiguacu.sp.gov.br"
SOURCES = {
    "pesquisa_materias": PORTAL + "/consultas/materia/pesquisa_materias",
    "calendario_sessoes": PORTAL + "/consultas/sessao_plenaria/sessao_plenaria_index_html",
    "noticias": "https://camaramogiguacu.sp.gov.br/category/noticias/",
    "rss": "https://camaramogiguacu.sp.gov.br/feed/",
}
ALLOWED = {"sistema.camaramogiguacu.sp.gov.br", "camaramogiguacu.sp.gov.br",
           "www.camaramogiguacu.sp.gov.br"}
MAX_BYTES = 900_000


class Discover(HTMLParser):
    def __init__(self):
        super().__init__()
        self.assets = []
        self.form_actions = []
        self.anchors = []
        self.has_login = False

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        if tag == "script" and values.get("src"):
            self.assets.append(values["src"])
        if tag == "form":
            self.form_actions.append(values.get("action", ""))
        if tag == "a" and values.get("href"):
            self.anchors.append(values["href"])
        if values.get("type") == "password":
            self.has_login = True


def same_origin_urls(urls, base):
    result = []
    for candidate in urls:
        url = urljoin(base, candidate)
        parsed = urlparse(url)
        if parsed.scheme == "https" and parsed.hostname in ALLOWED and url not in result:
            result.append(url)
    return result[:40]


def inspect_html(html, base):
    parser = Discover()
    parser.feed(html)
    return {
        "script_urls": same_origin_urls(parser.assets, base)[:20],
        "form_actions": same_origin_urls(parser.form_actions, base)[:10],
        "link_count": len(parser.anchors),
        "has_password_control": parser.has_login,
        "has_materia_hint": bool(re.search(r"mat[eé]rias?|tramit", html, re.I)),
    }


def fetch(source):
    req = Request(source, headers={"User-Agent": "ObservatorioMogiGuacu/0.5 (diagnostico de fontes publicas)",
                                   "Accept": "text/html,application/xml,application/rss+xml"})
    with urlopen(req, timeout=20) as response:
        ctype = response.headers.get("content-type", "").split(";")[0]
        body = response.read(MAX_BYTES + 1)
        if len(body) > MAX_BYTES:
            raise ValueError("Resposta acima do limite")
        return response.status, ctype, body


def run():
    output = {}
    for name, url in SOURCES.items():
        try:
            status, ctype, body = fetch(url)
            item = {"fonte": url, "http": status, "tipo_resposta": ctype, "bytes": len(body)}
            if "html" in ctype:
                item.update(inspect_html(body.decode("utf-8", errors="replace"), url))
            elif "xml" in ctype or "rss" in ctype:
                item["parece_rss"] = b"<rss" in body[:2000] or b"<feed" in body[:2000]
            output[name] = item
        except Exception as exc:
            output[name] = {"fonte": url, "erro_tecnico": type(exc).__name__,
                            "detalhe": str(exc)[:200]}
    print(json.dumps(output, ensure_ascii=False, indent=2))
    # Prospecção não significa capacidade de coletar votos nem tramitações.
    # Não grava arquivos de dados; relatórios detalhados ficam nos logs do Actions.
    return 0


if __name__ == "__main__":
    raise SystemExit(run())
