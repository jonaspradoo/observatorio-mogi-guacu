export type Orgao = {
  slug: string;
  nome: string;
  resumo: string;
  assuntos: string[];
  fonteNome: string;
  fonteUrl: string;
};

export const orgaos: Orgao[] = [
  {
    slug: "prefeitura",
    nome: "Prefeitura",
    resumo: "Gastos da administração municipal, decisões do Executivo e contratações públicas.",
    assuntos: ["Despesas públicas", "Licitações e contratos", "Atos do Executivo"],
    fonteNome: "Transparência do TCE-SP",
    fonteUrl: "https://transparencia.tce.sp.gov.br/",
  },
  {
    slug: "camara-municipal",
    nome: "Câmara Municipal",
    resumo: "Projetos de lei, pautas das sessões e despesas do Legislativo.",
    assuntos: ["Pautas e projetos", "Atividade legislativa", "Despesas e contratos"],
    fonteNome: "Site oficial da Câmara",
    fonteUrl: "https://camaramogiguacu.sp.gov.br/",
  },
  {
    slug: "hospital-municipal",
    nome: "Hospital Municipal",
    resumo: "Contratações, despesas e documentos públicos do Hospital Dr. Tabajara Ramos.",
    assuntos: ["Licitações e contratos", "Despesas públicas", "Publicações oficiais"],
    fonteNome: "Portal Nacional de Contratações Públicas",
    fonteUrl: "https://pncp.gov.br/app/editais",
  },
  {
    slug: "samae",
    nome: "SAMAE",
    resumo: "Contratações, investimentos e despesas dos serviços municipais de água e esgoto.",
    assuntos: ["Despesas públicas", "Licitações e contratos", "Atos administrativos"],
    fonteNome: "Transparência do TCE-SP",
    fonteUrl: "https://transparencia.tce.sp.gov.br/",
  },
  {
    slug: "feg",
    nome: "FEG",
    resumo: "Despesas, contratações e atos da Fundação Educacional Guaçuana.",
    assuntos: ["Despesas públicas", "Licitações e contratos", "Publicações oficiais"],
    fonteNome: "Transparência do TCE-SP",
    fonteUrl: "https://transparencia.tce.sp.gov.br/",
  },
];

export function buscarOrgao(slug: string): Orgao | undefined {
  return orgaos.find((orgao) => orgao.slug === slug);
}
