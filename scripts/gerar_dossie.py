"""Dossiê editorial determinístico: somente fatos registrados e links oficiais."""
from __future__ import annotations
import argparse
import hashlib
import json
from datetime import date, datetime, timedelta
from decimal import Decimal, InvalidOperation
from pathlib import Path
from urllib.parse import urlparse
from zoneinfo import ZoneInfo

from scripts.comparar_financeiro import build_comparisons, render
from scripts.pncp_dossie import validate as validate_pncp, render as render_pncp

ROOT = Path(__file__).resolve().parents[1]
TZ = ZoneInfo("America/Sao_Paulo")
HOSTS = {"camaramogiguacu.sp.gov.br", "www.camaramogiguacu.sp.gov.br"}


def read_items(path):
    obj = json.loads(path.read_text(encoding="utf-8"))
    rows = obj["registros"]
    if not isinstance(rows, list) or not all(isinstance(x, dict) and isinstance(x.get("id"), str) for x in rows):
        raise ValueError("Formato de registros inválido: " + str(path))
    if len({x["id"] for x in rows}) != len(rows):
        raise ValueError("IDs duplicados: " + str(path))
    return rows


def fingerprint(row):
    raw = json.dumps(row, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def safe_text(raw):
    s = " ".join(str(raw or "").split())
    for c in ("\\", "*", "_", "[", "]", "<", ">", "\`", "|"):
        s = s.replace(c, "\\" + c)
    return s


def financial_digest(data):
    """Revisa estrutura de agregados sem confundir eventos de execução orçamentária."""
    if not isinstance(data, dict) or data.get("schema") != 1 or data.get("status") != "experimental_nao_publicar":
        raise ValueError("Base financeira com estado ou formato desconhecido")
    if data.get("exercicio") != 2026 or data.get("fonte") != (
        "https://transparencia.tce.sp.gov.br/sites/default/files/csv/despesas-mogi-guacu-2026.zip"
    ):
        raise ValueError("Fonte financeira inesperada")
    if not isinstance(data.get("agregados"), list) or not data["agregados"]:
        raise ValueError("Agregados financeiros vazios")
    permitted = {"Empenhado", "Valor Liquidado", "Valor Pago", "Anulação"}
    totals = {}
    for row in data["agregados"]:
        month, kind = row.get("mes"), row.get("tipo_original")
        if type(month) is not int or not 1 <= month <= 12 or kind not in permitted:
            raise ValueError("Mês ou fase financeira inesperados")
        if not isinstance(row.get("orgao"), str) or not row["orgao"].strip():
            raise ValueError("Órgão financeiro inválido")
        try:
            amount = Decimal(row["valor_somado_reais"])
        except (InvalidOperation, KeyError, TypeError):
            raise ValueError("Valor financeiro inválido") from None
        if not amount.is_finite() or amount.as_tuple().exponent < -2:
            raise ValueError("Precisão ou valor financeiro inválido")
        totals[(month, kind)] = totals.get((month, kind), Decimal("0")) + amount
    latest_month = max(month for month, _ in totals)
    events = {
        kind: f"{totals.get((latest_month, kind), Decimal('0')):.2f}"
        for kind in ("Empenhado", "Valor Liquidado", "Valor Pago", "Anulação")
        if (latest_month, kind) in totals
    }
    return {
        "ano": 2026,
        "mes_mais_recente_no_arquivo": latest_month,
        "eventos_no_mes": events,
        "fonte": data["fonte"],
        "hash_zip": data["sha256_zip"],
        "quantidade_registros_originais": data["quantidade_registros"],
        "advertencia": "Somas por tipo original do TCE; não combinar categorias. Arquivo pode estar incompleto."
    }


def build(pautas, itens, prior, now, financeiro=None, noticias=None, comparativo=None, monitoramento=None, pncp=None):
    today = now.date()
    start = today - timedelta(days=13)
    for category, rows in (("pautas", pautas), ("itens", itens)):
        for row in rows:
            url = row.get("documento_url", "")
            parsed = urlparse(url)
            if parsed.scheme != "https" or parsed.hostname not in HOSTS:
                raise ValueError("URL não oficial: " + str(row["id"]))
            date.fromisoformat(row["data_sessao"])
            if category == "itens" and row.get("situacao") != "incluido_na_pauta":
                raise ValueError("Estado legislativo desconhecido")
    fonte_noticias_disponivel = noticias is not None
    noticias = noticias or []
    for item in noticias:
        url = urlparse(item.get("url", ""))
        if url.scheme != "https" or url.hostname not in HOSTS:
            raise ValueError("Notícia fora da fonte oficial")
        if item.get("tipo") != "noticia_institucional":
            raise ValueError("Classificação institucional inválida")
        try:
            datetime.fromisoformat(item["publicado_em"])
        except (KeyError, TypeError, ValueError) as exc:
            raise ValueError("Data de notícia inválida") from exc
    inventory = {
        "pautas": {r["id"]: fingerprint(r) for r in pautas},
        "itens": {r["id"]: fingerprint(r) for r in itens},
    }
    if fonte_noticias_disponivel:
        inventory["noticias"] = {r["id"]: fingerprint(r) for r in noticias}
    pncp_rows = validate_pncp(pncp) if pncp is not None else None
    if pncp_rows is not None:
        inventory["pncp"] = {r["id"]: fingerprint(r) for r in pncp_rows}
    if prior is not None and (prior.get("schema") != 1 or not isinstance(prior.get("inventario"), dict)):
        raise ValueError("Inventário anterior incompatível")
    changes = {}
    for key, current in inventory.items():
        old = prior["inventario"].get(key) if prior else None
        changes[key] = None if old is None else {
            "novos": sorted(current.keys() - old.keys()),
            "alterados": sorted(k for k in current.keys() & old.keys() if current[k] != old[k]),
            "ausentes": sorted(old.keys() - current.keys()),
        }
    recent = lambda rows: sorted(
        (r for r in rows if start.isoformat() <= r["data_sessao"] <= today.isoformat()),
        key=lambda x: x["data_sessao"], reverse=True)
    future = lambda rows: sorted(
        (r for r in rows if r["data_sessao"] > today.isoformat()),
        key=lambda x: x["data_sessao"])
    selection = {
        "pautas_periodo": recent(pautas),
        "itens_periodo": recent(itens),
        "pautas_futuras": future(pautas),
        "itens_futuros": future(itens),
    }
    stamp = now.strftime("%Y-%m-%dT%H-%M-%S%z")
    recent_news = sorted(
        (r for r in noticias if start <= datetime.fromisoformat(r["publicado_em"]).date() <= today),
        key=lambda r: r["publicado_em"], reverse=True)
    report = {
        "schema": 1, "id": stamp, "gerado_em": now.isoformat(),
        "janela_datas_sessao": {"inicio": start.isoformat(), "fim": today.isoformat()},
        "primeira_linha_de_base": prior is None,
        "comparado_a": prior.get("id") if prior else None,
        "totais": {"pautas": len(pautas), "itens": len(itens), "noticias_institucionais": len(noticias) if fonte_noticias_disponivel else None},
        "recorte": selection, "noticias_periodo": recent_news, "mudancas": changes, "inventario": inventory,
        "aviso": "Pautado não significa aprovado. Dados parciais; sem análise de irregularidade. Publicação exige aprovação editorial.",
        "financeiro": financial_digest(financeiro) if financeiro is not None else None,
        "comparativo_executivo": comparativo,
        "monitoramento_fontes": monitoramento,
        "pncp": pncp,
    }
    out = [
        "# Dossiê Editorial — Observatório Mogi Guaçu", "",
        "**Documento interno de triagem, não autorizado para publicação editorial.**", "",
        "Gerado: " + now.strftime("%d/%m/%Y %H:%M") + " (Brasília)",
        "ID: " + stamp,
        "Janela por data da sessão: " + start.isoformat() + " a " + today.isoformat(), "",
        "## Visão do acervo", "",
        "- Pautas: " + str(len(pautas)),
        "- Itens legislativos extraídos: " + str(len(itens)),
        "- Manchetes institucionais armazenadas: " + str(len(noticias)),
        "- Pautas na janela: " + str(len(selection["pautas_periodo"])),
        "- Itens na janela: " + str(len(selection["itens_periodo"])), "",
        "## Mudanças desde o dossiê anterior", "",
    ]
    if prior is None:
        out.append("Primeira geração: linha de base. Não classificamos o acervo anterior como notícia nova.")
    else:
        for key in ("pautas", "itens", "noticias", "pncp"):
            if key not in changes:
                continue
            change = changes[key]
            if change is None:
                out.append("- " + key + ": primeira linha de base dessa fonte; sem inferir novidades.")
                continue
            out.append("- " + key + ": " + str(len(change["novos"])) + " novos IDs, "
                       + str(len(change["alterados"])) + " alterados, "
                       + str(len(change["ausentes"])) + " ausentes.")
    out.append("")
    out.extend(["## Publicações institucionais do período (não equivalem a votação)", ""])
    if not recent_news:
        out.append("_Nenhuma manchete registrada no recorte; não significa ausência de notícias._")
    for row in recent_news[:60]:
        out.append("- " + row["publicado_em"][:10] + " — " + safe_text(row["titulo"]) +
                   " | [Notícia oficial](" + row["url"] + ")")
    if len(recent_news) > 60:
        out.append("_Outras notícias disponíveis no JSON._")
    out.append("")
    for key, title in (
        ("itens_periodo", "Itens com sessão na janela"),
        ("itens_futuros", "Itens de sessões futuras"),
        ("pautas_periodo", "Pautas com sessão na janela"),
        ("pautas_futuras", "Pautas futuras"),
    ):
        out.extend(["## " + title, ""])
        rows = selection[key]
        if not rows:
            out.append("_Nenhum registro no recorte; não significa ausência de atividade._")
        for row in rows[:80]:
            if key.startswith("itens"):
                label = safe_text(row["tipo_materia"]) + " " + str(row["numero"]) + "/" + str(row["ano"])
                line = ("- " + row["data_sessao"] + " — " + label +
                        " | Autor informado: " + safe_text(row.get("autor_informado")) +
                        " | Partido: " + safe_text(row.get("partido_informado")) +
                        " | Ementa: " + safe_text(row.get("ementa")))
            else:
                line = "- Pauta " + row["data_sessao"]
            out.append(line + " | [Fonte oficial](" + row["documento_url"] + ")")
        if len(rows) > 80:
            out.append("_Mais registros disponíveis no JSON do dossiê._")
        out.append("")
    out.extend(["## Painel financeiro experimental — TCE-SP", ""])
    f = report["financeiro"]
    if f is None:
        out.extend(["_Dados financeiros não disponíveis ou ainda não validados._", ""])
    else:
        out.extend([
            "Fonte: [ZIP oficial de despesas](" + f["fonte"] + ").",
            "Exercício: 2026 | Último mês presente no arquivo: " + str(f["mes_mais_recente_no_arquivo"]) + ".",
            "Registros originais do arquivo: " + str(f["quantidade_registros_originais"]) + ".",
            "",
            "**Valores agregados por tipo original, em reais — não somar entre tipos:**",
            "",
        ])
        for kind, amount in f["eventos_no_mes"].items():
            out.append("- " + safe_text(kind) + ": R$ " + amount + ".")
        out.extend([
            "",
            "_Resumo experimental; não é total pago, total de contratos nem indício de irregularidade._",
            "_Não há interpretação automática sobre fornecedores, culpabilidade ou gasto legítimo._",
            "",
        ])
    if pncp_rows is None:
        out.extend(["## PNCP — contratações municipais", "", "_Fonte ainda não disponível._", ""])
    else:
        out.append(render_pncp(pncp_rows, start.isoformat(), today.isoformat(), safe_text))
    out.append(render(comparativo))
    out.extend(["## Monitor de atualização das fontes — observação, não acusação", ""])
    if monitoramento is None:
        out.extend(["_Monitor de fontes ainda não disponível._", ""])
    else:
        if monitoramento.get("schema") != 1 or monitoramento.get("tipo") != "monitor_atualizacao_fontes":
            raise ValueError("Monitor de fontes incompatível")
        observado = monitoramento["ultima_consulta"]
        arquivo = observado["arquivo_tce"]
        painel = observado["pagina_tce"]
        if arquivo.get("fonte") != "https://transparencia.tce.sp.gov.br/sites/default/files/csv/despesas-mogi-guacu-2026.zip":
            raise ValueError("Monitor de fonte inesperada")
        mes = arquivo.get("ultimo_mes_com_registros")
        if type(mes) is not int or not 1 <= mes <= 12:
            raise ValueError("Competência monitorada inválida")
        out.extend([
            "- Data da consulta: " + safe_text(observado["consultado_em"]) + ".",
            "- Último mês identificado no ZIP TCE-SP de 2026: **" + str(mes) + "**.",
            "- Data de atualização exibida no painel TCE-SP: **" +
                safe_text(painel.get("data_atualizacao_exibida") or "não identificada") + "**.",
            "- Alteração do arquivo desde a consulta anterior: **" +
                ("sim" if arquivo.get("mudou_desde_ultima_consulta") is True else
                 "não" if arquivo.get("mudou_desde_ultima_consulta") is False else "linha de base") + "**.",
            "",
            "_O monitor não informa quando a Prefeitura enviou os dados e não comprova atraso legal._", "",
        ])
        municipal = observado.get("pagina_prefeitura")
        if municipal:
            out.extend(["### Portal de transparência da Prefeitura", ""])
            dates = municipal.get("datas_atualizacao_exibidas")
            if isinstance(dates, dict):
                for category in ("Despesas", "Receita", "Folha de Pagamento", "Compras"):
                    out.append("- " + category + ": **" + safe_text(dates.get(category) or "não identificada") + "**.")
            else:
                http = municipal.get("codigo_http")
                if municipal.get("status_acesso") == "acesso_negado" and http in (401, 403):
                    out.append("_Acesso automatizado recusado pelo servidor municipal (HTTP " + str(http) + ")._")
                else:
                    out.append("_Datas municipais não disponíveis nesta consulta._")
            out.extend([
                "",
                "Fonte: [Portal oficial da Prefeitura](https://gpmodmogiguacu.intertecsolucoes.com.br/GPMODMGG/f?p=109:1:::::id_entidade:1).",
                "_Datas exibidas não comprovam que a competência dos lançamentos esteja completa. Não são equivalentes à data do TCE-SP._",
                "",
            ])
    out.extend([
        "## Pendências para checagem humana", "",
        "- Pautas não comprovam votação, sanção, aprovação ou vigência.",
        "- Autoria/partido são transcrições dos PDFs; conferir no cadastro legislativo.",
        "- PDFs não reconhecidos não entram nos itens extraídos; a cobertura é parcial.",
        "- Datas são de sessões, não necessariamente da publicação ou descoberta do documento.",
        "- Confirmar contexto, documentos e eventual manifestação dos citados antes de publicar.",
        "- Os dados financeiros agregados, quando disponíveis, exigem conferência de competência e tipologia.",
        "- Não foi feita análise de contratos individuais nem de ilícitos nesta versão.", "",
        "## Fonte", "",
        "https://camaramogiguacu.sp.gov.br/pautas-das-sessoes/", "",
    ])
    return report, "\n".join(out)


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument("--dados", type=Path, default=ROOT / "dados")
    cli.add_argument("--saida", type=Path, default=ROOT / "dossies")
    cli.add_argument("--momento", default=None, help="ISO com fuso, para testes")
    args = cli.parse_args()
    now = datetime.fromisoformat(args.momento).astimezone(TZ) if args.momento else datetime.now(TZ)
    old_path = args.saida / "ultimo.json"
    prior = json.loads(old_path.read_text(encoding="utf-8")) if old_path.exists() else None
    finance_path = args.dados / "financeiro" / "2026" / "resumo_zip.json"
    financeiro = json.loads(finance_path.read_text(encoding="utf-8")) if finance_path.exists() else None
    historico = {}
    for ano in (2024, 2025, 2026):
        path = args.dados / "financeiro" / str(ano) / "resumo_zip.json"
        if path.exists():
            historico[ano] = json.loads(path.read_text(encoding="utf-8"))
    comparativo = build_comparisons(historico)
    news_path = args.dados / "noticias_oficiais.json"
    noticias = read_items(news_path) if news_path.exists() else None
    monitor_path = args.dados / "monitor_fontes.json"
    monitoramento = json.loads(monitor_path.read_text(encoding="utf-8")) if monitor_path.exists() else None
    pncp_path = args.dados / "pncp" / "contratacoes_municipais.json"
    pncp = json.loads(pncp_path.read_text(encoding="utf-8")) if pncp_path.exists() else None
    report, markdown = build(read_items(args.dados / "pautas.json"),
                             read_items(args.dados / "itens_pauta.json"), prior, now, financeiro, noticias, comparativo, monitoramento, pncp)
    args.saida.mkdir(parents=True, exist_ok=True)
    raw = json.dumps(report, indent=2, ensure_ascii=False) + "\n"
    for name, data in (("ultimo.md", markdown), ("ultimo.json", raw),
                       (report["id"] + ".md", markdown), (report["id"] + ".json", raw)):
        (args.saida / name).write_text(data, encoding="utf-8")
    print("Dossiê criado: " + report["id"])


if __name__ == "__main__":
    main()
