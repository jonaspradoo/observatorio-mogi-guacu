"""Adapta contratações PNCP para triagem editorial, sem inferir valores pagos."""
from datetime import date
from urllib.parse import urlparse

BASE = "https://pncp.gov.br/api/consulta/v1/contratacoes/publicacao"


def validate(payload):
    if not isinstance(payload, dict) or payload.get("schema") != 1:
        raise ValueError("Arquivo PNCP em formato ou status inesperado")
    piloto = payload.get("status") == "piloto_modalidade_6_nao_publicar"
    amplo = payload.get("status") == "catalogo_municipal_experimental"
    if not piloto and not amplo:
        raise ValueError("Catálogo PNCP desconhecido")
    if payload.get("fonte") != BASE or payload.get("municipio_ibge") != 3530706:
        raise ValueError("Fonte ou filtro municipal PNCP inesperado")
    if piloto and payload.get("modalidade_id") != 6:
        raise ValueError("Modalidade piloto incompatível")
    if amplo and payload.get("modalidades_consultadas") != list(range(1, 14)):
        raise ValueError("Coleta ampliada PNCP sem todas as modalidades")
    rows = payload.get("registros")
    if not isinstance(rows, list):
        raise ValueError("Registros PNCP não são uma lista")
    identifiers = set()
    for row in rows:
        if not isinstance(row, dict) or row.get("tipo") != "contratacao_publicada_pncp":
            raise ValueError("Registro PNCP incompatível")
        if row.get("municipio_ibge_unidade") != 3530706 or row.get("poder") not in ("E", "L"):
            raise ValueError("Registro de outra localidade")
        url = urlparse(row.get("url_documental", ""))
        if url.scheme != "https" or url.netloc != "pncp.gov.br" or not url.path.startswith("/app/editais/"):
            raise ValueError("Link PNCP fora do domínio esperado")
        ident = row.get("id")
        if not isinstance(ident, str) or ident in identifiers:
            raise ValueError("ID PNCP ausente ou duplicado")
        identifiers.add(ident)
        date.fromisoformat(row["publicado_em"])
    return rows


def render(rows, since, until, clean):
    current = [r for r in rows if since <= r["publicado_em"] <= until]
    current.sort(key=lambda r: (r["publicado_em"], r["id"]), reverse=True)
    lines = ["## PNCP — contratações municipais publicadas", ""]
    lines.append(f"Registros encontrados com publicação entre {since} e {until}: **{len(current)}**.")
    lines.append("_Fonte PNCP com cobertura parcial nas janelas coletadas; não representa todas as licitações._")
    lines.append("")
    if not current:
        lines.append("_Nenhum registro deste recorte no histórico. Não significa ausência de licitações._")
    for row in current[:50]:
        lines.append(
            "- " + row["publicado_em"] + " · **" + clean(row.get("orgao")) + "** · " +
            clean(row.get("objeto")) + " · " + "[Fonte PNCP](" + row["url_documental"] + ")"
        )
    if len(current) > 50:
        lines.append("_Outros registros estão disponíveis no JSON._")
    lines.extend(["", "_Valores estimados zerados ou ausentes no PNCP não representam custo zero; confirmação documental necessária._",
                  "_Contratação divulgada não significa assinatura contratual ou pagamento._", ""])
    return "\n".join(lines)
