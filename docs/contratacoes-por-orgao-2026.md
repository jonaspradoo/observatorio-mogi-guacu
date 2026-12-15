# Contratações públicas por órgão — integração inicial 2026

## Fontes e limite de interpretação

O catálogo é produzido exclusivamente a partir da API pública de contratações por data de publicação do PNCP: https://pncp.gov.br/api/consulta/v1/contratacoes/publicacao.

O pipeline consulta as modalidades cadastradas 1–13 em cada janela, filtra a localização da unidade (código IBGE 3530706) e a esfera municipal, descartando registros de outras esferas e poderes não identificáveis. A coleta precisa concluir **todas** as modalidades e páginas; falhas não substituem a versão anterior. Os órgãos são identificados por CNPJ, não apenas por correspondência textual.

- Prefeitura: **45.301.264/0001-13** (identificado no site e nos documentos oficiais do Município).
- Hospital Municipal Dr. Tabajara Ramos: **59.015.438/0001-96** (identificado no PNCP).

O JSON derivado em `dados-coletados/dados/pncp/contratacoes_por_orgao_2026.json` apresenta apenas publicações correspondentes a esses dois CNPJs. Outros órgãos continuam no catálogo bruto, sem aparecer indevidamente no painel da Prefeitura. O site mostra objeto, modalidade, data, situação, link e valor estimado **somente quando positivo**. Valor zero não é interpretado como contratação gratuita.

**Não confundir** publicação de contratação com contrato assinado, pagamento efetuado, compra finalizada ou irregularidade. A lista é parcial: reflete as janelas efetivamente coletadas, não todo o exercício de 2026. Ausência de registro no histórico não demonstra ausência de licitações.

## Operação

O workflow `.github/workflows/pncp-municipal-amplo.yml` executa terça e sexta, 08h35 (Brasília), coletando os últimos 14 dias e preservando o histórico por ID. Para retrocoleta de 2026, pode ser executado manualmente com `inicio` e `fim` no formato AAAA-MM-DD, até 31 dias por execução. Cada execução consulta todas as 13 modalidades.

Os dados são publicados no site após validação determinística; artigos do Observatório ainda exigem autorização editorial. O layout existente foi preservado com uma lista documental mínima nas páginas Prefeitura e Hospital. A Câmara continua sem painel de contratações nesta etapa.

A coleta em 2027 exigirá ampliar o intervalo de exercícios autorizado e publicar um catálogo correspondente ao novo ano. Não buscamos 2024 ou 2025 neste escopo.
