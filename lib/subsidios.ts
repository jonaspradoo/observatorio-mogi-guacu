/**
 * Projeção informativa — NÃO corresponde a transferências de recursos em tempo real.
 *
 * Dados: Câmara Municipal de Mogi Guaçu, panorama geral 2026:
 * 13 vereadores, subsídio bruto mensal por vereador R$ 9.288.
 * Distribuição linear dos 12 subsídios mensais pelo ano civil 2026,
 * sem incluir eventual 13º, terço de férias, descontos, licenças ou assessorias.
 */
export const REMUNERACAO_VEREADORES = {
  ano: 2026,
  quantidade: 13,
  valorMensalCentavos: 928800,
  meses: 12,
  inicioMs: Date.UTC(2026, 0, 1),
  fimMs: Date.UTC(2027, 0, 1),
  fonteUrl: "https://camaramogiguacu.sp.gov.br/panorama-geral/",
  fonteNormativaUrl: "https://www.camaramogiguacu.sp.gov.br/imgs/ordem_do_dia_21_08.pdf#page=18",
} as const;

export function estimarSubsidosCentavos(instanteMs: number): number {
  const base = REMUNERACAO_VEREADORES;
  const duracao = base.fimMs - base.inicioMs;
  const transcorrido = Math.max(0, Math.min(duracao, instanteMs - base.inicioMs));
  const anualCentavos = base.quantidade * base.valorMensalCentavos * base.meses;
  return Math.floor((anualCentavos * transcorrido) / duracao);
}

export function formatarCentavos(centavos: number): string {
  return new Intl.NumberFormat("pt-BR", { style: "currency", currency: "BRL" })
    .format(centavos / 100);
}
