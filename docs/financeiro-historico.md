# Histórico do Executivo e demais órgãos — 2024 a 2026

O coletor financeiro consome arquivos ZIP anuais do Portal da Transparência do TCE-SP, com município e exercício validados linha a linha, para **Mogi Guaçu**. Os CSVs originais não são persistidos. Somente os valores agregados por mês, órgão e tipo de evento, número de registros, URL de origem e hash SHA-256 do ZIP são armazenados na branch `dados-coletados`.

**Exercícios:** 2024 e 2025 são importações históricas sob demanda; 2026 permanece na rotina de atualização recorrente. As URLs anuais seguem o padrão observado em 2026, mas devem ser validadas pela própria execução. Caso o TCE não disponibilize um arquivo ou os campos mudem, a tarefa falhará sem fabricar valores.

**Cautela:** empenhos, valores liquidados, valores pagos e anulações são classes diferentes. Não somá-las para representar despesa total. Cada órgão deve ser identificado separadamente, evitando chamar o conjunto de órgãos de "gasto da Prefeitura". Comparar apenas períodos equivalentes, quando a completude do exercício for conferida. Não há acusações ou artigos automatizados.

Execução manual: `PYTHONPATH=. python -m scripts.collect_financeiro_zip --ano 2025`.

Verificação no Actions: **Importar historico financeiro TCE-SP (2024 e 2025)**. Os dados ficarão em `dados/financeiro/<ano>/resumo_zip.json`.
