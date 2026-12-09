"""Inspeciona o formato do ZIP oficial do TCE-SP sem registrar dados pessoais.

Somente lista arquivos e cabeçalhos das tabelas. Não extrai linhas de pessoas,
não persiste o ZIP, não publica valores e não modifica os dossiês.
"""
import csv
import io
import urllib.request
import zipfile

URL = "https://transparencia.tce.sp.gov.br/sites/default/files/csv/despesas-mogi-guacu-2026.zip"
MAX_DOWNLOAD = 25_000_000
MAX_UNCOMPRESSED = 75_000_000


def probe():
    req = urllib.request.Request(URL, headers={
        "User-Agent": "ObservatorioMogiGuacu/0.3 (verificacao de formato de dados abertos)",
        "Accept": "application/zip,application/octet-stream",
    })
    with urllib.request.urlopen(req, timeout=50) as response:
        if response.status != 200:
            raise RuntimeError(f"HTTP {response.status}")
        content = response.read(MAX_DOWNLOAD + 1)
    if len(content) > MAX_DOWNLOAD:
        raise RuntimeError("ZIP acima de 25MB; revisão necessária")
    with zipfile.ZipFile(io.BytesIO(content)) as archive:
        files = [f for f in archive.infolist() if not f.is_dir()]
        if not files or len(files) > 40:
            raise RuntimeError("ZIP vazio ou arquivos demais")
        if sum(f.file_size for f in files) > MAX_UNCOMPRESSED:
            raise RuntimeError("Volume descompactado excede 75MB")
        for entry in files:
            if not entry.filename.lower().endswith(".csv"):
                print("Arquivo não-CSV:", entry.filename, entry.file_size)
                continue
            with archive.open(entry) as file:
                sample = file.read(16000)
            header_text = None
            for encoding in ("utf-8-sig", "cp1252", "latin-1"):
                try:
                    header_text = sample.decode(encoding)
                    break
                except UnicodeDecodeError:
                    continue
            first_line = header_text.splitlines()[0] if header_text and header_text.splitlines() else ""
            dialect = csv.Sniffer().sniff(first_line, delimiters=";,|\t")
            headers = next(csv.reader([first_line], dialect))
            if len(headers) < 3:
                raise RuntimeError("Cabeçalho com colunas insuficientes")
            print("CSV:", entry.filename, "| tamanho:", entry.file_size,
                  "| codificação:", encoding,
                  "| separador:", repr(dialect.delimiter),
                  "| cabeçalhos:", repr(headers))
    print("Inspeção somente de esquema concluída; nenhum dado financeiro publicado.")


if __name__ == "__main__":
    probe()
