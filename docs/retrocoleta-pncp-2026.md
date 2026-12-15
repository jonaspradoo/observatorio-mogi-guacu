# Retrocoleta histórica PNCP de 2026

A consulta de duas semanas confirmou o funcionamento da API, mas deixa lacunas desde janeiro. Esta rotina recupera **um mês completo por execução**, de novembro em direção a janeiro de 2026; depois de 31 de dezembro de 2026, pode recuperar dezembro integralmente. O progresso é salvo em `dados-coletados/dados/pncp/retrocoleta_2026.json`.

Uma execução só é considerada concluída quando **todas as 13 modalidades e páginas** daquele mês foram processadas sem erros. A publicação do catálogo por órgão passa por conferência documental do CNPJ, modalidade, ano e link PNCP. Falhas de API, inclusive HTTP 429, **não alteram o último conjunto validado**, e o mês não é marcado como concluído.

O workflow roda diariamente às 07h05 (Brasília), evitando realizar todas as consultas históricas de uma só vez. Ele para de enviar consultas quando todos os meses estiverem concluídos. Também pode ser executado manualmente pelo GitHub Actions. Como o PNCP pode acrescentar ou corrigir registros antigos, "mês concluído" significa *consultado integralmente naquela execução*, não prova de acervo definitivo. A atualização corrente segue com janelas móveis de 14 dias.

Em toda etapa: sem dados pessoais, sem atribuir fornecedor, sem tratar edital como contrato assinado e sem publicar editoriais automaticamente.
