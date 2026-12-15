# Indicadores financeiros publicados — Prefeitura e Hospital (2026)

## Escopo e origem

As páginas de `/orgaos/prefeitura` e `/orgaos/hospital-municipal` apresentam exclusivamente as somas dos eventos oficiais de despesa do **órgão correspondente**. A fonte é o arquivo anual de despesas do TCE-SP, disponível em https://transparencia.tce.sp.gov.br/sites/default/files/csv/despesas-mogi-guacu-2026.zip . A coleta original armazena apenas valores agregados por mês, órgão e tipo de evento. Nenhum fornecedor, documento individual ou dado pessoal é publicado.

No arquivo conferido nesta rodada, a cobertura vai de **janeiro a outubro de 2026**, com cinco órgãos identificados. Os painéis exibem somente Prefeitura e Hospital. Não são apresentados valores para SAMAE, FEG ou Câmara nestas páginas.

**Importante:** os valores ainda são experimentais, tal como classificados no importador. A liberação se restringe aos três tipos literais `Empenhado`, `Valor Liquidado`, `Valor Pago`. Não se somam os três totais, não se deduz obrigação quitada, contratação efetivada, dívida, desperdício ou irregularidade.

## Política de integridade

A aplicação lê o JSON do histórico público em `dados-coletados/dados/financeiro/2026/resumo_zip.json`. A versão exibida só é aceita quando:

- o **hash de conteúdo Git** coincide com a versão revisada (blob `740a344219d0f79a28bd364de0c473555ad5c73e`);
- o SHA256 do ZIP original corresponde ao snapshot conferido (`1bf51c6e7b04814320e5f0d68c120719868a95e4e3e430e85c7527a19152c8e4`);
- esquema, município, exercício, fonte, cinco órgãos, categorias, soma de registros e meses consecutivos correspondem ao formato validado.

Se qualquer campo mudar, o painel **não publica valores novos sem revisão**, mostrando aviso de indisponibilidade. O backend reconsulta a fonte com cache de uma hora. A atualização não é inteiramente automática até existir uma etapa adicional de verificação dos novos snapshots.

A publicação destes indicadores documentais não autoriza publicação automática de artigos ou investigações editoriais. Dados financeiros não equivalem a condenações ou acusações.

## Próxima etapa

Criar um fluxo automatizado e auditável de aprovação dos novos snapshots para que os painéis acompanhem atualizações sem interromper a leitura de dados já aprovados; depois aprofundar despesas e licitações por órgão.
