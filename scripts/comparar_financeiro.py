"""Comparativos financeiros para triagem, com fontes e períodos equivalentes.

Somente valores de um tipo por vez e somente o órgão Prefeitura. Não equiparar
somas de eventos do TCE-SP com a despesa consolidada do município.
"""
from __future__ import annotations
from decimal import Decimal, InvalidOperation
from urllib.parse import urlparse

HOST = "transparencia.tce.sp.gov.br"
PREFEITURA = "PREFEITURA MUNICIPAL DE MOGI GUAÇU"
EVENTS = ("Empenhado", "Valor Liquidado", "Valor Pago", "Anulação", "Reforço")
ORGANS = {
    "CÂMARA MUNICIPAL DE MOGI GUAÇU",
    "FEG-FUNDAÇÃO EDUCACIONAL GUAÇUANA",
    "HOSPITAL MUNICIPAL DR. TABAJARA RAMOS",
    PREFEITURA,
    "SAMAE-SERVIÇO AUTON. ÁGUA E ESGOTO",
}


def verify_year(data, year):
    if not isinstance(data, dict) or data.get("schema") != 1:
        raise ValueError("Esquema financeiro incompatível")
    if data.get("status") != "experimental_nao_publicar" or data.get("exercicio") != year:
        raise ValueError("Ano ou status da fonte incorretos")
    expected = f"https://{HOST}/sites/default/files/csv/despesas-mogi-guacu-{year}.zip"
    if data.get("fonte") != expected:
        raise ValueError("URL financeira não corresponde ao exercício")
    if not isinstance(data.get("sha256_zip"), str) or len(data["sha256_zip"]) != 64:
        raise ValueError("Hash da fonte ausente")
    groups = data.get("agregados")
    if not isinstance(groups, list) or not groups:
        raise ValueError("Ausência de agregados; não presumir zero")
    months = set()
    organs = set()
    seen = set()
    totals = {}
    row_count = 0
    for entry in groups:
        month, org, event = entry.get("mes"), entry.get("orgao"), entry.get("tipo_original")
        if type(month) is not int or not 1 <= month <= 12 or org not in ORGANS or event not in EVENTS:
            raise ValueError("Órgão, mês ou evento inesperado")
        key = (month, org, event)
        if key in seen:
            raise ValueError("Agregação duplicada")
        seen.add(key)
        try:
            amount = Decimal(entry["valor_somado_reais"])
            qty = entry["quantidade_linhas"]
        except (InvalidOperation, KeyError, TypeError):
            raise ValueError("Valor ou quantidade inválidos") from None
        if not amount.is_finite() or amount.as_tuple().exponent < -2 or type(qty) is not int or qty <= 0:
            raise ValueError("Valor ou quantidade inválidos")
        row_count += qty
        months.add(month)
        organs.add(org)
        totals[key] = amount
    if organs != ORGANS or row_count != data.get("quantidade_registros"):
        raise ValueError("Órgãos ausentes ou quantidades inconsistentes")
    if months != set(range(1, max(months) + 1)):
        raise ValueError("Lacuna de meses no arquivo")
    return {"year": year, "months": months, "totals": totals, "source": expected,
            "hash": data["sha256_zip"], "rows": row_count}


def comparison(base, later, upto, org=PREFEITURA):
    if not isinstance(upto, int) or not 1 <= upto <= 12:
        raise ValueError("Limite de mês inválido")
    needed = set(range(1, upto + 1))
    if not needed.issubset(base["months"]) or not needed.issubset(later["months"]):
        raise ValueError("Meses insuficientes para comparação equivalente")
    values = []
    for event in ("Empenhado", "Valor Liquidado", "Valor Pago"):
        first = sum((v for (month, name, kind), v in base["totals"].items()
                     if month <= upto and name == org and kind == event), Decimal("0"))
        second = sum((v for (month, name, kind), v in later["totals"].items()
                      if month <= upto and name == org and kind == event), Decimal("0"))
        if first <= 0 or second <= 0:
            raise ValueError("Total ausente ou não positivo; sem comparação automática")
        delta = ((second / first - 1) * 100).quantize(Decimal("0.01"))
        values.append({
            "tipo_original": event,
            "valor_ano_base": f"{first:.2f}",
            "valor_ano_final": f"{second:.2f}",
            "variacao_percentual": f"{delta:.2f}",
        })
    return {
        "orgao": org, "ano_base": base["year"], "ano_final": later["year"],
        "meses": {"inicio": 1, "fim": upto},
        "fases_separadas": values,
        "fontes": [
            {"ano": base["year"], "url": base["source"], "sha256": base["hash"]},
            {"ano": later["year"], "url": later["source"], "sha256": later["hash"]},
        ],
        "aviso": "Variação de somas de eventos da Prefeitura no mesmo período; não comprova irregularidade ou mudança de custo real. Valores nominais, sem deflator."
    }


def build_comparisons(sources):
    if not all(year in sources for year in (2024, 2025, 2026)):
        return None
    verified = {year: verify_year(sources[year], year) for year in (2024, 2025, 2026)}
    until = min(max(verified[2025]["months"]), max(verified[2026]["months"]))
    return {
        "status": "experimental_revisao_humana",
        "comparacoes": [
            comparison(verified[2024], verified[2025], 12),
            comparison(verified[2025], verified[2026], until),
        ],
        "observacao": "Mesmos meses e apenas Prefeitura Municipal, sem misturar Câmara, autarquias e fundações; revisão dos dados TCE necessária antes de publicar."
    }


def render(comparative):
    lines = ["## Comparativos financeiros da Prefeitura — experimentais", ""]
    if comparative is None:
        return "\n".join(lines + ["_Histórico insuficiente ou ainda não validado para comparação._", ""])
    for comp in comparative["comparacoes"]:
        lines.extend([
            f"### {comp['ano_base']} × {comp['ano_final']} — janeiro a mês {comp['meses']['fim']}",
            "",
            "**Órgão: Prefeitura Municipal de Mogi Guaçu; valores nominais em reais.**", "",
        ])
        for row in comp["fases_separadas"]:
            lines.append(
                f"- {row['tipo_original']}: R$ {row['valor_ano_base']} ({comp['ano_base']}) → "
                f"R$ {row['valor_ano_final']} ({comp['ano_final']}); "
                f"variação {row['variacao_percentual']}%."
            )
        lines.extend(["", "Documentos oficiais: " +
                      " e ".join(f"[ZIP {ref['ano']}]({ref['url']})" for ref in comp["fontes"]) + ".", "",
                      "_Não somar tipos e não inferir irregularidade; datas e classificações exigem revisão humana._", ""])
    return "\n".join(lines)
