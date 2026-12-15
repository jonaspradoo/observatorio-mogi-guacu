/**
 * Os números públicos são lidos do resumo compacto gerado pelo validador
 * determinístico, não do arquivo bruto experimental.
 * O validador salva um arquivo somente se reconcilia tipo, órgão, período
 * e contagem com o ZIP do TCE-SP. Nenhum editorial é publicado por ele.
 */
export const URL_DADOS_FINANCEIROS =
  "https://raw.githubusercontent.com/jonaspradoo/observatorio-mogi-guacu/dados-coletados/dados/financeiro/2026/painel_validado.json";
export const ZIP_OFICIAL =
  "https://transparencia.tce.sp.gov.br/sites/default/files/csv/despesas-mogi-guacu-2026.zip";
export const PAINEL_TCE = "https://transparencia.tce.sp.gov.br/municipio/mogi-guacu/2026";

const ORGANIZATIONS = {
  prefeitura: "PREFEITURA MUNICIPAL DE MOGI GUAÇU",
  "hospital-municipal": "HOSPITAL MUNICIPAL DR. TABAJARA RAMOS",
} as const;
const FASES = ["Empenhado", "Valor Liquidado", "Valor Pago"] as const;
type Fase = (typeof FASES)[number];

export type FinanceiroOrgao = {
  ano: 2026;
  ateMes: number;
  periodo: string;
  eventos: { tipo: Fase; valor: string; linhas: number }[];
  fonte: string;
};
type Evento = { valor_reais: string; quantidade_linhas: number };
type Orgao = { orgao: string; eventos: Record<Fase, Evento> };
type Painel = {
  schema: number;
  status: string;
  ano: number;
  ultimo_mes: number;
  municipio: string;
  fonte: string;
  sha256_zip: string;
  registros_fonte: number;
  gerado_em: string;
  orgaos: Record<string, Orgao>;
};

function objeto(v: unknown): v is Record<string, unknown> {
  return typeof v === "object" && v !== null && !Array.isArray(v);
}

export function resumoFinanceiroValidado(dados: unknown, slug: string): FinanceiroOrgao | null {
  const esperado = ORGANIZATIONS[slug as keyof typeof ORGANIZATIONS];
  if (!esperado || !objeto(dados)) return null;
  const d = dados as Painel;
  if (d.schema !== 1 || d.status !== "validado_automaticamente_com_ressalvas" ||
      d.municipio !== "Mogi Guaçu" || d.ano !== 2026 ||
      d.fonte !== ZIP_OFICIAL || typeof d.sha256_zip !== "string" ||
      !/^[0-9a-f]{64}$/.test(d.sha256_zip) ||
      !Number.isSafeInteger(d.registros_fonte) || d.registros_fonte < 1 ||
      !Number.isInteger(d.ultimo_mes) || d.ultimo_mes < 1 || d.ultimo_mes > 12 ||
      typeof d.gerado_em !== "string" || !Number.isFinite(Date.parse(d.gerado_em)) ||
      !objeto(d.orgaos) || Object.keys(d.orgaos).length !== 2 ||
      Object.keys(ORGANIZATIONS).some((key) => !Object.prototype.hasOwnProperty.call(d.orgaos, key))) return null;
  const mes = d.ultimo_mes;
  const nomesMeses = ["janeiro", "fevereiro", "março", "abril", "maio", "junho",
    "julho", "agosto", "setembro", "outubro", "novembro", "dezembro"];
  for (const [id, name] of Object.entries(ORGANIZATIONS)) {
    const org = d.orgaos[id];
    if (!objeto(org) || org.orgao !== name || !objeto(org.eventos) ||
        Object.keys(org.eventos).length !== 3 ||
        FASES.some((tipo) => !Object.prototype.hasOwnProperty.call(org.eventos, tipo))) return null;
    for (const tipo of FASES) {
      const evt = org.eventos[tipo];
      if (!objeto(evt) || typeof evt.valor_reais !== "string" ||
          !/^\d{1,13}\.\d{2}$/.test(evt.valor_reais) ||
          !Number.isSafeInteger(evt.quantidade_linhas) ||
          evt.quantidade_linhas <= 0) return null;
    }
  }
  const atual = d.orgaos[slug];
  const formatar = (valor: string): string => {
    const centavos = BigInt(valor.replace(".", ""));
    const reais = centavos / BigInt(100);
    const resto = (centavos % BigInt(100)).toString().padStart(2, "0");
    return "R$ " + reais.toString().replace(/\B(?=(\d{3})+(?!\d))/g, ".") + "," + resto;
  };
  return {
    ano: 2026,
    ateMes: mes,
    periodo: "Janeiro a " + nomesMeses[mes - 1] + " de 2026",
    eventos: FASES.map((tipo) => ({
      tipo,
      valor: formatar(atual.eventos[tipo].valor_reais),
      linhas: atual.eventos[tipo].quantidade_linhas,
    })),
    fonte: ZIP_OFICIAL,
  };
}
