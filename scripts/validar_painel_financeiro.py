"""Produz somente indicadores documentais aprovados por verificações determinísticas.

Este fluxo NÃO realiza aprovação editorial. Confere esquema, município, exercício,
órgãos, fases, competência, contagens e integridade do snapshot originado no TCE-SP.
Falha fechada: não substitui o último painel válido se algo estiver inconsistente.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from collections import defaultdict
from datetime import datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path
from zoneinfo import ZoneInfo

YEAR = 2026
SOURCE = "https://transparencia.tce.sp.gov.br/sites/default/files/csv/despesas-mogi-guacu-2026.zip"
SOURCE_TEMPLATE = "https://transparencia.tce.sp.gov.br/sites/default/files/csv/despesas-mogi-guacu-{year}.zip"
KINDS = ("Empenhado", "Valor Liquidado", "Valor Pago", "Anulação")
DISPLAY = KINDS[:3]
ORGANIZATIONS = (
    "CÂMARA MUNICIPAL DE MOGI GUAÇU",
    "FEG-FUNDAÇÃO EDUCACIONAL GUAÇUANA",
    "HOSPITAL MUNICIPAL DR. TABAJARA RAMOS",
    "PREFEITURA MUNICIPAL DE MOGI GUAÇU",
    "SAMAE-SERVIÇO AUTON. ÁGUA E ESGOTO",
)
SELECTED = {
    "prefeitura": "PREFEITURA MUNICIPAL DE MOGI GUAÇU",
    "hospital-municipal": "HOSPITAL MUNICIPAL DR. TABAJARA RAMOS",
}
MAX_RECORDS = 500_000
MAX_GROUPS = 1000


def checked_money(raw: object) -> Decimal:
    if not isinstance(raw, str) or not re.fullmatch(r"-?\d+\.\d{2}", raw):
        raise ValueError("Valor monetário fora do esquema aprovado")
    try:
        amount = Decimal(raw)
    except InvalidOperation as exc:
        raise ValueError("Valor monetário inválido") from exc
    if not amount.is_finite() or abs(amount) > Decimal("1000000000000"):
        raise ValueError("Valor monetário fora do limite")
    return amount


def validate(source: object, previous: object | None = None, now: datetime | None = None, year: int = YEAR) -> dict:
    if not isinstance(source, dict):
        raise ValueError("Snapshot TCE não é objeto")
    if (source.get("schema") != 1 or source.get("status") != "experimental_nao_publicar"
            or source.get("municipio") != "Mogi Guaçu" or source.get("exercicio") != year
            or source.get("fonte") != SOURCE_TEMPLATE.format(year=year)
            or not isinstance(source.get("sha256_zip"), str)
            or not re.fullmatch(r"[0-9a-f]{64}", source["sha256_zip"])):
        raise ValueError("Origem, exercício ou integridade do ZIP inválidos")
    row_count = source.get("quantidade_registros")
    groups = source.get("agregados")
    types = source.get("tipos_originais_tce")
    if (type(row_count) is not int or not 1 <= row_count <= MAX_RECORDS
            or not isinstance(groups, list) or not 1 <= len(groups) <= MAX_GROUPS
            or not isinstance(types, dict) or set(types) != set(KINDS)):
        raise ValueError("Contagens, agrupamentos ou tipos incompatíveis")

    observed_types = defaultdict(int)
    observed_months = set()
    observed_organizations = set()
    seen = set()
    lines = 0
    amount_by_org_kind = defaultdict(lambda: Decimal("0"))
    count_by_org_kind = defaultdict(int)
    months_by_org_kind = defaultdict(set)

    for item in groups:
        if not isinstance(item, dict):
            raise ValueError("Linha de agregado inválida")
        month = item.get("mes")
        org = item.get("orgao")
        kind = item.get("tipo_original")
        count = item.get("quantidade_linhas")
        if (type(month) is not int or month not in range(1, 13)
                or org not in ORGANIZATIONS or kind not in KINDS
                or type(count) is not int or count <= 0):
            raise ValueError("Órgão, mês, tipo ou quantidade incompatíveis")
        key = (month, org, kind)
        if key in seen:
            raise ValueError("Grupo mensal duplicado")
        seen.add(key)
        value = checked_money(item.get("valor_somado_reais"))
        # Tipos podem representar lançamentos de ajuste; não inferir liquidação contábil.
        if kind != "Anulação" and value < 0:
            raise ValueError("Fase com soma negativa requer conferência humana")
        observed_types[kind] += count
        observed_months.add(month)
        observed_organizations.add(org)
        lines += count
        amount_by_org_kind[(org, kind)] += value
        count_by_org_kind[(org, kind)] += count
        months_by_org_kind[(org, kind)].add(month)

    if lines != row_count or any(type(v) is not int or v != observed_types[k]
                                 for k, v in types.items()):
        raise ValueError("Contagens internas não reconciliadas")
    if observed_organizations != set(ORGANIZATIONS):
        raise ValueError("Órgãos declarados não conferem com a referência")
    max_month = max(observed_months)
    full_months = set(range(1, max_month + 1))
    if observed_months != full_months:
        raise ValueError("Lacuna na cobertura mensal")
    now = now or datetime.now(ZoneInfo("America/Sao_Paulo"))
    if now.year < year or (now.year == year and max_month > now.month):
        raise ValueError("Competência futura")
    # Cada uma das três fases exibidas deve estar presente em TODOS os meses do
    # órgão; registros ausentes não são tratados como valor zero.
    for org in SELECTED.values():
        for kind in DISPLAY:
            if months_by_org_kind[(org, kind)] != full_months:
                raise ValueError(f"Cobertura parcial de {org}, fase {kind}")

    if previous is not None:
        if (not isinstance(previous, dict) or previous.get("schema") != 1
                or previous.get("status") != "validado_automaticamente_com_ressalvas"
                or previous.get("ano") != year):
            raise ValueError("Painel anterior não confiável")
        prior = previous.get("ultimo_mes")
        if type(prior) is not int or not 1 <= prior <= max_month:
            raise ValueError("Regressão de competência; precisa de revisão")

    panels = {}
    for slug, org in SELECTED.items():
        panels[slug] = {
            "orgao": org,
            "eventos": {
                kind: {
                    "valor_reais": f"{amount_by_org_kind[(org, kind)]:.2f}",
                    "quantidade_linhas": count_by_org_kind[(org, kind)],
                }
                for kind in DISPLAY
            },
        }
    return {
        "schema": 1,
        "status": "validado_automaticamente_com_ressalvas",
        "ano": year,
        "ultimo_mes": max_month,
        "municipio": "Mogi Guaçu",
        "fonte": SOURCE_TEMPLATE.format(year=year),
        "sha256_zip": source["sha256_zip"],
        "registros_fonte": row_count,
        "gerado_em": now.isoformat(),
        "orgaos": panels,
        "metodologia": "Somas de eventos por tipo e por órgão; tipos não cumulativos entre si.",
        "aviso": "Validação automática estrutural; dados experimentais, sem aprovação editorial e sem inferir irregularidades.",
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ano", type=int, default=2026)
    ap.add_argument("--entrada", type=Path, required=True)
    ap.add_argument("--saida", type=Path, required=True)
    args = ap.parse_args()
    raw = json.loads(args.entrada.read_text(encoding="utf-8"))
    old = json.loads(args.saida.read_text(encoding="utf-8")) if args.saida.exists() else None
    result = validate(raw, previous=old, year=args.ano)
    # Atualização idempotente: mantém geração anterior se o ZIP oficial é o mesmo.
    if old and old["sha256_zip"] == result["sha256_zip"]:
        if {k: v for k, v in old.items() if k != "gerado_em"} != {
            k: v for k, v in result.items() if k != "gerado_em"
        }:
            raise ValueError("Mesmo ZIP originou dados incompatíveis; bloquear publicação")
        print("Painel validado sem alterações no ZIP; não regravar.")
        return
    args.saida.parent.mkdir(parents=True, exist_ok=True)
    args.saida.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Painel validado: {result['ultimo_mes']} meses; "
          f"{result['registros_fonte']} eventos na origem; "
          f"SHA256 ZIP {result['sha256_zip']}")


if __name__ == "__main__":
    main()
