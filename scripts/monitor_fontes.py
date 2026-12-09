"""Monitor documental de atualização de fontes públicas, sem inferir descumprimento.

Registra observação datada do acervo, última competência com linhas no arquivo
TCE-SP e, se reconhecível, a data de atualização exibida no portal TCE.
Não afirma entrega/atraso pela Prefeitura e não publica avaliações editoriais.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from datetime import date, datetime
from html import unescape
from html.parser import HTMLParser
from pathlib import Path
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo

from scripts.monitor_prefeitura import fetch_updates, PREFEITURA_URL, PortalMunicipalHttpError

BASE = Path(__file__).resolve().parents[1]
TZ = ZoneInfo("America/Sao_Paulo")
TCE_PANEL = "https://transparencia.tce.sp.gov.br/municipio/mogi-guacu/2026"
MAX_HTML = 1_500_000


class VisibleText(HTMLParser):
    def __init__(self):
        super().__init__()
        self.words = []
        self.ignored = 0

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self.ignored += 1

    def handle_endtag(self, tag):
        if tag in ("script", "style"):
            self.ignored = max(0, self.ignored - 1)

    def handle_data(self, value):
        if not self.ignored:
            self.words.append(value)


def extract_tce_update(html: str) -> str | None:
    parser = VisibleText()
    parser.feed(html)
    text = " ".join(" ".join(parser.words).split())
    # Fonte especifica rotulo "Despesa Detalhada" e coluna "Data de atualização".
    match = re.search(r"Despesa\s+Detalhada.{0,110}?(\d{2}/\d{2}/20\d{2})", text, re.I)
    if not match:
        return None
    try:
        return datetime.strptime(match.group(1), "%d/%m/%Y").date().isoformat()
    except ValueError:
        return None


def fetch_update() -> dict:
    req = Request(TCE_PANEL, headers={
        "User-Agent": "ObservatorioMogiGuacu/0.8 (inspecao de metadados publicos)",
        "Accept": "text/html",
    })
    with urlopen(req, timeout=25) as response:
        if response.status != 200:
            raise ValueError("Status HTTP inesperado")
        body = response.read(MAX_HTML + 1)
        if len(body) > MAX_HTML:
            raise ValueError("Resposta muito grande")
        if "html" not in response.headers.get("content-type", "").lower():
            raise ValueError("Tipo de conteudo nao HTML")
    update = extract_tce_update(body.decode("utf-8", errors="replace"))
    return {"data_atualizacao_exibida": update, "url": TCE_PANEL,
            "observacao": None if update else "Data de atualização não identificável no HTML."}


def monitor(finance: dict, other: dict, now: datetime, tce_meta: dict, prefeitura_meta: dict | None = None) -> dict:
    if finance.get("schema") != 1 or finance.get("exercicio") != 2026 or finance.get("status") != "experimental_nao_publicar":
        raise ValueError("Financeiro inválido")
    groups = finance.get("agregados")
    if not isinstance(groups, list) or not groups:
        raise ValueError("Agregados ausentes; não interpretar como competência zero")
    months = {row["mes"] for row in groups}
    if any(type(m) is not int or m not in range(1, 13) for m in months):
        raise ValueError("Competência fora do intervalo")
    if months != set(range(1, max(months)+1)):
        raise ValueError("Há meses ausentes no ZIP")
    digest = finance.get("sha256_zip")
    if not isinstance(digest, str) or not re.fullmatch(r"[a-f0-9]{64}", digest):
        raise ValueError("Checksum SHA256 inválido")
    published = tce_meta.get("data_atualizacao_exibida")
    if published:
        try:
            published_date = date.fromisoformat(published)
        except ValueError as exc:
            raise ValueError("Data de atualização inválida") from exc
        if published_date > now.date():
            raise ValueError("Data de atualização futura")
    previous = other.get("observacoes", []) if other else []
    if not isinstance(previous, list):
        raise ValueError("Histórico de observações inválido")
    changed = None if not previous else previous[-1]["arquivo_tce"]["sha256"] != digest
    observation = {
        "consultado_em": now.isoformat(),
        "arquivo_tce": {
            "exercicio": 2026,
            "ultimo_mes_com_registros": max(months),
            "meses_com_registros": sorted(months),
            "sha256": digest,
            "mudou_desde_ultima_consulta": changed,
            "fonte": finance["fonte"],
        },
        "pagina_tce": tce_meta,
        "pagina_prefeitura": prefeitura_meta,
        "interpretacao": "Competência observada no arquivo não demonstra prazo legal de envio ou atraso do órgão.",
    }
    # Preserva histórico de mudanças de snapshot: não duplica consultas da mesma data
    # com o mesmo conteúdo, mantendo no máximo 120 observações.
    observations = [x for x in previous if x.get("consultado_em", "")[:10] != now.date().isoformat()]
    observations.append(observation)
    observations = observations[-120:]
    return {
        "schema": 1,
        "tipo": "monitor_atualizacao_fontes",
        "ultima_consulta": observation,
        "observacoes": observations,
        "alerta_metodologico": "Não atribuir atraso à Prefeitura com base apenas em dados publicados pelo TCE-SP.",
    }


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument("--dados", type=Path, default=BASE / "dados")
    cli.add_argument("--arquivo", type=Path, default=None)
    cli.add_argument("--sem-painel", action="store_true", help="não consultar página TCE, somente observar ZIP")
    args = cli.parse_args()
    output = args.arquivo or args.dados / "monitor_fontes.json"
    finance = json.loads((args.dados / "financeiro/2026/resumo_zip.json").read_text(encoding="utf-8"))
    old = json.loads(output.read_text(encoding="utf-8")) if output.exists() else {}
    if args.sem_painel:
        meta = {"url": TCE_PANEL, "data_atualizacao_exibida": None,
                "observacao": "Consulta ao painel não realizada."}
    else:
        try:
            meta = fetch_update()
        except Exception as exc:
            meta = {"url": TCE_PANEL, "data_atualizacao_exibida": None,
                    "observacao": f"Painel indisponível: {type(exc).__name__}."}
    try:
        prefeitura_meta = fetch_updates()
        prefeitura_meta["status_acesso"] = "acessivel"
        prefeitura_meta["codigo_http"] = 200
    except PortalMunicipalHttpError as exc:
        prefeitura_meta = {
            "url": PREFEITURA_URL,
            "datas_atualizacao_exibidas": None,
            "ultima_competencia_despesa": None,
            "status_acesso": "acesso_negado" if exc.status in (401, 403) else "erro_http",
            "codigo_http": exc.status,
            "observacao": "A consulta automatizada foi recusada pelo servidor municipal. Não representa ausência de dados.",
        }
    except Exception as exc:
        prefeitura_meta = {
            "url": PREFEITURA_URL,
            "datas_atualizacao_exibidas": None,
            "ultima_competencia_despesa": None,
            "status_acesso": "indisponivel",
            "codigo_http": None,
            "observacao": f"Consulta municipal falhou: {type(exc).__name__}. Não representa ausência de dados.",
        }
    result = monitor(finance, old, datetime.now(TZ), meta, prefeitura_meta)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    obs = result["ultima_consulta"]
    print("Monitor salvo; última competência no ZIP:", obs["arquivo_tce"]["ultimo_mes_com_registros"],
          "| data exibida pelo TCE:", obs["pagina_tce"]["data_atualizacao_exibida"],
          "| mudou desde consulta anterior:", obs["arquivo_tce"]["mudou_desde_ultima_consulta"],
          "| datas prefeitura:", obs["pagina_prefeitura"].get("datas_atualizacao_exibidas"))


if __name__ == "__main__":
    main()
