import type { Metadata } from "next";
import { Suspense } from "react";
import Link from "next/link";
import { notFound } from "next/navigation";
import { buscarOrgao, orgaos } from "@/lib/orgaos";
import { SiteFooter, SiteHeader } from "@/components/site-shell";
import PainelFinanceiro from "@/components/painel-financeiro";
import PainelContratacoes from "@/components/painel-contratacoes";

export function generateStaticParams() {
  return orgaos.map((orgao) => ({ slug: orgao.slug }));
}

export async function generateMetadata({ params }: { params: Promise<{ slug: string }> }): Promise<Metadata> {
  const { slug } = await params;
  const orgao = buscarOrgao(slug);
  return {
    title: orgao ? `${orgao.nome} | Observatório Mogi Guaçu` : "Órgão não encontrado",
    description: orgao?.resumo,
  };
}

export default async function PaginaOrgao({ params }: { params: Promise<{ slug: string }> }) {
  const { slug } = await params;
  const orgao = buscarOrgao(slug);
  if (!orgao) notFound();

  return (
    <>
      <SiteHeader />
      <main id="conteudo" className="container agency-page">
        <nav aria-label="Você está aqui" className="breadcrumbs">
          <Link href="/">Início</Link>
          <span aria-hidden="true">/</span>
          <span aria-current="page">{orgao.nome}</span>
        </nav>
        <div className="agency-page-heading">
          <p className="eyebrow">Órgão monitorado</p>
          <h1>{orgao.nome}</h1>
          <p className="lead">{orgao.resumo}</p>
        </div>
        {(slug === "prefeitura" || slug === "hospital-municipal") && (
          <Suspense fallback={<section className="agency-detail-section" aria-live="polite"><p>Consultando indicadores financeiros oficiais…</p></section>}>
            <PainelFinanceiro slug={slug} />
          </Suspense>
        )}
        {(slug === "prefeitura" || slug === "hospital-municipal") && (
          <Suspense fallback={<section className="agency-detail-section" aria-live="polite"><p>Consultando contratações oficiais…</p></section>}>
            <PainelContratacoes slug={slug} />
          </Suspense>
        )}
        <section aria-labelledby="assuntos" className="agency-detail-section">
          <p className="eyebrow">Assuntos</p>
          <h2 id="assuntos">O que acompanhamos</h2>
          <ul className="topic-list">
            {orgao.assuntos.map((assunto) => <li key={assunto}>{assunto}</li>)}
          </ul>
          <p className="inline-notice">
            {slug === "camara-municipal"
              ? "Os dados legislativos estão em organização para apresentação pública."
              : "As publicações do PNCP aparecem acima quando disponíveis. Contratos assinados e aditivos ainda estão em levantamento."}
          </p>
        </section>
        <section aria-labelledby="fonte" className="agency-detail-section source-section">
          <p className="eyebrow">Consulta documental</p>
          <h2 id="fonte">Verifique a fonte</h2>
          <p>Os documentos devem ser conferidos na origem antes de qualquer conclusão.</p>
          <a href={orgao.fonteUrl} target="_blank" rel="noopener noreferrer" className="text-link">
            {orgao.fonteNome} <span aria-hidden="true">↗</span>
          </a>
        </section>
        <div className="back-row"><Link href="/#orgaos" className="text-link"><span aria-hidden="true">←</span> Voltar aos órgãos</Link></div>
      </main>
      <SiteFooter />
    </>
  );
}
