# Dados financeiros — ZIP oficial do TCE-SP (2026)

O [Portal da Transparência do TCE-SP](https://transparencia.tce.sp.gov.br/municipio/mogi-guacu) publica o arquivo ZIP de despesas detalhadas: https://transparencia.tce.sp.gov.br/sites/default/files/csv/despesas-mogi-guacu-2026.zip

O esquema do CSV foi inspecionado em execução real de GitHub Actions: arquivo `despesas-mogi-guacu-2026.csv`, separado por ponto e vírgula, texto CP1252 e colunas `ano_exercicio`, `ds_municipio`, `ds_orgao`, `mes_referencia`, `tp_despesa`, `nr_empenho`, `dt_emissao_despesa`, `vl_despesa`, entre outras.

O script `scripts/collect_financeiro_zip.py` valida dados e monta **somente agregados por mês, órgão e valor original de `tp_despesa`**. Não persiste nomes de fornecedores, CPF/CNPJ nem linhas individuais. Guarda URL e checksum SHA256 do ZIP consultado. Um erro de esquema, município, tamanho, exercício ou valor aborta a escrita, mantendo o histórico anterior.

O resumo fica em `dados-coletados/dados/financeiro/2026/resumo_zip.json`, **marcado experimental, não publicar**. A classificação precisa do campo `tp_despesa` deverá ser verificada antes de anunciar números como "gasto", "pagamento" ou criar alertas. Empenhado, liquidado e pago não são equivalentes. O dossiê editorial passa a incluir uma seção **experimental** com valores separados por tipo original apenas quando o arquivo validado estiver presente. Não calcula um total único, não gera alertas sobre pessoas e não publica artigos.

Executar: `PYTHONPATH=. python -m scripts.collect_financeiro_zip`. A rotina GitHub Actions foi validada contra o ZIP real de 2026 e será agendada para terças e sextas às 08h13 (Brasília), além de permitir execução manual. Erros mantêm os últimos agregados confirmados. No futuro, o ano e o arquivo terão de ser atualizados para 2027.
