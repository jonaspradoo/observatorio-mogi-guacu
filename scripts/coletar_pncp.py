"""Piloto PNCP de pregões eletrônicos municipais publicados em Mogi Guaçu.

Fonte pública da API Consultas: dados documentais de contratações, NÃO contratos
assinados, despesas pagas, ilícitos ou cobertura de todas as modalidades.
"""
from __future__ import annotations

import argparse
import json
import re
import time
import ssl
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo
from decimal import Decimal, InvalidOperation
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

BASE = "https://pncp.gov.br/api/consulta/v1/contratacoes/publicacao"
MUNICIPIO = 3530706
MODALIDADE = 6  # Pregão eletrônico: piloto, não representa todas as modalidades
MAX_PAGES = 15
MAX_BYTES = 2_000_000
DATA = Path(__file__).resolve().parents[1] / "dados" / "pncp" / "pregoes_eletronicos.json"


def parse_money(value):
    if value is None:
        return None
    try:
        number = Decimal(str(value))
    except InvalidOperation as exc:
        raise ValueError("Valor PNCP inválido") from exc
    if not number.is_finite() or number < 0:
        raise ValueError("Valor PNCP inválido")
    return str(number)


def normalize(row, modalidade=MODALIDADE, municipio=MUNICIPIO):
    if not isinstance(row, dict):
        raise ValueError("Registro PNCP não é objeto")
    unidade = row.get("unidadeOrgao")
    orgao = row.get("orgaoEntidade")
    if not isinstance(unidade, dict) or not isinstance(orgao, dict):
        raise ValueError("Identificação de órgão ausente no PNCP")
    if str(unidade.get("codigoIbge")) != str(municipio) or unidade.get("ufSigla") != "SP":
        raise ValueError("Município retornado pelo PNCP diverge do filtro")
    if orgao.get("esferaId") not in ("M", "E", "F", "D"):
        return None  # Esfera não verificável: excluir e contabilizar, sem atribuir à Prefeitura
    if orgao.get("esferaId") != "M":
        return None  # filtro do IBGE também abrange unidades federais/estaduais na cidade
    if orgao.get("poderId") not in ("E", "L") and not (
        orgao.get("poderId") == "N" and orgao.get("cnpj") == {3530706: "45301264000113", 3530805: "45332095000189"}.get(municipio)
    ):
        return None  # poder nao classificado como Executivo/Legislativo
    if row.get("modalidadeId") != modalidade:
        raise ValueError("Modalidade retornada não corresponde ao filtro")
    pncp_id = row.get("numeroControlePNCP")
    if not isinstance(pncp_id, str) or not re.fullmatch(r"\d{14}-\d-\d{1,10}/\d{4}", pncp_id):
        raise ValueError("Identificador de contratação PNCP inesperado")
    publish = row.get("dataPublicacaoPncp")
    try:
        publication_date = datetime.fromisoformat(publish).date() if 'T' in publish else date.fromisoformat(publish)
    except (TypeError, ValueError) as exc:
        raise ValueError("Data de publicação PNCP ausente") from exc
    number = row.get("numeroCompra")
    if not isinstance(number, str) or len(number) > 80:
        raise ValueError("Número de compra inválido")
    obj = row.get("objetoCompra")
    if not isinstance(obj, str) or not obj.strip() or len(obj) > 7000:
        raise ValueError("Objeto de contratação inválido")
    cnpj = str(orgao.get("cnpj", ""))
    if not re.fullmatch(r"\d{14}", cnpj):
        raise ValueError("CNPJ do órgão inválido")
    return {
        "id": pncp_id,
        "tipo": "contratacao_publicada_pncp",
        "municipio_ibge_unidade": municipio,
        "poder": orgao["poderId"],
        "cnpj_orgao": cnpj,
        "orgao": str(orgao.get("razaoSocial") or orgao.get("razaosocial") or "")[:180],
        "unidade": str(unidade.get("nomeUnidade") or "")[:180],
        "modalidade": str(row.get("modalidadeNome") or "Modalidade não informada")[:100],
        "modalidade_id": modalidade,
        "numero_compra": number,
        "ano_compra": row.get("anoCompra"),
        "processo": str(row.get("processo") or "")[:100],
        "objeto": obj.strip()[:7000],
        "situacao_informada": str(row.get("situacaoCompraNome") or "")[:150],
        "publicado_em": publication_date.isoformat(),
        "abertura_propostas": row.get("dataAberturaProposta"),
        "fim_propostas": row.get("dataEncerramentoProposta"),
        "atualizado_em": row.get("dataAtualizacao"),
        "valor_estimado": parse_money(row.get("valorTotalEstimado")),
        "valor_homologado": parse_money(row.get("valorTotalHomologado")),
        "url_documental": f"https://pncp.gov.br/app/editais/{cnpj}/{row.get('anoCompra')}/{row.get('sequencialCompra')}",
        "alerta": "Contratação publicada não comprova contrato firmado, pagamento ou irregularidade.",
    }


