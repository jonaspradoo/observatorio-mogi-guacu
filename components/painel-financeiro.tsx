import { createHash } from "node:crypto";
import { BLOB_APROVADO, URL_DADOS_FINANCEIROS, PAINEL_TCE, ZIP_OFICIAL, resumoFinanceiroValidado } from "@/lib/financeiro";

type Props = { slug: string };

async function carregarDados() {
  try {
    const resposta = await fetch(
      URL_DADOS_FINANCEIROS,
      { next: { revalidate: 3600 } },
    );
    if (!resposta.ok) return null;
    const texto = await resposta.text();
    const prefixo = Buffer.from("blob " + Buffer.byteLength(texto) + "\0", "utf8");
    const hash = createHash("sha1").update(prefixo).update(texto).digest("hex");
    if (hash !== BLOB_APROVADO) return null;
    return JSON.parse(texto) as unknown;
  } catch {
    return null;
  }
}

const EXPLICACOES: Record<string, string> = {
  Empenhado: "Registros classificados como empenhos na base do TCE-SP.",
  "Valor Liquidado": "Registros classificados como valores liquidados na base do TCE-SP.",
  "Valor Pago": "Registros classificados como valores pagos na base do TCE-SP.",
};

export default async function PainelFinanceiro({ slug }: Props) {
  const dados = await carregarDados();
  const resumo = resumoFinanceiroValidado(dados, slug);

  return (
    <section className="agency-detail-section financial-panel" aria-labelledby="titulo-financeiro">
      <div className="financial-panel-heading">
        <div>
          <p className="eyebrow">Despesas públicas · 2026</p>
          <h2 id="titulo-financeiro">Movimentação financeira</h2>
        </div>
        <span className="data-label">TCE-SP · dados agregados</span>
      </div>

      {resumo ? (
        <>
          <p className="financial-period">Período com registros: <strong>{resumo.periodo}</strong></p>
          <div className="financial-metrics">
            {resumo.eventos.map((evento) => (
              <article className="financial-metric" key={evento.tipo}>
                <h3>{evento.tipo}</h3>
                <p className="financial-value">{evento.valor}</p>
                <p className="financial-help">{EXPLICACOES[evento.tipo]}</p>
              </article>
            ))}
          </div>
          <p className="financial-note">
            Os valores mostram somas de registros por tipo e por órgão — <strong>não devem ser somados
            entre si</strong>. São dados experimentais da fonte oficial, sujeitos a revisão e sem
            correção pela inflação. Não representam contratos individuais nem indicam irregularidades.
          </p>
        </>
      ) : (
        <p className="inline-notice">
          Os indicadores financeiros estão temporariamente indisponíveis para conferência.
          Os números só aparecem quando o arquivo oficial corresponde à versão verificada.
        </p>
      )}

      <div className="financial-links">
        <a href={ZIP_OFICIAL} target="_blank" rel="noopener noreferrer" className="text-link">
          Arquivo de despesas do TCE-SP <span aria-hidden="true">↗</span>
        </a>
        <a href={PAINEL_TCE} target="_blank" rel="noopener noreferrer" className="text-link">
          Transparência de Mogi Guaçu <span aria-hidden="true">↗</span>
        </a>
      </div>
      <p className="financial-disclaimer">
        A versão utilizada é do exercício de 2026. Uma alteração no arquivo exige nova validação
        antes de atualizar os valores exibidos.
      </p>
    </section>
  );
}
