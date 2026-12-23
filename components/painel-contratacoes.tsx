import { PNCP_CATALOGO_PUBLICO, validarContratacoes } from "@/lib/contratacoes";

async function carregarContratacoes() {
  try {
    const resposta = await fetch(PNCP_CATALOGO_PUBLICO, { next: { revalidate: 3600 } });
    if (!resposta.ok) return null;
    return await resposta.json() as unknown;
  } catch {
    return null;
  }
}

function dataBR(valor: string) {
  const [ano, mes, dia] = valor.split("-");
  return dia + "/" + mes + "/" + ano;
}

function valorBR(valor: string | null) {
  if (!valor || Number(valor) <= 0) return null;
  const numero = Number(valor);
  if (!Number.isFinite(numero) || numero > Number.MAX_SAFE_INTEGER) return null;
  return new Intl.NumberFormat("pt-BR", { style: "currency", currency: "BRL" }).format(numero);
}

export default async function PainelContratacoes({ slug }: { slug: string }) {
  const catalogo = validarContratacoes(await carregarContratacoes(), slug);
  return (
    <section className="agency-detail-section procurement-section" aria-labelledby="titulo-contratacoes">
      <p className="eyebrow">Contratações públicas · 2026</p>
      <h2 id="titulo-contratacoes">Licitações e contratações publicadas</h2>
      <a className="text-link" href="/licitacoes">Explorar o histórico municipal e os prazos ↗</a>
      {catalogo ? (
        <>
          <p className="procurement-intro">
            {catalogo.total} {catalogo.total === 1 ? "registro localizado" : "registros localizados"} no histórico
            consultado do PNCP para este órgão. Última janela consultada: {dataBR(catalogo.periodo.inicio)}
            {" a "}{dataBR(catalogo.periodo.fim)}.
          </p>
          {catalogo.registros.length ? (
            <ul className="procurement-list">
              {catalogo.registros.map((registro) => (
                <li key={registro.id} className="procurement-item">
                  <div className="procurement-meta">
                    <span>{dataBR(registro.publicado_em)}</span>
                    <span>{registro.modalidade}</span>
                  </div>
                  <h3>{registro.objeto}</h3>
                  <p>{registro.situacao || "Situação não informada"}</p>
                  {valorBR(registro.valor_estimado) && (
                    <p>Valor estimado informado: {valorBR(registro.valor_estimado)}</p>
                  )}
                  <a href={registro.url} target="_blank" rel="noopener noreferrer" className="text-link">
                    Ver registro no PNCP <span aria-hidden="true">↗</span>
                  </a>
                </li>
              ))}
            </ul>
          ) : (
            <p className="inline-notice">
              Não há registros deste órgão no histórico coletado até agora. Isso não significa
              ausência de licitações ou contratações em 2026.
            </p>
          )}
          {catalogo.total > catalogo.registros.length && (
            <p className="procurement-intro">Exibindo as 12 publicações mais recentes do histórico coletado.</p>
          )}
          <p className="financial-note">
            Os registros não representam todos os processos do exercício. Valores zerados ou omitidos
            não significam custo zero. A publicação de uma contratação não comprova assinatura de
            contrato, pagamento ou irregularidade.
          </p>
        </>
      ) : (
        <p className="inline-notice">
          A consulta de contratações está em validação. Os documentos serão exibidos
          quando a coleta oficial por órgão estiver confirmada.
        </p>
      )}
      <a className="text-link" href="https://pncp.gov.br/app/editais" target="_blank" rel="noopener noreferrer">
        Consultar o PNCP <span aria-hidden="true">↗</span>
      </a>
    </section>
  );
}
