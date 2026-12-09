"""Coleta experimental de despesas mensais do TCE-SP: somente agregados auditáveis.

A API do TCE publica eventos distintos (empenhado, liquidado, pago, reforço,
anulação). Não somamos esses tipos para calcular uma "despesa total".
Não armazena nomes ou identificadores pessoais de fornecedores.
Nenhum arquivo é substituído se a resposta for incompatível ou vazia.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from collections import defaultdict
from datetime import datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path
from urllib.request import Request, urlopen

BASE = "https://transparencia.tce.sp.gov.br/api/json/despesas/mogi-guacu"
OUT = Path(__file__).resolve().parents[1] / "dados" / "financeiro"
EVENTS = {"Empenhado", "Liquidado", "Pago", "Reforço", "Anulação"}
MONTH_NAMES = ("Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho",
               "Julho", "Agosto", "Setembro", "Outubro", "Novembro", "Dezembro")
MAX_BYTES = 20_000_000


def parse_amount(value: str) -> Decimal:
    if not isinstance(value, str):
        raise ValueError("Valor monetário não textual")
    cleaned = value.strip().replace(".", "").replace(",", ".")
    if not cleaned or any(ch not in "0123456789-." for ch in cleaned):
        raise ValueError("Formato monetário inesperado")
    try:
        amount = Decimal(cleaned)
    except InvalidOperation as exc:
        raise ValueError("Valor monetário inválido") from exc
    if not amount.is_finite() or amount.as_tuple().exponent < -2:
        raise ValueError("Valor monetário inválido ou precisão inesperada")
    return amount


def summarize(payload: object, year: int, month: int, source: str, sha256: str) -> dict:
    if not isinstance(payload, list) or not payload:
        raise ValueError("A API não retornou uma lista não vazia; nenhum zero será inferido")
    sums = defaultdict(lambda: {"quantidade_eventos": 0, "total": Decimal("0.00")})
    for idx, record in enumerate(payload):
        if not isinstance(record, dict):
            raise ValueError(f"Registro {idx} não é objeto")
        fields = ("orgao", "mes", "evento", "nr_empenho", "dt_emissao_despesa", "vl_despesa")
        if any(not isinstance(record.get(k), str) or not record[k].strip() for k in fields):
            raise ValueError(f"Registro {idx} com campos obrigatórios ausentes")
        if record["mes"].strip().casefold() != MONTH_NAMES[month - 1].casefold():
            raise ValueError(f"Mês divergente no registro {idx}")
        try:
            issued = datetime.strptime(record["dt_emissao_despesa"], "%d/%m/%Y")
        except ValueError as exc:
            raise ValueError(f"Data inválida no registro {idx}") from exc
        if issued.year != year:
            raise ValueError(f"Exercício divergente no registro {idx}")
        kind = record["evento"].strip().capitalize()
        if kind not in EVENTS:
            raise ValueError(f"Evento desconhecido no registro {idx}: {kind}")
        org = " ".join(record["orgao"].split())
        if not org or len(org) > 150:
            raise ValueError(f"Órgão inválido no registro {idx}")
        amount = parse_amount(record["vl_despesa"])
        entry = sums[(org, kind)]
        entry["quantidade_eventos"] += 1
        entry["total"] += amount

    groups = [
        {
            "orgao": org,
            "evento": event,
            "quantidade_eventos": obj["quantidade_eventos"],
            "valor_total_reais": f"{obj['total']:.2f}",
        }
        for (org, event), obj in sorted(sums.items())
    ]
    return {
        "schema": 1,
        "tipo": "resumo_mensal_eventos_tce_sp",
        "municipio": "mogi-guacu",
        "exercicio": year,
        "mes": month,
        "url_fonte": source,
        "sha256_resposta": sha256,
        "quantidade_registros_origem": len(payload),
        "grupos": groups,
        "ressalvas": [
            "Os totais são separados por evento e órgão. Não somar empenhado, liquidado e pago.",
            "Empenho não comprova pagamento; pagamento não é contrato firmado.",
            "Eventos podem incluir reforços, anulações e retificações.",
            "Dados dependem de disponibilidade, cobertura e atualizações do TCE-SP.",
            "Totais agregados não demonstram irregularidade.",
        ],
    }


def collect(year: int, month: int, output: Path = OUT) -> Path:
    if not (2014 <= year <= datetime.now().year and 1 <= month <= 12):
        raise ValueError("Exercício ou mês inválidos")
    url = f"{BASE}/{year}/{month}"
    req = Request(url, headers={
        "User-Agent": "ObservatorioMogiGuacu/0.3 (levantamento publico, contato via repositorio GitHub)",
        "Accept": "application/json",
    })
    with urlopen(req, timeout=35) as response:
        if response.status != 200:
            raise ValueError(f"HTTP {response.status}")
        raw = response.read(MAX_BYTES + 1)
        if len(raw) > MAX_BYTES:
            raise ValueError("Resposta acima de 20 MB")
        ctype = response.headers.get("content-type", "")
        if "json" not in ctype.lower():
            raise ValueError("Resposta não parece ser JSON")
    records = json.loads(raw.decode("utf-8-sig"))
    digest = hashlib.sha256(raw).hexdigest()
    summary = summarize(records, year, month, url, digest)
    destination = output / str(year) / f"{month:02d}.json"
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"TCE-SP {year}-{month:02d}: {summary['quantidade_registros_origem']} eventos, "
          f"{len(summary['grupos'])} grupos. Nenhum registro pessoal armazenado.")
    return destination


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--ano", type=int, required=True)
    parser.add_argument("--mes", type=int, required=True)
    args = parser.parse_args()
    collect(args.ano, args.mes)
