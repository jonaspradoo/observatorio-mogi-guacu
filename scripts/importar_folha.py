"""Importa um recorte mensal conferido da folha da Prefeitura de Mogi Guaçu."""
import argparse
import csv
import json
import re
import tempfile
from pathlib import Path
from unicodedata import normalize
from scripts.monitor_prefeitura import PREFEITURA_URL

LIB = Path(__file__).resolve().parents[1] / "lib"
DESTINO = LIB / "folha-executivo.json"
COLUNAS = "mes;pessoa;vinculo;nome;cargo;lotacao;grupo;bruto;encargos".split(";")
GRUPOS = ("Prefeito e vice", "Chefia de gabinete", "Secretários", "Adjuntos",
          "Assessores", "Outros comissionados")


def chave(valor):
    return " ".join(normalize("NFKD", valor).encode("ascii", "ignore")
                    .decode().casefold().split())


def centavos(valor):
    valor = valor.removeprefix("R$").strip()
    if not re.fullmatch(r"(?:[0-9]+|[0-9]{1,3}(?:\.[0-9]{3})+),[0-9]{2}", valor):
        raise ValueError("valor inválido, use reais com vírgula e dois decimais")
    n = int(valor.replace(".", "").replace(",", ""))
    if n > 9007199254740991:
        raise ValueError("valor fora da faixa")
    return n


def importar(arquivo, mes, quantidade, bruto):
    if not re.fullmatch(r"20[0-9]{2}-(0[1-9]|1[0-2])", mes):
        raise ValueError("competência inválida")
    unidades = {"gabinete": "gabinete", "gabinete do prefeito": "gabinete"}
    for u in json.loads((LIB / "secretarias.json").read_text(encoding="utf-8")):
        for label in (u["slug"], u["title"], "Secretaria de " + u["title"]):
            unidades[chave(label)] = u["slug"]
    registros, pessoas, vinculos = [], {}, set()
    leitor = csv.DictReader(arquivo, delimiter=";", strict=True)
    if leitor.fieldnames != COLUNAS:
        raise ValueError("cabeçalho diferente do modelo ou colunas extras")
    for linha in leitor:
        try:
            if None in linha or None in linha.values():
                raise ValueError("número incorreto de campos")
            r = {k: v.strip() for k, v in linha.items()}
            if r["mes"] != mes or any(not r[k] for k in COLUNAS[:-1]):
                raise ValueError("competência diferente ou campo obrigatório vazio")
            if r["vinculo"] in vinculos:
                raise ValueError("vínculo repetido")
            vinculos.add(r["vinculo"])
            if r["grupo"] not in GRUPOS or chave(r["lotacao"]) not in unidades:
                raise ValueError("função ou lotação desconhecida")
            if any(re.search(r"@|(?:\d[. /-]*){6}|[\r\n]", r[k]) for k in ("nome","cargo")):
                raise ValueError("identificador ou quebra de linha em texto público")
            pessoa = r["pessoa"]
            codigo, nome = pessoas.setdefault(pessoa, (f"p{len(pessoas)+1}", chave(r["nome"])))
            if nome != chave(r["nome"]):
                raise ValueError("nomes divergentes para a mesma pessoa")
            registros.append(dict(pessoa=codigo, vinculo=f"v{len(registros)+1}",
                                  nome=r["nome"], cargo=r["cargo"], grupo=r["grupo"],
                                  lotacao=unidades[chave(r["lotacao"])],
                                  bruto=centavos(r["bruto"]),
                                  encargos=centavos(r["encargos"]) if r["encargos"] else None))
        except ValueError as erro:
            raise ValueError(f"Linha {leitor.line_num} — {erro}") from None
    if not registros or len(registros) != quantidade:
        raise ValueError("quantidade de vínculos não confere")
    if sum(r["bruto"] for r in registros) != centavos(bruto):
        raise ValueError("total bruto não confere")
    return dict(mes=mes, completa=True, fonte=PREFEITURA_URL, registros=registros)


def salvar(item, destino=DESTINO):
    meses = json.loads(destino.read_text(encoding="utf-8"))
    if any(m["mes"] == item["mes"] for m in meses):
        raise ValueError("competência já importada, revise a versão anterior")
    meses.append(item)
    meses.sort(key=lambda m: m["mes"])
    with tempfile.NamedTemporaryFile(mode="w", dir=destino.parent, encoding="utf-8", delete=False) as tmp:
        json.dump(meses, tmp, ensure_ascii=False, indent=2)
        tmp.write("\n")
    Path(tmp.name).replace(destino)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("--mes", required=True)
    parser.add_argument("--vinculos", type=int, required=True)
    parser.add_argument("--bruto", required=True)
    parser.add_argument("--confirmar", action="store_true", help="Gravar após revisão da prévia")
    args = parser.parse_args()
    try:
        with args.csv.open(encoding="utf-8-sig", newline="") as entrada:
            item = importar(entrada, args.mes, args.vinculos, args.bruto)
        linhas = item["registros"]
        print(args.mes, len(linhas), "vínculos,", len({r["pessoa"] for r in linhas}), "pessoas")
        for grupo in GRUPOS:
            recorte = [r for r in linhas if r["grupo"] == grupo]
            print(grupo, len(recorte), "vínculos,", sum(r["bruto"] for r in recorte), "centavos")
        print("Encargos pendentes em", sum(r["encargos"] is None for r in linhas), "vínculos")
        if args.confirmar:
            salvar(item)
            print("Competência adicionada localmente.")
        else:
            print("Prévia. Nenhuma alteração gravada.")
    except (ValueError, csv.Error, OSError) as erro:
        parser.error(str(erro))
