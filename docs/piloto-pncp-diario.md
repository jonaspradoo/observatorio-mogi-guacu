# Piloto de contratação pública PNCP e Diário Oficial

O PNCP tem API de consultas de contratações por publicação (GET `https://pncp.gov.br/api/consulta/v1/contratacoes/publicacao`). A consulta requer datas, modalidade e paginação; utilizamos `codigoMunicipioIbge=3530706` (Mogi Guaçu, segundo IBGE) e modalidade **6 (Pregão Eletrônico)** em uma janela de 14 dias. A API pode ter indisponibilidades.

A importação exige código IBGE da unidade 3530706, UF SP e esfera **M** de órgão Executivo ou Legislativo. Se qualquer registro divergir, interrompe a importação e exige revisão — não mistura órgãos federais com municipais. O JSON preserva título do objeto, número PNCP, órgão, modalidade, situação comunicada, datas, valores estimado e homologado (quando declarados) e link documental, mas não reproduz CPFs ou dados de licitantes. Os valores não são pagamentos e a publicação de uma contratação não comprova contrato celebrado.

**Escopo inicial incompleto:** somente pregões eletrônicos, publicados no período consultado; um zero de resposta não significa que a Prefeitura não licitou. Não buscamos as demais modalidades nem todos os contratos neste piloto. Resultado em `dados-coletados/dados/pncp/pregoes_eletronicos.json` se a API validar integralmente o resultado.

O Diário Oficial municipal tem consulta pública em https://www.imprensaoficialmunicipal.com.br/mogi_guacu . Nesta rodada fazemos apenas diagnóstico técnico da disponibilidade e não extraímos PDFs ou alegamos que editais foram formalmente publicados.

Fontes: [Manual API PNCP](https://www.gov.br/pncp/pt-br/pncp/manuais/ManualPNCPAPIConsultasVerso1.0.pdf), [IBGE](https://www.ibge.gov.br/explica/codigos-dos-municipios.php) e [Diário Oficial](https://www.imprensaoficialmunicipal.com.br/mogi_guacu).

A primeira execução real foi validada em 08/12/2026 (horário de Brasília): quatro pregões eletrônicos de órgãos municipais, três registros de outras esferas descartados, na janela de 25/11 a 08/12. O arquivo de registros tem seção específica no Dossiê Editorial, **não publica artigos**. A rotina foi agendada para terça e sexta às 08h43 (Brasília). O sistema também testa o acesso às páginas públicas do Diário Oficial, mas ainda não extrai atos nem PDFs. Em alguns itens o PNCP devolve valor estimado zero; isso **não significa** ausência de custo e pode refletir orçamento sigiloso ou informação não disponível.
