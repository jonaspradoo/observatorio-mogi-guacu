# Acesso automatizado ao Portal de Transparência de Mogi Guaçu

## Diagnóstico registrado em 08/12/2026 (horário de Brasília)

A página de acesso público do portal municipal Intertec pode ser consultada no navegador, exibindo datas atualizadas de despesas, receitas, folha e compras. Entretanto, a requisição direta dos runners públicos do GitHub Actions foi recusada antes de retornar HTML:

| Origem | Resultado |
|---|---|
| `https://gpmodmogiguacu.intertecsolucoes.com.br/GPMODMGG/f?p=109:1:::::id_entidade:1` | HTTP 401 |
| Raiz `https://gpmodmogiguacu.intertecsolucoes.com.br/` | HTTP 401 |
| `https://digital.mogiguacu.sp.gov.br/` | HTTP 403 |
| `https://transparencia.tce.sp.gov.br/municipio/mogi-guacu/2026` | HTTP 200 |

Execução verificável: https://github.com/jonaspradoo/observatorio-mogi-guacu/actions/runs/48205199589

**O código HTTP 401/403 não prova que dados estejam ausentes, nem permite atribuir a causa à Prefeitura.** Pode existir proteção de perímetro, acesso limitado a determinadas redes ou outro controle. Não foram executadas tentativas de contorno, autenticação, proxy residencial ou mecanismos de evasão.

## Ação necessária para acesso automatizado de forma regular

Solicitar ao SIC/Secretaria de Tecnologia e Inovação da Prefeitura e/ou administradores técnicos do sistema Intertec:

1. Se existe API pública ou exportação oficial em CSV/JSON/XLSX para despesas, receitas, contratos, licitações e suas datas de atualização.
2. Qual URL/documentação e qual limite de taxa de consulta deve ser usado por projeto cívico sem fins comerciais; se necessário, acesso formal autorizado para aplicações automatizadas.
3. Se os dados possuem campo de competência, última atualização, identificador estável, estágio (empenhado, liquidado, pago), órgão, fornecedor e vínculos com processos licitatórios/contratos.
4. Periodicidade declarada, histórico disponível e formato de exportação, sem exigir dados pessoais além dos legitimamente públicos.
5. Caso não haja API, se é possível disponibilizar extratos estruturados periódicos com URL estável.

Evitar informar no pedido que o portal esteja ilegal ou atrasado: os dados mais recentes podem existir mesmo com HTTP 401 para coleta automatizada.

## Implementação técnica

O monitor registra `status_acesso=acesso_negado` e `codigo_http=401/403` quando ocorrer recusa de acesso, separadamente da competência do TCE. O Dossiê Editorial identifica a indisponibilidade, sem presumir falha de transparência.

Enquanto não houver acesso confirmado, o sistema deve continuar usando a base oficial do TCE-SP, os editais publicados em canais oficiais e o histórico arquivado. Não substituir uma fonte oficial por captura de terceiros sem validação documental.
