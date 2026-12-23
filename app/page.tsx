import Link from "next/link";
import { orgaos } from "@/lib/orgaos";
import { SiteFooter, SiteHeader } from "@/components/site-shell";
import ContadorSubsidios from "@/components/contador-subsidios";

export default function Home() {
  return (
    <>
      <SiteHeader />
      <main id="conteudo">
        <section className="container home-intro" aria-labelledby="titulo-principal">
          <p className="eyebrow">Transparência municipal · Mogi Guaçu</p>
          <h1 id="titulo-principal">O que acontece com o dinheiro e as decisões da cidade?</h1>
          <p className="lead">Informações públicas reunidas por órgão, com fontes identificadas e linguagem simples.</p>
          <a className="text-link intro-link" href="#orgaos">Escolher um órgão <span aria-hidden="true">↓</span></a>
        </section>

        <ContadorSubsidios />
        <section className="directory-section" id="orgaos" aria-labelledby="titulo-orgaos">
          <div className="container">
            <div className="section-heading">
              <div>
                <p className="eyebrow">Navegue por órgão</p>
                <h2 id="titulo-orgaos">O que você quer acompanhar?</h2>
              </div>
              <p>Escolha uma instituição para encontrar seus assuntos e fontes de informação.</p>
            </div>
            <div className="agency-grid">
              {orgaos.map((orgao, index) => (
                <Link className="agency-card" href={`/orgaos/${orgao.slug}`} key={orgao.slug}>
                  <span className="agency-art">
                    <img src={orgao.ilustracao} alt="" loading={index === 0 ? "eager" : "lazy"} width="480" height="270" />
                  </span>
                  <span className="agency-bottom">
                    <span className="agency-content">
                      <span className="agency-title">{orgao.nome}</span>
                      <span className="agency-description">{orgao.resumo}</span>
                    </span>
                    <span className="agency-arrow" aria-hidden="true">↗</span>
                  </span>
                </Link>
              ))}
            </div>
            <p className="section-footnote">Outros órgãos poderão ser incluídos conforme as fontes oficiais forem identificadas.</p>
          </div>
        </section>

        <section className="container explanation" aria-labelledby="titulo-projeto">
          <div>
            <p className="eyebrow">Sobre o Observatório</p>
            <h2 id="titulo-projeto">Dados antes de opinião.</h2>
          </div>
          <div>
            <p>Organizamos documentos e registros públicos para facilitar o acompanhamento da administração municipal. Cada fonte tem seus limites, e a presença de um registro não significa irregularidade.</p>
            <Link href="/metodologia" className="text-link">Entenda como funciona <span aria-hidden="true">↗</span></Link>
          </div>
        </section>
      </main>
      <SiteFooter />
    </>
  );
}
