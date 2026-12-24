"""Importa ZIP oficial de despesas do TCE-SP, mantendo apenas agregados.

A fonte publica um CSV completo com dados pessoais de fornecedores.
NÃO persistimos o CSV nem dados individuais; agregamos por mês, órgão e tipo
literal declarado pelo TCE. Não tratamos esses valores como "pagamentos" até
verificar a semântica exata da coluna tp_despesa.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import unicodedata
import zipfile
import time
import sys
import ssl
from collections import defaultdict
from datetime import datetime
from zoneinfo import ZoneInfo
from decimal import Decimal
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

from scripts.collect_financeiro_tce import parse_amount

SOURCE_TEMPLATE = "https://transparencia.tce.sp.gov.br/sites/default/files/csv/despesas-mogi-guacu-{year}.zip"
SOURCE = SOURCE_TEMPLATE.format(year=2026)
DEFAULT_OUT = Path(__file__).resolve().parents[1] / "dados/financeiro/2026/resumo_zip.json"
EXPECTED_YEAR = 2026
MAX_ZIP = 80_000_000
MAX_UNCOMPRESSED = 250_000_000
HEADERS = {
    "ano_exercicio", "ds_municipio", "ds_orgao", "mes_referencia",
    "tp_despesa", "nr_empenho", "dt_emissao_despesa", "vl_despesa"
}


def normalize(value: str) -> str:
    text = unicodedata.normalize("NFD", value.strip().upper())
    return "".join(char for char in text if unicodedata.category(char) != "Mn")


def parse_month(value: str) -> int:
    stripped = value.strip()
    if stripped.isdigit():
        month = int(stripped)
        if 1 <= month <= 12:
            return month
    raise ValueError("Mês inesperado no arquivo: " + repr(value)[:35])


def aggregate(reader, year: int = EXPECTED_YEAR, municipio: str = "Mogi Guaçu"):
    if not reader.fieldnames or not HEADERS.issubset(set(reader.fieldnames)):
        raise ValueError("Cabeçalho CSV incompatível com o esquema validado")
    summary = defaultdict(lambda: {"eventos": 0, "valor": Decimal("0")})
    event_codes = defaultdict(int)
    rows = 0
    for raw in reader:
        rows += 1
        if rows > 500_000:
            raise ValueError("Arquivo excede limite de 500 mil linhas")
        if raw.get(None):
            raise ValueError("Número de colunas diferente do cabeçalho")
        if raw["ano_exercicio"].strip() != str(year):
            raise ValueError("Exercício divergente no arquivo")
        if normalize(raw["ds_municipio"]) != normalize(municipio):
            raise ValueError("Município divergente no arquivo")
        month = parse_month(raw["mes_referencia"])
        org = " ".join(raw["ds_orgao"].split())
        kind = " ".join(raw["tp_despesa"].split())
        if not org or len(org) > 180 or not kind or len(kind) > 80:
            raise ValueError("Órgão ou tipo de despesa inválido")
        # Data de emissão deve ser válida e pertencer ao exercício.
        date_value = datetime.strptime(raw["dt_emissao_despesa"].strip(), "%d/%m/%Y")
        if date_value.year != year:
            raise ValueError("Data de emissão fora do exercício")
        amount = parse_amount(raw["vl_despesa"])
        group = summary[(month, org, kind)]
        group["eventos"] += 1
        group["valor"] += amount
        event_codes[kind] += 1
    if rows == 0:
        raise ValueError("Arquivo vazio: ausência de registros não é gasto zero")
    groups = [
        {"mes": month, "orgao": org, "tipo_original": kind,
         "quantidade_linhas": value["eventos"], "valor_somado_reais": f"{value['valor']:.2f}"}
        for (month, org, kind), value in sorted(summary.items())
    ]
    return rows, groups, dict(sorted(event_codes.items()))


def collect(output: Path | None = None, year: int = EXPECTED_YEAR, municipio: str = "Mogi Guaçu") -> Path:
    if type(year) is not int or not 2024 <= year <= datetime.now(ZoneInfo('America/Sao_Paulo')).year:
        raise ValueError("Exercício não permitido; somente 2024–2026")
    if municipio not in ("Mogi Guaçu", "Mogi Mirim") or (municipio != "Mogi Guaçu" and output is None):
        raise ValueError("Município ou destino inválido")
    source = SOURCE_TEMPLATE.replace("mogi-guacu", "mogi-mirim" if municipio == "Mogi Mirim" else "mogi-guacu").format(year=year)
    if output is None:
        output = Path(__file__).resolve().parents[1] / "dados" / "financeiro" / str(year) / "resumo_zip.json"
    request = Request(source, headers={
        "User-Agent": "ObservatorioMogiGuacu/0.4 (dados-abertos; leitura semanal)",
        "Accept": "application/zip,application/octet-stream",
    })
    for attempt in range(3):
        try:
            with urlopen(request, timeout=60) as response:
                if response.status != 200:
                    raise ValueError("HTTP diferente de 200")
                raw = response.read(MAX_ZIP + 1)
            break
        except HTTPError:
            raise  # 401/403/404 não são falhas temporárias para repetição cega
        except (URLError, TimeoutError, ConnectionError) as exc:
            reason = getattr(exc, "reason", exc)
            if isinstance(reason, ssl.SSLError):
                raise RuntimeError("TCE-SP: problema de certificado TLS; conexão não permitida") from exc
            if attempt == 2:
                raise RuntimeError("TCE-SP: download indisponível após três tentativas") from exc
            wait = 10 * (attempt + 1)
            print(f"TCE-SP: erro de rede; aguardando {wait}s antes de tentar novamente", flush=True)
            time.sleep(wait)
    if len(raw) > MAX_ZIP:
        raise ValueError("Arquivo comprimido acima do limite")
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        files = [f for f in archive.infolist() if not f.is_dir()]
        csv_files = [f for f in files if f.filename.lower().endswith(".csv")]
        if len(csv_files) != 1 or len(files) != 1 or csv_files[0].file_size > MAX_UNCOMPRESSED:
            raise ValueError("Conteúdo do ZIP não atende ao formato esperado")
        with archive.open(csv_files[0]) as stream:
            text = io.TextIOWrapper(stream, encoding="cp1252", newline="")
            reader = csv.DictReader(text, delimiter=";")
            rows, groups, types = aggregate(reader, year=year, municipio=municipio)
    result = {
        "schema": 1,
        "status": "experimental_nao_publicar",
        "municipio": municipio,
        "exercicio": year,
        "fonte": source,
        "sha256_zip": hashlib.sha256(raw).hexdigest(),
        "quantidade_registros": rows,
        "tipos_originais_tce": types,
        "agregados": groups,
        "metodologia": "Valores por mês, órgão e tipo_original, sem unir eventos distintos.",
        "advertencias": [
            "Tipos ainda não mapeados para fases do gasto; não chamar valores de pagamentos.",
            "Agregados não representam valor de contrato nem irregularidade.",
            "O arquivo do exercício pode ser parcial, atrasado ou atualizado pelo órgão de origem.",
            "Não somar tipos distintos entre si como se fossem total de despesa.",
            "Nenhum dado de fornecedor, CPF ou registro individual foi persistido.",
        ],
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Resumo agregado validado: {rows} registros, {len(groups)} grupos. "
          f"Tipos originais (sem semântica presumida): {types}")
    return output


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--ano", type=int, default=2026)
    parser.add_argument("--saida", type=Path, default=None)
    args = parser.parse_args()
    try:
        collect(args.saida, year=args.ano)
    except HTTPError as exc:
        current = datetime.now(ZoneInfo("America/Sao_Paulo"))
        if exc.code == 404 and args.ano >= 2027 and args.ano == current.year and current.month <= 3:
            print(f"TCE-SP: arquivo do exercício {args.ano} ainda indisponível na origem (HTTP 404).", flush=True)
            sys.exit(78)  # situação esperada no começo do novo exercício; não inventar valores
        raise
