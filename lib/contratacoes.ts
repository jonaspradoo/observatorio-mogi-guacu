export const PNCP_CATALOGO_PUBLICO =
  "https://raw.githubusercontent.com/jonaspradoo/observatorio-mogi-guacu/dados-coletados/dados/pncp/contratacoes_por_orgao_2026.json";

const BASE = "https://pncp.gov.br/api/consulta/v1/contratacoes/publicacao";
const CNPJS: Record<string, string> = {
  prefeitura: "45301264000113",
  "hospital-municipal": "59015438000196",
};

export type Contratacao = {
  id: string;
  publicado_em: string;
  objeto: string;
  modalidade: string;
  situacao: string;
  valor_estimado: string | null;
  url: string;
};
export type ResumoContratacoes = {
  registros: Contratacao[];
  total: number;
  periodo: { inicio: string; fim: string };
};

function objeto(x: unknown): x is Record<string, unknown> {
  return x !== null && typeof x === "object" && !Array.isArray(x);
}

export function validarContratacoes(dados: unknown, slug: string): ResumoContratacoes | null {
  if (!CNPJS[slug] || !objeto(dados)) return null;
  if (dados.schema !== 1 || dados.status !== "catalogo_documental_validado_automaticamente" ||
      dados.ano !== 2026 || dados.municipio_ibge !== 3530706 || dados.fonte !== BASE ||
      !objeto(dados.orgaos) || Object.keys(dados.orgaos).length !== 2 ||
      !Object.keys(CNPJS).every((id) => Array.isArray((dados.orgaos as Record<string, unknown>)[id])) ||
      !objeto(dados.ultima_janela)) return null;

  const inicio = dados.ultima_janela.inicio;
  const fim = dados.ultima_janela.fim;
  if (typeof inicio !== "string" || typeof fim !== "string" ||
      !/^2026-\d{2}-\d{2}$/.test(inicio) || !/^2026-\d{2}-\d{2}$/.test(fim) ||
      !Number.isFinite(Date.parse(inicio)) || !Number.isFinite(Date.parse(fim)) ||
      inicio > fim) return null;

  for (const [id, cnpj] of Object.entries(CNPJS)) {
    const rows = dados.orgaos[id] as unknown[];
    if (rows.length > 50000) return null;
    const seen = new Set<string>();
    for (const item of rows) {
      if (!objeto(item) || typeof item.id !== "string" ||
          !new RegExp("^" + cnpj + "-\\d-\\d{1,10}/\\d{4}$").test(item.id) ||
          seen.has(item.id) || item.cnpj_orgao !== cnpj ||
          typeof item.publicado_em !== "string" ||
          !/^2026-\d{2}-\d{2}$/.test(item.publicado_em) ||
          !Number.isFinite(Date.parse(item.publicado_em)) ||
          typeof item.objeto !== "string" || item.objeto.trim().length === 0 ||
          item.objeto.length > 7000 ||
          typeof item.modalidade !== "string" ||
          typeof item.situacao !== "string" ||
          typeof item.url !== "string" ||
          !new RegExp("^https://pncp\\.gov\\.br/app/editais/" + cnpj + "/\\d{4}/\\d+$").test(item.url) ||
          !(item.valor_estimado === null ||
            (typeof item.valor_estimado === "string" && /^\d+(?:\.\d+)?$/.test(item.valor_estimado)))) return null;
      const controlYear = item.id.split('/')[1];
      if (!item.url.includes('/' + controlYear + '/')) return null;
      seen.add(item.id);
    }
  }
  const registros = dados.orgaos[slug] as Contratacao[];
  return { registros: registros.slice(0, 12), total: registros.length, periodo: { inicio, fim } };
}
