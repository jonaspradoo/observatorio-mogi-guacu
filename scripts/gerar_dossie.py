"""Dossiê editorial determinístico: somente fatos registrados e links oficiais."""
from __future__ import annotations
import argparse
import hashlib
import json
from datetime import date, datetime, timedelta
from pathlib import Path
from urllib.parse import urlparse
from zoneinfo import ZoneInfo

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


def build(pautas, itens, prior, now):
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
    inventory = {
        "pautas": {r["id"]: fingerprint(r) for r in pautas},
        "itens": {r["id"]: fingerprint(r) for r in itens},
    }
    if prior is not None and (prior.get("schema") != 1 or not isinstance(prior.get("inventario"), dict)):
        raise ValueError("Inventário anterior incompatível")
    changes = {}
    for key, current in inventory.items():
        old = prior["inventario"].get(key, {}) if prior else None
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
    report = {
        "schema": 1, "id": stamp, "gerado_em": now.isoformat(),
        "janela_datas_sessao": {"inicio": start.isoformat(), "fim": today.isoformat()},
        "primeira_linha_de_base": prior is None,
        "comparado_a": prior.get("id") if prior else None,
        "totais": {"pautas": len(pautas), "itens": len(itens)},
        "recorte": selection, "mudancas": changes, "inventario": inventory,
        "aviso": "Pautado não significa aprovado. Dados parciais; sem análise de irregularidade. Publicação exige aprovação editorial.",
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
        "- Pautas na janela: " + str(len(selection["pautas_periodo"])),
        "- Itens na janela: " + str(len(selection["itens_periodo"])), "",
        "## Mudanças desde o dossiê anterior", "",
    ]
    if prior is None:
        out.append("Primeira geração: linha de base. Não classificamos o acervo anterior como notícia nova.")
    else:
        for key in ("pautas", "itens"):
            change = changes[key]
            out.append("- " + key + ": " + str(len(change["novos"])) + " novos IDs, "
                       + str(len(change["alterados"])) + " alterados, "
                       + str(len(change["ausentes"])) + " ausentes.")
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
    out.extend([
        "## Pendências para checagem humana", "",
        "- Pautas não comprovam votação, sanção, aprovação ou vigência.",
        "- Autoria/partido são transcrições dos PDFs; conferir no cadastro legislativo.",
        "- PDFs não reconhecidos não entram nos itens extraídos; a cobertura é parcial.",
        "- Datas são de sessões, não necessariamente da publicação ou descoberta do documento.",
        "- Confirmar contexto, documentos e eventual manifestação dos citados antes de publicar.",
        "- Nenhuma análise de contratos, despesas ou ilícitos está incluída nesta versão.", "",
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
    report, markdown = build(read_items(args.dados / "pautas.json"),
                             read_items(args.dados / "itens_pauta.json"), prior, now)
    args.saida.mkdir(parents=True, exist_ok=True)
    raw = json.dumps(report, indent=2, ensure_ascii=False) + "\n"
    for name, data in (("ultimo.md", markdown), ("ultimo.json", raw),
                       (report["id"] + ".md", markdown), (report["id"] + ".json", raw)):
        (args.saida / name).write_text(data, encoding="utf-8")
    print("Dossiê criado: " + report["id"])


if __name__ == "__main__":
    main()
