# Integração experimental — despesas do TCE-SP

Fonte oficial: https://transparencia.tce.sp.gov.br/apis

A API documenta `GET /api/json/despesas/{municipio}/{exercicio}/{mes}` com despesas individualizadas e eventos como `Empenhado`, `Liquidado`, `Pago`, `Reforço`, `Anulação`. A documentação inclui exemplos antigos; **compatibilidade com o exercício 2026 não foi confirmada antes da implantação**.

A rotina `scripts/collect_financeiro_tce.py` exige ano/mês explícitos e só grava em `dados/financeiro/AAAA/MM.json` se a resposta for uma lista não vazia, tiver os campos reconhecidos e passar as verificações de esquema, datas e valores monetários.

Somente totais **por órgão e evento** e a quantidade de registros entram no arquivo de saída, com URL e SHA256 da resposta. **Não armazenar nomes nem CPF/identificadores de pessoas físicas** nos agregados. Os grupos não constituem total de gastos: empenhado, liquidado e pago são fases distintas e não podem ser somados entre si.

Para teste supervisionado:
```bash
python -m unittest discover -s tests -v
python scripts/collect_financeiro_tce.py --ano 2026 --mes 11
```

Até que o endpoint do ano corrente seja confirmado, nenhuma coleta financeira será agendada, e o dossiê editorial não exibirá valores financeiros. Falhas de rede e formatos inesperados devem manter o último arquivo intacto.

**Atenção**: as regras de despesas não devem ser usadas para inferir culpa, irregularidade ou pagamento sem checagem do evento e documentos.
