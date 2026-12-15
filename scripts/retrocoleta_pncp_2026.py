"""Retrocoleta cuidadosa: um mês de 2026 por execução, com marcação de conclusão.

Falhas interrompem o processo sem avançar o mês. O workflow persiste catálogo,
progresso e painel documental juntos somente após validação completa.
"""
import argparse
import calendar
import json
from datetime import date, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from scripts.coletar_pncp_amplo import collect_all


def month_to_fetch(progress: object, today: date) -> int | None:
    if not isinstance(progress, dict) or progress.get("schema") != 1 or progress.get("ano") != 2026:
        raise ValueError("Controle histórico inválido")
    completed = progress.get("meses_concluidos")
    if not isinstance(completed, list) or len(completed) != len(set(completed)) or any(
        type(m) is not int or not 1 <= m <= 12 for m in completed
    ):
        raise ValueError("Meses históricos inconsistentes")
    # Da publicação mais recente para a mais antiga; somente meses inteiros.
    latest_complete = (today.month - 1 if today.year == 2026 else 12)
    if today.year < 2026:
        raise ValueError("Ainda não é 2026")
    for month in range(latest_complete, 0, -1):
        if month not in completed:
            return month
    return None


def run(catalog_path: Path, progress_path: Path, today: date | None = None):
    today = today or datetime.now(ZoneInfo("America/Sao_Paulo")).date()
    progress = (json.loads(progress_path.read_text(encoding="utf-8"))
                if progress_path.exists() else {"schema": 1, "ano": 2026, "meses_concluidos": []})
    month = month_to_fetch(progress, today)
    if month is None:
        print("Retrocoleta 2026 completa; nenhuma requisição necessária.")
        return
    last_day = calendar.monthrange(2026, month)[1]
    start, end = date(2026, month, 1), date(2026, month, last_day)
    # A API admite até 31 dias por janela.
    result = collect_all(start, end, catalog_path)
    if result.get("janela_ultima_consulta") != {"inicio": start.isoformat(), "fim": end.isoformat()}:
        raise ValueError("Janela efetivamente coletada diverge da programada")
    progress["meses_concluidos"] = sorted([*progress["meses_concluidos"], month])
    progress["ultima_janela_concluida"] = {
        "inicio": start.isoformat(), "fim": end.isoformat(),
        "registros_municipais": result["registros_ultima_consulta"],
    }
    progress_path.parent.mkdir(parents=True, exist_ok=True)
    progress_path.write_text(json.dumps(progress, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print("Retrocoleta validada:", month, "/2026; mês gravado no controle.")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--catalogo", type=Path, required=True)
    ap.add_argument("--progresso", type=Path, required=True)
    args = ap.parse_args()
    run(args.catalogo, args.progresso)
