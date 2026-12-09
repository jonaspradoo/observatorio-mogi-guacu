# Catálogo PNCP municipal amplo — piloto

O piloto restrito retornou apenas quatro pregões eletrônicos do Hospital Municipal no período de 25/11/2026 a 08/12/2026. Isso NÃO mede a cobertura do PNCP, pois a modalidade era 6 e o recorte de 14 dias.

A coleta ampliada consulta **todas as 13 modalidades da tabela de domínio da API** em uma janela inicial de 14 dias, filtrando unidade no município IBGE 3530706 e mantendo somente registros cuja esfera do órgão seja M (municipal) e poder E ou L. Não exclui hospitais, autarquias, fundações ou Câmara; órgãos são agrupados por CNPJ e não presumidos apenas pelo nome. Registros federais ou estaduais sediados no município são descartados e contabilizados.

Fonte: https://www.gov.br/pncp/pt-br/pncp/manuais/ManualPNCPAPIConsultasVerso1.0.pdf

Os documentos têm caráter de contratação publicada, não são automaticamente contratos assinados ou despesas pagas. Valores 0 ou não informados não significam custo zero. Não se emite suspeita ou conclusão de corrupção com base em dados estruturados isolados.

Arquivo: `dados-coletados/dados/pncp/contratacoes_municipais.json`. A execução inicial é pontual e tem proteção contra paginação truncada. Anos anteriores, contratos assinados, aditivos e Diário Oficial serão etapas distintas, após validação desta coleta e identificação de lacunas. Nenhum artigo é publicado automaticamente.
