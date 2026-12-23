// A primeira regra aplicável define o grupo. Não inferir execução ou custo.
const regras: [string, RegExp][] = [
  ["Votos de pesar", /\b(?:pesar pelo|voto de (?:profundo )?pesar|falecimento|condolencias)\b/],
  ["Homenagens e congratulações", /\b(?:aplausos?|congratulacoes|congratulacao|louvor|homenagem postuma|titulo honorifico|honrarias?|titulo de cidadao|titulo de cidada|diploma de honra|medalha do merito|mocao de reconhecimento)\b/],
  ["Denominações", /\b(?:denominacao de|denominacao da|denominacao do|da nome a|denomina|passa a denominar|altera a denominacao)\b/],
  ["Datas e calendário", /\b(?:calendario (?:oficial|municipal|de eventos)|(?:institui|cria|instituicao d[oa]) (?:o |a )?(?:dia|semana|mes|ano) (?:municipal|de|d[ao]|nacional)|dia municipal|semana municipal)\b/],
  ["Pedidos de informação", /\b(?:requer|solicita|requerem|solicitam|requisita|pedido de) (?:que sejam prestad[ao]s |o envio de |a prestacao de )?(?:informacoes|esclarecimentos|copias|documentos|relatorios)\b/],
  ["Orçamento e tributos", /\b(?:credito (?:adicional|suplementar|especial)|orcamento|orcamentari[ao]s?|iptu|tributari[ao]s?|isencao fiscal|renuncia de receita|impostos?|incentivos? fiscais?)\b/],
  ["Limpeza e zeladoria", /\b(?:rocagem|capinacao|capina|limpeza|entulhos?|coleta de lixo|coleta seletiva|poda|mato alto|varricao|descarte irregular|lixeiras?)\b/],
  ["Trânsito e transporte", /\b(?:transito|semaforos?|faixa[s]? de pedestres?|lombadas?|redutor(?:es)? de velocidade|sinalizacao|mao unica|sentido unico|estacionamento|onibus|transporte (?:publico|coletivo|escolar)|ciclovia|ciclofaixa|rotatoria|trafego|placas? de (?:pare|transito)|faixa elevada|radar|mobilidade urbana|fechamento do retorno|abertura de retorno|travessia elevada|placas? indicativas?|abrigo de passageiros)\b/],
  ["Infraestrutura urbana", /\b(?:tapa ?buracos?|buracos?|asfalt\w*|recapeamento|pavimentacao|calcadas?|guias e sarjetas|sarjetas?|bocas? de lobo|bueiros?|iluminacao|lampadas?|drenagem|galerias? (?:de aguas )?pluviais|esgoto|saneamento|rede de agua|pontes?|nivelamento|patrolamento|estradas? (?:rura(?:l|is)|municipais|municipal)|acumulo de agua|aguas? pluviais|galeria de agua|escoamento de agua|alagamentos?|valetas?|canaletas?|erosao|pavimento|cascalhamento|poste de luz|rede eletrica|meio fio|pontos? de luz|vazamento de agua)\b/],
  ["Segurança", /\b(?:patrulhamento|rondas?|guarda (?:civil|municipal)|policiamento|seguranca publica|videomonitoramento|cameras? de (?:seguranca|monitoramento)|violencia domestica|defesa civil)\b/],
  ["Saúde", /\b(?:saude|hospital\w*|ubs|usf|upa|psf|medicamentos?|farmacia|consultas? medicas?|exames?|vacina\w*|doencas?|diabetes|autismo|autista|cancer|ambulancias?|dengue|odontolog\w*|medicos?|fisioterapia|enfermagem|sus)\b/],
  ["Educação", /\b(?:educacao|ensino|escolas?|escolar\w*|emef\w*|emei\w*|creches?|cei|alunos?|merenda|faculdade)\b/],
  ["Meio ambiente e animais", /\b(?:meio ambiente|ambiental|arvores?|arborizacao|animais|animal|caes|gatos|castracao|residuos solidos|reciclagem|nascentes?|reflorestamento)\b/],
  ["Cultura, esporte e lazer", /\b(?:esportes?|esportiv\w*|campo de futebol|quadras?|academia ao ar livre|playgrounds?|parquinhos?|lazer|cultura|cultural|bibliotecas?|turismo)\b/],
  ["Assistência e inclusão", /\b(?:assistencia social|vulnerabilidade|deficiencia|idos[oa]s?|acessibilidade|cadeirantes?|inclusao social|cras|moradia|habitacao)\b/],
];

export function classificar(ementa: string) {
  const texto = ementa.normalize("NFD").replace(/[\u0300-\u036f]/g, "")
    .toLowerCase().replace(/[^a-z0-9]+/g, " ").trim();
  for (const [tema, expressao] of regras) {
    const trecho = texto.match(expressao);
    if (trecho) return { tema, trecho: trecho[0] };
  }
  return { tema: "Sem classificação", trecho: "" };
}
