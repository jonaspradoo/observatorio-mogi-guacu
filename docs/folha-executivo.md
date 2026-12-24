# Folha da equipe do prefeito

O painel lê lib/folha-executivo.json na construção do site. O importador recebe um recorte mensal revisado da Prefeitura de Mogi Guaçu. Não há download automático. O formato bruto da exportação ainda precisa ser conferido. A fonte exibida é o Portal da Transparência municipal.

## Preparar fora do repositório

1. Use o cabeçalho de docs/modelo-folha.csv, UTF-8, separado por ponto e vírgula. Guarde o arquivo de trabalho fora do Git. Não inclua CPF, RG, matrícula, dados bancários ou descontos pessoais.
2. Use uma linha por vínculo e mês (AAAA-MM). Consolide rubricas antes de importar. Use códigos locais em pessoa e vinculo, repetindo o código da pessoa nos vínculos realmente distintos. Os códigos são substituídos na importação. Não duplique o pagamento de quem acumula funções.
3. Informe nome público, cargo, lotação (Gabinete ou nome da pasta em lib/secretarias.json) e grupo. Use Prefeito e vice, Chefia de gabinete, Secretários, Adjuntos, Assessores ou Outros comissionados. Exclua outros órgãos e servidores fora do recorte. Confira os atos de nomeação em caso de dúvida.
4. Use valores brutos em reais com duas casas decimais e vírgula. Em encargos, deixe vazio se desconhecido. Use 0,00 somente se comprovado. Valores negativos e lançamentos que não possam ser reconciliados exigem revisão antes da carga.
5. Confira a cobertura de todas as unidades e os totais do mesmo recorte na fonte. O importador compara com os controles fornecidos e não detecta uma ausência que também esteja nos controles.

## Prévia e confirmação

Exemplo fictício na raiz do projeto

```sh
python -m scripts.importar_folha /tmp/recorte.csv --mes 2026-01 --vinculos 2 --bruto 1700,04
```

Confira a prévia por grupo. Repita com --confirmar apenas para um mês completo e verificado. Revise a alteração local antes de integrar. Uma competência já registrada não é sobrescrita. A confirmação local não publica o site.
