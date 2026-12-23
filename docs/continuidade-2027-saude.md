# Continuidade dos coletores e monitor de cobertura — dezembro de 2026

## Objetivo
Manter dados de exercícios distintos segregados, sem alterar o layout público nem a política editorial. O foco da coleta começa em 2026; arquivos 2024–2025 já existentes não são removidos.

## PNCP
- O coletor aceita publicações **a partir de 2026**, dentro de uma única janela anual.
- Em 2026 conserva os arquivos legados:
  - `dados/pncp/contratacoes_municipais.json`
  - `dados/pncp/contratacoes_por_orgao_2026.json`
- A partir de 2027, o workflow usa `dados/pncp/AAAA/contratacoes_municipais.json` e `dados/pncp/AAAA/contratacoes_por_orgao.json`.
- Nas primeiras duas semanas de janeiro, a janela rolante começa em 1º de janeiro, para **não misturar anos**.
- A contagem de zero registros em uma janela do PNCP não prova inexistência de contratações.
- A retrocoleta de 2026 continua até que seus meses estejam documentados; não é eliminada na virada do ano.

## TCE-SP
- Coleta automaticamente o ZIP do exercício corrente a partir de 2026, sem sobrescrever `dados/financeiro/2026/*`.
- Para exercícios novos, usa `dados/financeiro/AAAA/resumo_zip.json` e `painel_validado.json`.
- O validador continua exigindo municípios, órgãos, competência e tipologias compatíveis antes de liberar indicadores.
- Se o ZIP de exercício recém-iniciado não existir na origem (HTTP 404 nos três primeiros meses), a execução registra indisponibilidade **sem fabricar dados**. Outros erros continuam bloqueantes.
- A interface pública atual permanece com referência explícita a 2026; a exibição de séries de 2027 será uma etapa posterior e não deve ser confundida com a coleta de 2027.

## Saúde dos arquivos
- `scripts/status_coletas.py` produz `dados/status_coletas.json` na branch de dados junto ao dossiê editorial.
- Registra últimos arquivos disponíveis, período consultado, quantidade de registros PNCP, meses históricos pendentes, última competência financeira e quantidade de pautas.
- **Não é um relatório de saúde em tempo real dos jobs GitHub Actions**: ausências e desatualizações de dados precisam ser confrontadas com o log dos jobs.
- O conteúdo é técnico e interno ao processo; artigos continuam exigindo aprovação manual.

## Concorrência e preservação de dados

O GitHub Actions pode cancelar uma execução **pendente** quando vários workflows compartilham o mesmo grupo. Para evitar isso, PNCP mantém sua própria fila serializada (`dados-pncp`), enquanto Câmara, TCE, monitor e dossiê passam a ter filas distintas.

Como todas gravam na mesma branch de dados, workflows de fontes diferentes tentam atualizar suas alterações com `git fetch` e `git rebase` em até três tentativas quando o remoto avança antes do push. Em conflito real de conteúdo, o workflow ainda falha sem sobrescrever dados. A rotina PNCP permanece serializada para não disputar os mesmos arquivos.

O objetivo é reduzir cancelamentos por trabalhos independentes, sem prometer ausência de falhas externas de rede e sem ignorar validações.