def request_page(start: date, end: date, page: int, modalidade: int = MODALIDADE, municipio: int = MUNICIPIO):
    params = {
        "dataInicial": start.strftime("%Y%m%d"),
        "dataFinal": end.strftime("%Y%m%d"),
        "codigoModalidadeContratacao": modalidade,
        "codigoMunicipioIbge": municipio,
        "pagina": page,
        "tamanhoPagina": 50,
    }
    url = BASE + "?" + urlencode(params)
    req = Request(url, headers={"Accept": "application/json",
                                "User-Agent": "ObservatorioMogiGuacu/1.0 (consulta de dados publicos PNCP)"})
    # Ritmo baixo e explícito: não insistir se o portal limitar a coleta.
    for attempt in range(3):
        time.sleep(3)
        try:
            with urlopen(req, timeout=35) as resp:
                if resp.status == 204:
                    return {"data": [], "totalPaginas": 0}
                if resp.status != 200:
                    raise ValueError(f"HTTP {resp.status} PNCP")
                raw = resp.read(MAX_BYTES + 1)
                if len(raw) > MAX_BYTES:
                    raise ValueError("Resposta PNCP acima de 2 MB")
                if "json" not in resp.headers.get("content-type", "").lower():
                    raise ValueError("PNCP retornou formato diferente de JSON")
            return json.loads(raw.decode("utf-8-sig"))
        except HTTPError as exc:
            if exc.code == 204:
                return {"data": [], "totalPaginas": 0}
            if exc.code != 429 or attempt == 2:
                raise RuntimeError(f"PNCP HTTP {exc.code}, sem contornar controle de acesso") from None
            header = exc.headers.get("Retry-After") if exc.headers else None
            wait = int(header) if header and header.isdigit() else (30 * (attempt + 1))
            if wait > 120:
                raise RuntimeError("PNCP limitou acesso por mais de 120 segundos; abortando") from None
            print(f"PNCP HTTP 429: respeitando espera de {wait}s", flush=True)
            time.sleep(max(10, wait))
        except (URLError, TimeoutError, ConnectionError) as exc:
            reason = getattr(exc, "reason", exc)
            if isinstance(reason, ssl.SSLError):
                raise RuntimeError("PNCP: falha TLS/certificado; validação de certificado preservada") from exc
            if attempt == 2:
                raise RuntimeError("PNCP: falha transitória de rede após três tentativas") from exc
            wait = 10 * (attempt + 1)
            print(f"PNCP: falha de rede; nova tentativa em {wait}s", flush=True)
            time.sleep(wait)
    raise RuntimeError("PNCP indisponível após tentativas limitadas")


def collect(start: date, end: date, destination: Path = DATA):
    if end < start or (end - start).days > 30 or end > datetime.now(ZoneInfo('America/Sao_Paulo')).date():
        raise ValueError("Período inválido: no máximo 31 dias, sem datas futuras")
    collected = {}
    ignorados_outras_esferas = 0
    total_pages = None
    page = 1
    while True:
        response = request_page(start, end, page)
        if not isinstance(response, dict) or not isinstance(response.get("data"), list):
            raise ValueError("Esquema PNCP de paginação incompatível")
        if total_pages is None:
            total_pages = response.get("totalPaginas")
            if type(total_pages) is not int or not 0 <= total_pages <= MAX_PAGES:
                raise ValueError("Total de páginas não confirmado; consulta interrompida")
        for obj in response["data"]:
            normalized = normalize(obj)
            if normalized is None:
                ignorados_outras_esferas += 1
                continue
            if not start.isoformat() <= normalized["publicado_em"] <= end.isoformat():
                raise ValueError("Data PNCP fora do recorte solicitado")
            old = collected.get(normalized["id"])
            if old is not None and old != normalized:
                raise ValueError("PNCP retornou ID contraditório")
            collected[normalized["id"]] = normalized
        if page >= total_pages:
            break
        page += 1
    previous = json.loads(destination.read_text(encoding="utf-8")) if destination.exists() else {}
    if previous and (previous.get("schema") != 1 or previous.get("municipio_ibge") != MUNICIPIO):
        raise ValueError("Histórico PNCP incompatível")
    by_id = {x["id"]: x for x in previous.get("registros", [])}
    by_id.update(collected)
    records = sorted(by_id.values(), key=lambda r: (r["publicado_em"], r["id"]), reverse=True)
    out = {
        "schema": 1, "fonte": BASE, "municipio_ibge": MUNICIPIO,
        "status": "piloto_modalidade_6_nao_publicar",
        "modalidade_id": MODALIDADE,
        "ultima_janela_consultada": {"inicio": start.isoformat(), "fim": end.isoformat()},
        "registros_na_ultima_consulta": len(collected),
        "registros_outras_esferas_descartados": ignorados_outras_esferas,
        "registros": records,
        "limites": [
            "Somente pregão eletrônico (modalidade 6); outras modalidades não consultadas.",
            "Consulta por município da unidade administrativa, e não necessariamente órgão Prefeitura.",
            "Registros PNCP não comprovam contrato firmado, pagamento ou irregularidade.",
            "Ausência de resultados não comprova ausência de licitações; validar cobertura e disponibilidade.",
        ],
    }
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"PNCP: {len(collected)} registros municipais; {ignorados_outras_esferas} de outras esferas descartados; {len(records)} no histórico.")
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--dias", type=int, default=14)
    ap.add_argument("--saida", type=Path, default=DATA)
    args = ap.parse_args()
    if not 1 <= args.dias <= 30:
        raise ValueError("Janela deve ter 1 a 30 dias")
    end = datetime.now(ZoneInfo('America/Sao_Paulo')).date()
    collect(end - timedelta(days=args.dias - 1), end, args.saida)
