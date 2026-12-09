# Dossiê editorial — fluxo de análise humana

O sistema coleta dados oficiais automaticamente; os dossiês **não são artigos públicos** e não passam pela Vercel. Servem somente para leitura e apuração com aprovação editorial posterior.

## Entregas

Na branch `dados-coletados`:
- `dossies/ultimo.md`: resumo legível, com links para as fontes.
- `dossies/ultimo.json`: recorte completo, inventário e diferenças.
- `dossies/<identificador>.md` e `.json`: versões anteriores para auditoria.

O ChatGPT pode recuperar esses documentos pela integração GitHub durante a conversa quando solicitado, sem necessidade de copiar o conteúdo. O workflow `Dossiê editorial — relatórios para revisão` roda nas terças e sextas (09h47, Brasília), podendo ser acionado manualmente na aba GitHub Actions.

A primeira execução cria uma linha de base. Da segunda em diante, registra IDs novos, alterados e ausentes com base no inventário anterior, **sem inferir o motivo**. O recorte principal tem 14 dias **pela data da sessão**, com pauta futura em seção separada. O sistema não conhece a data de publicação do PDF; não classifica automaticamente diferenças como notícias da semana.

### Garantias e limites

Não se infere que um projeto foi votado, aprovado ou rejeitado. O coletor atual só extrai parte das primeiras páginas de PDFs recentes; ainda não há coleta de contratos ou de pagamentos. Não se publicam artigos, acusações ou avaliações sem a conferência documental e autorização explícita do editor. A pasta `dossies` pertence à branch de dados, que não é a branch de deploy.

Para execução manual:
```bash
python scripts/gerar_dossie.py
```
Requer `dados/pautas.json` e `dados/itens_pauta.json` no diretório de trabalho.