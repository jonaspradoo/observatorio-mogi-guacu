# Diagnóstico de integração legislativa

A Câmara possui o [portal de matérias](https://sistema.camaramogiguacu.sp.gov.br/consultas/materia/pesquisa_materias) e [portal de sessões](https://sistema.camaramogiguacu.sp.gov.br/consultas/sessao_plenaria/sessao_plenaria_index_html). Ambos apresentam interfaces dinâmicas.

Antes de criar um coletor de resultados, o diagnóstico `scripts/diagnostico_portal.py` investiga somente a acessibilidade de HTML, RSS e referências de scripts/formulários. **Não coleta status, aprovações, resultados de votação ou autores.** Um link para pesquisa de matérias não representa prova de aprovação.

A rotina `Diagnosticar fontes legislativas oficiais` pode ser executada manualmente. Os resultados são apenas logs técnicos do Actions. Após inspecionar os caminhos e métodos de acesso, deve-se implementar parser específico com testes de documentos oficiais, integridade e rastreabilidade, antes de incorporar eventos ao Dossiê Editorial.

A [seção de notícias da Câmara](https://camaramogiguacu.sp.gov.br/category/noticias/) é fonte institucional complementar, não substitui ata, painel de votação ou registro formal de tramitação.
