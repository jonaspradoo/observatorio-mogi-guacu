"""Relatório interno de saúde da cobertura, sem acusar fontes por atraso.

Não dispara rede; usa exclusivamente snapshots públicos arquivados pelo projeto.
O resultado não indica a situação dos workflows em tempo real: apenas
cobertura e atualização do último arquivo disponível.
"""
from __future__ import annotations

import argparse
import json
from datetime import datetime, date
from pathlib import Path
from zoneinfo import ZoneInfo


def load(root: Path, rel: str):
    path = root / rel
    if not path.is_file():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def summarize(root: Path, now: datetime | None = None):
    now = now or datetime.now(ZoneInfo("America/Sao_Paulo"))
    year = now.year
    pncp = load(root, "pncp/contratacoes_municipais.json")
    retro = load(root, "pncp/retrocoleta_2026.json")
    finance = load(root, "financeiro/2026/painel_validado.json")
    pautas = load(root, "pautas.json")
    results = {}
    if pncp and pncp.get("schema") == 1:
        window = pncp.get("janela_ultima_consulta") or {}
        end = window.get("fim")
        lag = (now.date() - date.fromisoformat(end)).days if isinstance(end, str) else None
        results["pncp_2026"] = {
            "situacao": "recente" if lag is not None and 0 <= lag <= 7 else "verificar_atualizacao",
            "ultima_janela": window,
            "registros_armazenados": pncp.get("total_registros_historico"),
            "dias_desde_fim_da_janela": lag,
            "aviso": "Cobertura parcial das datas consultadas; não indica ausência de licitações.",
        }
    else:
        results["pncp_2026"] = {"situacao": "sem_snapshot"}

    if retro and retro.get("schema") == 1:
        months = retro.get("meses_concluidos", [])
        if not isinstance(months, list) or any(type(x) is not int or not 1 <= x <= 12 for x in months):
            raise ValueError("Controle da retrocoleta inválido")
        complete_candidates = list(range(1, 13)) if year > 2026 else list(range(1, now.month))
        results["retrocoleta_2026"] = {
            "situacao": "completa" if set(months) >= set(complete_candidates) else "parcial",
            "meses_concluidos": sorted(set(months)),
            "meses_pendentes": [m for m in complete_candidates if m not in months],
        }
    else:
        results["retrocoleta_2026"] = {"situacao": "sem_controle"}

    if finance and finance.get("schema") == 1:
        results["financeiro_2026"] = {
            "situacao": "snapshot_disponivel",
            "ultimo_mes": finance.get("ultimo_mes"),
            "registros_fonte": finance.get("registros_fonte"),
            "gerado_em": finance.get("gerado_em"),
            "nota": "Competência observada no TCE-SP não comprova atraso do órgão municipal.",
        }
    else:
        results["financeiro_2026"] = {"situacao": "sem_snapshot"}

    if pautas and isinstance(pautas.get("registros"), list):
        rows = pautas["registros"]
        results["camara_pautas"] = {
            "situacao": "snapshot_disponivel",
            "quantidade": len(rows),
            "data_mais_recente": max((r.get("data_sessao", "") for r in rows), default=None),
        }
    else:
        results["camara_pautas"] = {"situacao": "sem_snapshot"}

    if year > 2026:
        next_pncp = load(root, f"pncp/{year}/contratacoes_municipais.json")
        next_finance = load(root, f"financeiro/{year}/painel_validado.json")
        results["pncp_exercicio_corrente"] = {
            "ano": year,
            "situacao": "snapshot_disponivel" if next_pncp else "ainda_sem_snapshot",
            "registros": next_pncp.get("total_registros_historico") if next_pncp else None,
        }
        results["financeiro_exercicio_corrente"] = {
            "ano": year,
            "situacao": "snapshot_disponivel" if next_finance else "ainda_sem_snapshot",
        }
    return {
        "schema": 1,
        "status": "diagnostico_de_cobertura_nao_de_integridade_externa",
        "gerado_em": now.isoformat(),
        "fontes": results,
        "limite": "Este relatório não substitui logs GitHub Actions e não comprova atualidade ou completude de fontes externas.",
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--dados", type=Path, required=True)
    parser.add_argument("--saida", type=Path, required=True)
    args = parser.parse_args()
    report = summarize(args.dados)
    args.saida.parent.mkdir(parents=True, exist_ok=True)
    args.saida.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("Saúde de snapshots:", {k: v["situacao"] for k, v in report["fontes"].items()})


if __name__ == "__main__":
    main()
