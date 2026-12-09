"""Coleta somente metadados do feed RSS da Câmara Municipal.

RSS é notícia institucional, NÃO ata, voto, tramitação ou confirmação de
irregularidade. Não salva conteúdo integral de artigos nem faz classificação
automática dos autores/vereadores.
"""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path
from urllib.parse import urlparse
from urllib.request import Request, urlopen
from xml.etree import ElementTree as ET

SOURCE = "https://camaramogiguacu.sp.gov.br/feed/"
DEST = Path(__file__).resolve().parents[1] / "dados" / "noticias_oficiais.json"
MAX_BYTES = 1_000_000
ALLOWED = {"camaramogiguacu.sp.gov.br", "www.camaramogiguacu.sp.gov.br"}


def parse_feed(content: bytes) -> list[dict]:
    if b"<!DOCTYPE" in content.upper() or b"<!ENTITY" in content.upper():
        raise ValueError("Feed com entidades externas não aceitas")
    root = ET.fromstring(content)
    if root.tag != "rss" or root.get("version") != "2.0":
        raise ValueError("RSS versão 2.0 não encontrado")
    channel = root.find("channel")
    if channel is None:
        raise ValueError("RSS sem canal")
    records = []
    for item in channel.findall("item"):
        title = " ".join((item.findtext("title") or "").split())
        link = (item.findtext("link") or "").strip()
        pub = (item.findtext("pubDate") or "").strip()
        parsed = urlparse(link)
        if parsed.scheme != "https" or parsed.hostname not in ALLOWED:
            raise ValueError("Link fora do domínio oficial")
        if not title or len(title) > 250:
            raise ValueError("Título ausente ou excessivo")
        dt = parsedate_to_datetime(pub)
        if dt.tzinfo is None:
            raise ValueError("Data da publicação sem fuso")
        date_iso = dt.astimezone(timezone.utc).isoformat()
        records.append({
            "id": hashlib.sha256(link.encode("utf-8")).hexdigest()[:24],
            "titulo": title,
            "url": link,
            "publicado_em": date_iso,
            "tipo": "noticia_institucional",
            "fonte_feed": SOURCE,
            "aviso": "Notícia institucional; não comprova resultado formal de votação.",
        })
    if not records:
        raise ValueError("Feed vazio; não substituir o histórico")
    unique = {r["id"]: r for r in records}
    return sorted(unique.values(), key=lambda r: (r["publicado_em"], r["id"]), reverse=True)


def collect() -> int:
    req = Request(SOURCE, headers={
        "User-Agent": "ObservatorioMogiGuacu/0.6 (monitoramento de publicacoes oficiais)",
        "Accept": "application/rss+xml,application/xml,text/xml",
    })
    with urlopen(req, timeout=25) as response:
        if response.status != 200:
            raise ValueError("Resposta HTTP não satisfatória")
        raw = response.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise ValueError("Feed excedeu o limite de 1 MB")
    records = parse_feed(raw)
    old = json.loads(DEST.read_text(encoding="utf-8")) if DEST.exists() else {}
    by_id = {r["id"]: r for r in old.get("registros", [])}
    for row in records:
        by_id[row["id"]] = row
    merged = sorted(by_id.values(), key=lambda r: (r["publicado_em"], r["id"]), reverse=True)
    payload = {
        "schema": 1, "tipo": "noticias_institucionais",
        "fonte": SOURCE, "registros": merged,
        "aviso": "Manchetes não comprovam aprovação, autoria legislativa ou regularidade.",
    }
    DEST.parent.mkdir(parents=True, exist_ok=True)
    DEST.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"RSS oficial: {len(records)} entradas obtidas; {len(merged)} no histórico.")
    return 0


if __name__ == "__main__":
    raise SystemExit(collect())
