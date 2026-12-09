"""Lê apenas as datas de atualização exibidas pelo portal oficial da Prefeitura.

Não acessa dados privados, não extrai valores, não compara competência da
Prefeitura com a do TCE e não conclui cumprimento/descumprimento de prazo.
"""
from __future__ import annotations
import re
from datetime import datetime
from html.parser import HTMLParser
from urllib.request import Request, urlopen
from urllib.error import HTTPError

PREFEITURA_URL = "https://gpmodmogiguacu.intertecsolucoes.com.br/GPMODMGG/f?p=109:1:::::id_entidade:1"
MAX_BYTES = 1_500_000
CATEGORIES = ("Despesas", "Receita", "Folha de Pagamento", "Compras")


class PortalMunicipalHttpError(Exception):
    """HTTP público recusado pelo servidor, sem tentativa de contornar controles."""

    def __init__(self, status):
        self.status = status
        super().__init__(f"Portal municipal recusou requisição com HTTP {status}")



class TextOnly(HTMLParser):
    def __init__(self):
        super().__init__()
        self.chunks = []
        self.hidden = 0

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self.hidden += 1

    def handle_endtag(self, tag):
        if tag in ("script", "style"):
            self.hidden = max(0, self.hidden - 1)

    def handle_data(self, text):
        if not self.hidden:
            self.chunks.append(text)


def extract_updates(html: str) -> dict:
    parser = TextOnly()
    parser.feed(html)
    visible = " ".join(" ".join(parser.chunks).split())
    if len(visible) < 100:
        raise ValueError("Página municipal não reconhecida")
    results = {}
    # A página exibe as seções na ordem: Despesas, Receita, Folha e Compras.
    # Ignorar se não houver rótulos inequívocos e datas no interior da seção.
    patterns = [
        ("Despesas", r"\bDespesas\b"),
        ("Receita", r"\bReceita\b"),
        ("Folha de Pagamento", r"\bFolha de Pagamento\b"),
        ("Compras", r"\bCompras\b"),
    ]
    starts = []
    for name, pat in patterns:
        match = re.search(pat, visible, flags=re.I)
        if match is None:
            raise ValueError(f"Seção municipal ausente: {name}")
        starts.append((name, match.start()))
    if starts != sorted(starts, key=lambda x: x[1]):
        raise ValueError("Ordem das seções municipais mudou")
    for i, (name, start) in enumerate(starts):
        end = starts[i+1][1] if i+1 < len(starts) else min(len(visible), start+350)
        section = visible[start:end]
        matched = re.search(r"Atualizado\s+em\s*:\s*(\d{2}/\d{2}/20\d{2})\s+(\d{2}:\d{2}:\d{2})", section, flags=re.I)
        if matched is None:
            results[name] = None
            continue
        value = datetime.strptime(" ".join(matched.groups()), "%d/%m/%Y %H:%M:%S")
        results[name] = value.strftime("%Y-%m-%dT%H:%M:%S")
    if not any(v for v in results.values()):
        raise ValueError("Nenhuma data de atualização reconhecida")
    return results


def fetch_updates() -> dict:
    request = Request(PREFEITURA_URL, headers={
        "User-Agent": "ObservatorioMogiGuacu/0.9 (consulta-publica-de-datas)",
        "Accept": "text/html",
    })
    try:
        with urlopen(request, timeout=30) as response:
            if response.status != 200:
                raise PortalMunicipalHttpError(response.status)
            if "html" not in response.headers.get("content-type", "").lower():
                raise ValueError("Resposta municipal não é HTML")
            content = response.read(MAX_BYTES + 1)
            if len(content) > MAX_BYTES:
                raise ValueError("Página municipal excedeu limite")
    except HTTPError as exc:
        raise PortalMunicipalHttpError(exc.code) from None
    updates = extract_updates(content.decode("utf-8", errors="replace"))
    return {
        "url": PREFEITURA_URL,
        "datas_atualizacao_exibidas": updates,
        "fuso_horario_exibido": "não informado no painel",
        "ultima_competencia_despesa": None,
        "limite": "Datas exibidas não comprovam competência dos lançamentos nem cumprimento de prazo legal.",
    }
