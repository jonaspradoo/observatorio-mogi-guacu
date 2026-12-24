"""Coleta ampliada PNCP: todas as modalidades catalogadas e todos os órgãos municipais.

A consulta é filtrada pela localização da unidade, mas somente registros de esfera
municipal, Executivo/Legislativo, são persistidos. Foco documental; não conclui
despesa paga, existência de irregularidades ou completude de publicações.
"""
from __future__ import annotations

import argparse
import json
from collections import Counter
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

from scripts.coletar_pncp import MUNICIPIO, BASE, normalize, request_page

MODALIDADES = tuple(range(1, 14))  # 1..13 conforme tabela de domínio PNCP
MAX_PAGES_PER_MODALITY = 20
DEFAULT = Path(__file__).resolve().parents[1] / "dados/pncp/contratacoes_municipais.json"


def collect_all(start: date, end: date, output: Path = DEFAULT, modalities=MODALIDADES, municipio=MUNICIPIO):
    if municipio not in (3530706, 3530805) or (municipio != MUNICIPIO and output == DEFAULT):
        raise ValueError("Município ou destino inválido")
    kwargs = {} if municipio == MUNICIPIO else {"municipio": municipio}
    if end < start or (end - start).days > 30 or start.year != end.year or start.year < 2026:
        raise ValueError("Janela inválida: até 31 dias")
    if end > datetime.now(ZoneInfo("America/Sao_Paulo")).date():
        raise ValueError("Janela inclui data futura")
    if tuple(modalities) != MODALIDADES:
        raise ValueError("Coleta parcial de modalidades não é permitida nesta rotina")
    collected = {}
    per_modality = []
    for code in modalities:
        page = 1
        pages = None
        municipal = 0
        excluded = 0
        fora_municipio = 0
        while True:
            response = request_page(start, end, page, modalidade=code, **kwargs)
            if not isinstance(response, dict) or not isinstance(response.get("data"), list):
                raise ValueError(f"Esquema de resposta PNCP inválido na modalidade {code}")
            total = response.get("totalPaginas")
            if type(total) is not int or not 0 <= total <= MAX_PAGES_PER_MODALITY:
                raise ValueError(f"Paginação não verificável na modalidade {code}")
            if pages is None:
                pages = total
            elif pages != total:
                raise ValueError("Número de páginas alterado durante a coleta")
            if page > pages and response["data"]:
                raise ValueError("Página inesperada sem paginação declarada")
            for raw in response["data"]:
                item = normalize(raw, modalidade=code)
                if item is None:
                    excluded += 1
                    continue
                if not start.isoformat() <= item["publicado_em"] <= end.isoformat():
                    raise ValueError("Data publicada fora do período")
                previous = collected.get(item["id"])
                if previous is not None and previous != item:
                    raise ValueError("Identificador PNCP duplicado com dados conflitantes")
                collected[item["id"]] = item
                municipal += 1
            if page >= pages:
                break
            page += 1
        per_modality.append({
            "codigo": code, "paginas": pages, "registros_municipais": municipal,
            "registros_outras_esferas": excluded,
            **({"registros_fora_municipio": fora_municipio} if municipio != MUNICIPIO else {}),
        })
    old = json.loads(output.read_text(encoding="utf-8")) if output.exists() else {}
    if old and (old.get("schema") != 1 or old.get("status") != "catalogo_municipal_experimental"
                or old.get("municipio_ibge") != municipio
                or old.get("ano_publicacao", start.year) != start.year):
        raise ValueError("Histórico incompatível; não sobrescrever")
    merged = {r["id"]: r for r in old.get("registros", [])}
    merged.update(collected)
    records = sorted(merged.values(), key=lambda x: (x["publicado_em"], x["id"]), reverse=True)
    orgs = {}
    for r in records:
        cnpj = r["cnpj_orgao"]
        orgs[cnpj] = {"cnpj": cnpj, "nome": r["orgao"], "poder": r["poder"]}
    summary = Counter(r["cnpj_orgao"] for r in records)
    result = {
        "schema": 1,
        "status": "catalogo_municipal_experimental",
        "fonte": BASE, "municipio_ibge": municipio,
        "ano_publicacao": start.year,
        "modalidades_consultadas": list(MODALIDADES),
        "janela_ultima_consulta": {"inicio": start.isoformat(), "fim": end.isoformat()},
        "registros_ultima_consulta": len(collected),
        "consulta_por_modalidade": per_modality,
        "total_registros_historico": len(records),
        "orgaos_encontrados": [
            dict(orgs[cnpj], registros=len_records) for cnpj, len_records in sorted(summary.items())
        ],
        "registros": records,
        "limites": [
            "Cobertura restrita às datas efetivamente consultadas; não equivale a todas as contratações históricas.",
            "Todos os códigos de modalidade 1-13 foram consultados, mas registros não publicados no PNCP não aparecem.",
            "Órgãos são identificados por CNPJ e esfera; unidades municipais podem diferir da administração direta.",
            "Valores publicados, inclusive 0, não significam valores pagos ou custo nulo.",
            "Nenhuma suspeita de irregularidade é inferida automaticamente.",
        ],
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print("PNCP ampliado:", len(collected), "registros na janela;",
          len(records), "no histórico;", len(orgs), "órgãos municipais encontrados")
    print("Consultas por modalidade:", [(p["codigo"], p["registros_municipais"],
                                      p["registros_outras_esferas"]) for p in per_modality])
    return result


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--dias", type=int, default=14)
    ap.add_argument("--inicio", type=date.fromisoformat)
    ap.add_argument("--fim", type=date.fromisoformat)
    ap.add_argument("--saida", type=Path, default=DEFAULT)
    options = ap.parse_args()
    if not 1 <= options.dias <= 30:
        raise ValueError("Janela deve conter 1-30 dias")
    today = datetime.now(ZoneInfo("America/Sao_Paulo")).date()
    if (options.inicio is None) != (options.fim is None):
        raise ValueError("Informe --inicio e --fim em conjunto")
    if options.inicio:
        collect_all(options.inicio, options.fim, options.saida)
    else:
        collect_all(max(date(today.year, 1, 1), today - timedelta(days=options.dias-1)), today, options.saida)
