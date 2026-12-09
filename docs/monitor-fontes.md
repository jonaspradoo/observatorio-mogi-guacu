# Monitor de atualização das fontes públicas

A rotina registra observações de consulta do arquivo oficial de despesas do TCE-SP (exercício 2026), sem acusar nenhum órgão de atraso.

Campos: data/hora da consulta em Brasília, mês mais recente presente no ZIP de 2026, lista de meses presentes, checksum SHA256 do arquivo, eventual mudança desde a consulta anterior, e data de atualização **exibida no painel do TCE-SP** quando reconhecível. Caso a data do painel não seja identificável, grava `null`, nunca inventa uma data. Um histórico de até 120 observações fica na branch `dados-coletados`, em `dados/monitor_fontes.json`.

Fontes:
- https://transparencia.tce.sp.gov.br/municipio/mogi-guacu/2026
- https://transparencia.tce.sp.gov.br/sites/default/files/csv/despesas-mogi-guacu-2026.zip

A rotina roda terça e sexta às 09h02 Brasília, após o coletor financeiro e antes do dossiê editorial. Pode ser acionada manualmente no GitHub Actions. O relatório distingue **competência do arquivo** de **data de atualização indicada pelo TCE**. Não conhece a data em que a Prefeitura enviou os dados e não pode concluir descumprimento de prazo.

A data mostrada no painel do TCE-SP pode referir-se a alterações em dados mais antigos, e nem sempre indica o último mês existente. Ausência de novas competências não prova omissão de prestação de contas.
