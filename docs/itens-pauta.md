## Extração dos itens legislativos

O script `scripts/collect_itens_pauta.py` baixa somente os 8 PDFs de pauta mais recentes e lê **apenas a primeira página** com `pypdf`. Identifica exclusivamente itens com rótulo `Item 01 - Projeto de Lei nº ... - Autor - Partido - Ementa`. Registra tipo, número, ano, autor conforme PDF, partido conforme PDF, ementa, posição na pauta, data e URL da evidência, além do SHA256 do documento.

**Limites:** não confundir autoria informada na pauta com confirmação cadastral da matéria; não determina tramitação ou votação; não faz OCR de imagens; PDFs antigos ou formatos divergentes podem não ser reconhecidos. Falha integral não apaga arquivos anteriores. Alterações em PDFs da mesma pauta substituem o registro anterior. Histórico em `dados-coletados/dados/itens_pauta.json`.

Para executar manualmente:

```bash
python -m pip install -r scripts/requirements.txt
python -m unittest discover -s tests -v
python scripts/collect_pautas.py
python scripts/collect_itens_pauta.py
```
