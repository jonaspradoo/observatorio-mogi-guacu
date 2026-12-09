"""Extrai itens legislativos explicitamente enumerados na primeira página das pautas.

Os registros representam apenas inclusão na ordem do dia. Não atestam votação,
aprovação, autoria de emendas, gastos nem andamento posterior dos projetos.
Requer pypdf (biblioteca aberta, sem IA): pip install -r scripts/requirements.txt
"""
from __future__ import annotations

import hashlib
import io
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlparse
from urllib.request import Request, urlopen

from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
PAUTAS = ROOT / "dados" / "pautas.json"
OUTPUT = ROOT / "dados" / "itens_pauta.json"
MAX_DOCS = 8  # limite deliberado para respeitar o portal; roda diariamente
MAX_PDF_BYTES = 12_000_000
ACCEPTED_HOSTS = {"camaramogiguacu.sp.gov.br", "www.camaramogiguacu.sp.gov.br"}
# Somente itens explicitamente listados no quadro "Ordem do Dia".
ITEM_RE = re.compile(
    r"\bItem\s+0*(\d{1,2})\s*[-–]\s*"
    r"(Projeto\s+de\s+(?:Lei\s+Complementar|Lei|Resolu[cç][aã]o|Decreto\s+Legislativo))"
    r"\s+n\s*[º°o.]?\s*(\d{1,5})\s*/\s*(20\d{2})\s*[-–]\s*"
    r"([^-–]+?)\s*[-–]\s*([A-Z]{2,8})\s*[-–]\s*"
    r"(.+?)(?=\s+Turno\s*:|\s+Item\s+0*\d{1,2}\s*[-–]|$)",
    flags=re.IGNORECASE | re.DOTALL,
)


def extract_items(text: str, source: dict, document_hash: str) -> list[dict]:
    """Captura só o bloco anterior à primeira linha de justificativa/anexos."""
    normalized = " ".join(text.replace("\u00a0", " ").split())
    if "ORDEM DO DIA" not in normalized.upper():
        return []
    records = []
    for m in ITEM_RE.finditer(normalized):
        position, kind, number, year, author, party, summary = m.groups()
        kind = " ".join(kind.split())
        author = " ".join(author.split())
        party = party.upper()
        summary = " ".join(summary.split())
        if not (author and summary and 4 <= len(summary) <= 2000):
            continue
        item_id = hashlib.sha256(
            f"{source['id']}|{int(position)}|{kind.lower()}|{int(number)}|{year}".encode()
        ).hexdigest()[:24]
        records.append({
            "id": item_id,
            "data_sessao": source["data_sessao"],
            "ordem": int(position),
            "tipo_materia": kind,
            "numero": int(number),
            "ano": int(year),
            "autor_informado": author,
            "partido_informado": party,
            "ementa": summary,
            "situacao": "incluido_na_pauta",
            "pauta_id": source["id"],
            "documento_url": source["documento_url"],
            "documento_sha256": document_hash,
            "pagina_evidencia": 1,
        })
    return records


def pdf_first_page(url: str) -> tuple[str, str]:
    parsed = urlparse(url)
    if parsed.scheme != "https" or parsed.hostname not in ACCEPTED_HOSTS:
        raise ValueError("Domínio de documento não permitido")
    req = Request(url, headers={
        "User-Agent": "ObservatorioMogiGuacu/0.2 (documentos publicos; coleta moderada)",
        "Accept": "application/pdf",
    })
    with urlopen(req, timeout=30) as response:
        body = response.read(MAX_PDF_BYTES + 1)
    if len(body) > MAX_PDF_BYTES or not body.startswith(b"%PDF"):
        raise ValueError("PDF ausente, inválido ou acima do limite")
    digest = hashlib.sha256(body).hexdigest()
    pdf = PdfReader(io.BytesIO(body), strict=False)
    if not pdf.pages:
        raise ValueError("PDF sem páginas")
    text = pdf.pages[0].extract_text() or ""
    if len(text.strip()) < 50:
        raise ValueError("Primeira página sem texto selecionável (talvez digitalizada)")
    return text, digest


def collect() -> int:
    if not PAUTAS.exists():
        print("Arquivo de pautas ausente; execute collect_pautas.py primeiro", file=sys.stderr)
        return 1
    try:
        entries = json.loads(PAUTAS.read_text(encoding="utf-8"))["registros"]
        sources = sorted(entries, key=lambda v: v["data_sessao"], reverse=True)[:MAX_DOCS]
        if not sources:
            raise ValueError("Não há pautas para analisar")
        previous = json.loads(OUTPUT.read_text(encoding="utf-8")) if OUTPUT.exists() else {}
        old_records = {r["id"]: r for r in previous.get("registros", [])}
        processed = 0
        failures = []
        for source in sources:
            try:
                text, digest = pdf_first_page(source["documento_url"])
                extracted = extract_items(text, source, digest)
                if not extracted:
                    raise ValueError("Sem itens reconhecíveis na primeira página")
                # Substitui registros da mesma pauta se PDF tiver sido alterado.
                old_records = {k: v for k, v in old_records.items() if v["pauta_id"] != source["id"]}
                old_records.update({r["id"]: r for r in extracted})
                processed += 1
            except Exception as exc:
                failures.append(f"{source['data_sessao']}: {type(exc).__name__}: {exc}")
        if processed == 0:
            raise ValueError("Nenhum PDF foi processado; dados anteriores preservados. " + "; ".join(failures))
        payload = {
            "fonte": "https://camaramogiguacu.sp.gov.br/pautas-das-sessoes/",
            "tipo": "itens_de_pauta",
            "metodologia": "Campos explicitamente inscritos na primeira página do PDF, sem interpretação da decisão.",
            "aviso": "Inclusão em pauta NÃO comprova aprovação, rejeição, votação nem vigência.",
            "registros": sorted(old_records.values(), key=lambda r: (r["data_sessao"], -r["ordem"]), reverse=True),
        }
        OUTPUT.parent.mkdir(parents=True, exist_ok=True)
        OUTPUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"PDFs processados: {processed}/{len(sources)}; itens acumulados: {len(payload['registros'])}")
        for failure in failures:
            print("AVISO " + failure, file=sys.stderr)
        return 0
    except (OSError, ValueError, KeyError, json.JSONDecodeError) as exc:
        print(f"Falha na coleta de itens: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(collect())
