# Painéis financeiros de 2026 — validação automática

Os indicadores nas páginas **Prefeitura** e **Hospital Municipal Dr. Tabajara Ramos** continuam documentais, com os tipos originais `Empenhado`, `Valor Liquidado` e `Valor Pago` exibidos separadamente. Não são somados entre si. Não representam contratos individualizados, custo final nem irregularidades.

## Origem e processo

1. O GitHub Actions `.github/workflows/coleta-financeiro-zip.yml` coleta o ZIP anual de 2026 do TCE-SP e mantém o resumo original classificado como **experimental** em `dados-coletados/dados/financeiro/2026/resumo_zip.json`.
2. A rotina `scripts/validar_painel_financeiro.py` confere deterministamente origem, ano, município, checksum SHA256 do ZIP, total de registros, contagem por categoria, cinco órgãos conhecidos, duplicidade de agregados e continuidade de competências.
3. Para Prefeitura e Hospital, todos os meses devem conter as três categorias usadas no painel. Uma competência ausente não é confundida com valor zero.
4. O validador gera somente as somas consolidadas e metadados de auditoria em `dados-coletados/dados/financeiro/2026/painel_validado.json`.
5. O site consome **somente o painel validado**, revalidando a requisição a cada hora. Novas versões do ZIP não precisam de novo deploy da Vercel. O frontend confere esquema, categoria, identificação de cada órgão, valores e fonte oficial antes de apresentar os indicadores.

A coleta e a validação executam no mesmo workflow às **terças e sextas-feiras, 08h13 (Brasília)** e também podem ser disparadas manualmente pelo GitHub Actions.

**Falha fechada:** se a importação ou a validação falhar, o workflow não publica a revisão do resumo nem substitui o último painel válido. O histórico anterior permanece armazenado. Caso o último painel existente seja inconsistente, o site mostra indisponibilidade. As atualizações do painel dependem da execução válida do pipeline, não de aprovação de artigo.

## Limitações e auditoria

- A validação é **estrutural**; não certifica a adequação contábil, a veracidade do órgão de origem ou cumprimento de prazos legais.
- Alterações de nomenclatura dos órgãos, novas categorias, falta de registros, queda na competência ou somas negativas inesperadas interrompem a atualização e precisam de investigação técnica.
- Correções oficiais em meses anteriores são aceitas quando todo o arquivo é consistente e a competência não retrocede.
- O validador mantém o SHA256 informado pelo ZIP oficial, o período, total de eventos originais e data de geração.
- O site **não publica editoriais automaticamente** nem interpreta dados como corrupção comprovada.
- Novos exercícios, a partir de 2027, precisarão de configuração explícita; 2024/2025 não são ampliados.
- Os arquivos estão na branch pública `dados-coletados`, enquanto código e layout ficam em `main`.

Fonte: https://transparencia.tce.sp.gov.br/sites/default/files/csv/despesas-mogi-guacu-2026.zip
