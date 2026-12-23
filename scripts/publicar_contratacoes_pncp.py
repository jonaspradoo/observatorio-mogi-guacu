"""Consolida publicações PNCP por órgão, sem confundir edital com contrato assinado.

Coleta somente 2026, valida identificação da unidade e do órgão. O arquivo
público é uma projeção documental das publicações existentes no catálogo.
Não atribui contratos a fornecedores e não considera orçamento zero como gratuito.
"""
from __future__ import annotations

import argparse
import json
import re
from datetime import date
from pathlib import Path
from urllib.parse import urlparse

SOURCE = "https://pncp.gov.br/api/consulta/v1/contratacoes/publicacao"
PREFEITURA = "45301264000113"  # CNPJ em edital municipal e site oficial
HOSPITAL = "59015438000196"  # CNPJ identificado nas publicações oficiais PNCP
SELECTED = {"prefeitura": PREFEITURA, "hospital-municipal": HOSPITAL}
MODALITIES = list(range(1, 14))


def normalize(catalog: object) -> dict:
    if (not isinstance(catalog, dict) or catalog.get("schema") != 1 or
            catalog.get("status") != "catalogo_municipal_experimental" or
            catalog.get("fonte") != SOURCE or catalog.get("municipio_ibge") != 3530706 or
            catalog.get("modalidades_consultadas") != MODALITIES):
        raise ValueError("Catálogo PNCP não validado")
    window = catalog.get("janela_ultima_consulta")
    if (not isinstance(window, dict) or not isinstance(window.get("inicio"), str)
            or not isinstance(window.get("fim"), str)):
        raise ValueError("Janela PNCP ausente")
    start, end = date.fromisoformat(window["inicio"]), date.fromisoformat(window["fim"])
    year = start.year
    if year < 2026 or end.year != year or start > end:
        raise ValueError("Janela de exercício incompatível")
    if catalog.get("ano_publicacao", year) != year:
        raise ValueError("Exercício PNCP divergente")
    rows = catalog.get("registros")
    if not isinstance(rows, list) or len(rows) > 50000:
        raise ValueError("Lista PNCP incompatível")
    if catalog.get("total_registros_historico") != len(rows):
        raise ValueError("Contagem de registros PNCP inconsistente")
    seen = set()
    selected = {slug: [] for slug in SELECTED}
    for index, row in enumerate(rows):
        if not isinstance(row, dict):
            raise ValueError("Registro PNCP inválido")
        ident, cnpj = row.get("id"), row.get("cnpj_orgao")
        if (not isinstance(ident, str) or not re.fullmatch(r"\d{14}-\d-\d{1,10}/\d{4}", ident)
                or ident in seen or not isinstance(cnpj, str) or not re.fullmatch(r"\d{14}", cnpj)
                or not ident.startswith(cnpj + "-") or row.get("municipio_ibge_unidade") != 3530706
                or (row.get("poder") not in ("E", "L") and not (cnpj == PREFEITURA and row.get("poder") == "N"))
                or row.get("tipo") != "contratacao_publicada_pncp"
                or row.get("modalidade_id") not in MODALITIES):
            raise ValueError(f"Registro {index} id={ident!r} cnpj={cnpj!r}: identificação PNCP, município ou modalidade inconsistente")
        seen.add(ident)
        published = row.get("publicado_em")
        if not isinstance(published, str) or not re.fullmatch(rf"{year}-\d\d-\d\d", published):
            raise ValueError("Registro fora do exercício 2026")
        date.fromisoformat(published)
        link = row.get("url_documental")
        if not isinstance(link, str):
            raise ValueError("Link documental ausente")
        uri = urlparse(link)
        control_year = ident.rsplit("/", 1)[-1]
        if (uri.scheme != "https" or uri.netloc != "pncp.gov.br"
                or not re.fullmatch(r"/app/editais/\d{14}/\d{4}/\d+", uri.path)
                or uri.query or uri.fragment or not uri.path.startswith(f"/app/editais/{cnpj}/{control_year}/")):
            raise ValueError("Link documental não pertence ao registro PNCP")
        for field in ("objeto", "orgao", "modalidade", "situacao_informada"):
            if not isinstance(row.get(field), str):
                raise ValueError("Campo textual não verificável")
        if not row["objeto"].strip() or len(row["objeto"]) > 7000:
            raise ValueError("Objeto de contratação inválido")
        for field in ("valor_estimado", "valor_homologado"):
            value = row.get(field)
            if value is not None and (not isinstance(value, str) or
                not re.fullmatch(r"\d+(?:\.\d+)?", value)):
                raise ValueError("Valor PNCP inesperado")
        slug = next((s for s, expected in SELECTED.items() if expected == cnpj), None)
        if slug is None:
            continue
        selected[slug].append({
            "id": ident, "publicado_em": published, "objeto": row["objeto"],
            "modalidade": row["modalidade"], "situacao": row["situacao_informada"],
            "orgao": row["orgao"], "cnpj_orgao": cnpj,
            "valor_estimado": row.get("valor_estimado"),
            "url": link,
        })
    for rows in selected.values():
        rows.sort(key=lambda r: (r["publicado_em"], r["id"]), reverse=True)
    return {
        "schema": 1,
        "status": "catalogo_documental_validado_automaticamente",
        "ano": year, "municipio_ibge": 3530706, "fonte": SOURCE,
        "ultima_janela": {"inicio": start.isoformat(), "fim": end.isoformat()},
        "limites": "Lista parcial de publicações PNCP registradas nas janelas coletadas. Não é lista exaustiva, contrato assinado ou pagamento.",
        "orgaos": selected,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--entrada", type=Path, required=True)
    parser.add_argument("--saida", type=Path, required=True)
    args = parser.parse_args()
    payload = normalize(json.loads(args.entrada.read_text(encoding="utf-8")))
    text = json.dumps(payload, ensure_ascii=False, indent=2) + "\n"
    if args.saida.exists() and args.saida.read_text(encoding="utf-8") == text:
        print("Painel PNCP sem alterações")
        return
    args.saida.parent.mkdir(parents=True, exist_ok=True)
    args.saida.write_text(text, encoding="utf-8")
    print("Painel PNCP verificado:", {k: len(v) for k, v in payload["orgaos"].items()})


if __name__ == "__main__":
    main()
