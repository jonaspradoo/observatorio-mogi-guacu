/**
 * Painel documental de despesas 2026 do TCE-SP.
 *
 * O importador bruto classifica os agregados como experimentais. O site
 * só libera a versão explicitamente conferida (SHA-256 do ZIP) e aplica
 * validações adicionais de município, fonte, órgãos, meses e eventos.
 * Se houver revisão do arquivo, suspende os valores até nova conferência.
 */
export const URL_DADOS_FINANCEIROS = "https://raw.githubusercontent.com/jonaspradoo/observatorio-mogi-guacu/dados-coletados/dados/financeiro/2026/resumo_zip.json";
// Hash de objeto Git validado para este snapshot, evita exibir alterações não revisadas.
export const BLOB_APROVADO = "740a344219d0f79a28bd364de0c473555ad5c73e";
export const ZIP_OFICIAL = "https://transparencia.tce.sp.gov.br/sites/default/files/csv/despesas-mogi-guacu-2026.zip";
export const PAINEL_TCE = "https://transparencia.tce.sp.gov.br/municipio/mogi-guacu/2026";
const HASH_CONFERIDO = "1bf51c6e7b04814320e5f0d68c120719868a95e4e3e430e85c7527a19152c8e4";

const ORGAOS = {
  prefeitura: "PREFEITURA MUNICIPAL DE MOGI GUAÇU",
  "hospital-municipal": "HOSPITAL MUNICIPAL DR. TABAJARA RAMOS",
} as const;
const TODAS_UNIDADES = new Set([
  "PREFEITURA MUNICIPAL DE MOGI GUAÇU",
  "HOSPITAL MUNICIPAL DR. TABAJARA RAMOS",
  "CÂMARA MUNICIPAL DE MOGI GUAÇU",
  "SAMAE-SERVIÇO AUTON. ÁGUA E ESGOTO",
  "FEG-FUNDAÇÃO EDUCACIONAL GUAÇUANA",
]);
const TIPOS = ["Empenhado", "Valor Liquidado", "Valor Pago", "Anulação"] as const;
type Tipo = (typeof TIPOS)[number];
type Linha = { mes: number; orgao: string; tipo_original: Tipo; valor_somado_reais: string; quantidade_linhas: number };
type Fonte = {
  schema: number; status: string; municipio: string; exercicio: number; fonte: string;
  sha256_zip: string; quantidade_registros: number; agregados: Linha[];
};
export type FinanceiroOrgao = {
  ano: number;
  ateMes: number;
  periodo: string;
  eventos: { tipo: Exclude<Tipo, "Anulação">; valor: string; linhas: number }[];
  registros: number;
  fonte: string;
};

export function resumoFinanceiroValidado(dados: unknown, slug: string): FinanceiroOrgao | null {
  const nomeOrgao = ORGAOS[slug as keyof typeof ORGAOS];
  if (!nomeOrgao || !dados || typeof dados !== "object") return null;
  const d = dados as Fonte;
  if (d.schema !== 1 || d.status !== "experimental_nao_publicar" ||
      d.municipio !== "Mogi Guaçu" || d.exercicio !== 2026 ||
      d.fonte !== ZIP_OFICIAL || d.sha256_zip !== HASH_CONFERIDO ||
      !Array.isArray(d.agregados) || d.agregados.length === 0 ||
      !Number.isSafeInteger(d.quantidade_registros) || d.quantidade_registros <= 0) return null;

  let totalLinhas = 0;
  const meses = new Set<number>();
  const orgaos = new Set<string>();
  const entradas = new Set<string>();
  const valores = new Map<Tipo, bigint>();
  const registros = new Map<Tipo, number>();

  for (const l of d.agregados) {
    if (!l || !Number.isInteger(l.mes) || l.mes < 1 || l.mes > 12 ||
        !TODAS_UNIDADES.has(l.orgao) || !TIPOS.includes(l.tipo_original) ||
        !Number.isSafeInteger(l.quantidade_linhas) || l.quantidade_linhas < 1 ||
        typeof l.valor_somado_reais !== "string" ||
        !/^-?\d+\.\d{2}$/.test(l.valor_somado_reais)) return null;
    const key = `${l.orgao}:${l.mes}:${l.tipo_original}`;
    if (entradas.has(key)) return null;
    entradas.add(key);
    meses.add(l.mes);
    orgaos.add(l.orgao);
    totalLinhas += l.quantidade_linhas;
    if (l.orgao !== nomeOrgao) continue;
    const centavos = BigInt(l.valor_somado_reais.replace(".", ""));
    valores.set(l.tipo_original, (valores.get(l.tipo_original) ?? BigInt(0)) + centavos);
    registros.set(l.tipo_original, (registros.get(l.tipo_original) ?? 0) + l.quantidade_linhas);
  }
  if (totalLinhas !== d.quantidade_registros || orgaos.size !== TODAS_UNIDADES.size ||
      !Array.from(TODAS_UNIDADES).every((orgao) => orgaos.has(orgao))) return null;
  const ultimoMes = Math.max(...meses);
  if (!Array.from({ length: ultimoMes }, (_, i) => i + 1).every((m) => meses.has(m)) ||
      !TIPOS.slice(0, 3).every((tipo) => valores.has(tipo))) return null;
  const nomesMes = ["janeiro", "fevereiro", "março", "abril", "maio", "junho",
    "julho", "agosto", "setembro", "outubro", "novembro", "dezembro"];
  const formatar = (centavos: bigint) =>
    new Intl.NumberFormat("pt-BR", { style: "currency", currency: "BRL" })
      .format(Number(centavos) / 100);
  const eventos = (["Empenhado", "Valor Liquidado", "Valor Pago"] as const).map((tipo) => ({
    tipo,
    valor: formatar(valores.get(tipo) ?? BigInt(0)),
    linhas: registros.get(tipo) ?? 0,
  }));
  return {
    ano: 2026,
    ateMes: ultimoMes,
    periodo: `Janeiro a ${nomesMes[ultimoMes - 1]} de 2026`,
    eventos,
    registros: eventos.reduce((n, e) => n + e.linhas, 0),
    fonte: ZIP_OFICIAL,
  };
}
