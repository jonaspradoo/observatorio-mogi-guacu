import type { Metadata } from "next";

import Link from "next/link";
import { notFound } from "next/navigation";
import { buscarOrgao, orgaos } from "@/lib/orgaos";
import { SiteFooter, SiteHeader } from "@/components/site-shell";
import PainelOrgao from "@/components/painel-orgao";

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

  return <>
    <SiteHeader />
    <main id="conteudo" className="og">
      <div className="og-head">
        <div className="container">
          <nav aria-label="Órgãos municipais">
            <Link href="/#orgaos">← Início</Link>
            {orgaos.map(o=><Link key={o.slug} href={"/orgaos/"+o.slug} aria-current={slug===o.slug?"page":undefined}>{o.nome.split(" ")[0]}</Link>)}
          </nav>
          <h1>{orgao.nome}</h1>
          {slug==="prefeitura" && <Link className="text-link" href="/executivo">Prefeito, gabinete e secretários →</Link>}
          <p>{slug==="hospital-municipal"?"Dr. Tabajara Ramos · Mogi Guaçu":slug==="prefeitura"?"Administração direta · Mogi Guaçu":"Poder Legislativo · Mogi Guaçu"}</p>
        </div>
      </div>
      <PainelOrgao key={slug} slug={slug}/>
    </main>
    <SiteFooter />
  </>;
}
